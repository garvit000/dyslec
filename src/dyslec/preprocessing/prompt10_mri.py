"""Prompt 10 Stage 1-6 orchestration, live OpenNeuro ds003126 verification, and pilot subset packager."""

from __future__ import annotations

import io
import json
import urllib.parse
import zipfile
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pandas as pd
import requests

from dyslec.datasets import check_bids_structure, compute_file_checksum, download_file_resumable
from dyslec.preprocessing.fmriprep_runner import strip_sub_prefix

OPENNEURO_GQL = "https://openneuro.org/crn/graphql"
DS003126_ID = "ds003126"
DS003126_PINNED_TAG = "1.4.0"


def _gql_query(query: str, timeout: int = 30) -> dict[str, Any]:
    resp = requests.post(
        OPENNEURO_GQL,
        json={"query": query},
        headers={"User-Agent": "dyslec-prompt10/1.0"},
        timeout=timeout,
    )
    resp.raise_for_status()
    return resp.json()


def _list_tree_recursive(
    dataset_id: str = DS003126_ID,
    tree_id: str | None = None,
    prefix: str = "",
    timeout: int = 30,
) -> list[dict[str, Any]]:
    """List all files inside an OpenNeuro snapshot tree cleanly without downloading payloads."""
    tree_arg = f'(tree: "{tree_id}")' if tree_id else ""
    q = f"""
    {{
      dataset(id: "{dataset_id}") {{
        latestSnapshot {{
          tag
          files{tree_arg} {{
            id
            filename
            size
            directory
          }}
        }}
      }}
    }}
    """
    snap = _gql_query(q, timeout=timeout)["data"]["dataset"]["latestSnapshot"]
    items: list[dict[str, Any]] = []
    for entry in snap["files"]:
        rel = f"{prefix}/{entry['filename']}" if prefix else str(entry["filename"])
        if entry["directory"]:
            items.extend(
                _list_tree_recursive(
                    dataset_id=dataset_id,
                    tree_id=entry["id"],
                    prefix=rel,
                    timeout=timeout,
                )
            )
        else:
            items.append({"rel_path": rel, "size_bytes": int(entry["size"])})
    return items


def _fetch_crn_text(dataset_id: str, tag: str, rel_path: str, timeout: int = 30) -> str | None:
    crn_path = urllib.parse.quote(rel_path.replace("/", ":"), safe=":")
    url = f"https://openneuro.org/crn/datasets/{dataset_id}/snapshots/{tag}/files/{crn_path}"
    resp = requests.get(url, headers={"User-Agent": "dyslec-prompt10/1.0"}, timeout=timeout)
    return resp.text if resp.status_code == 200 else None


def verify_live_ds003126_metadata_and_tree(
    pilot_subject: str = "sub-047EPKL011005",
    timeout: int = 30,
) -> dict[str, Any]:
    """Query OpenNeuro ds003126 v1.4.0 metadata, BIDS tree, participants.tsv, and pilot events."""
    q = f"""
    {{
      dataset(id: "{DS003126_ID}") {{
        latestSnapshot {{
          tag
          size
          description {{
            Name
            License
            DatasetDOI
          }}
          summary {{
            totalFiles
            subjects
            modalities
            tasks
          }}
          files {{
            id
            filename
            size
            directory
          }}
        }}
      }}
    }}
    """
    snap = _gql_query(q, timeout=timeout)["data"]["dataset"]["latestSnapshot"]
    tag = str(snap["tag"])
    if tag != DS003126_PINNED_TAG:
        raise RuntimeError(f"Expected pinned ds003126 tag {DS003126_PINNED_TAG}, got {tag}")

    top_files = snap["files"]
    non_sub_root = [f["filename"] for f in top_files if not str(f["filename"]).startswith("sub-")]
    sub_dirs = {str(f["filename"]): str(f["id"]) for f in top_files if f["directory"] and str(f["filename"]).startswith("sub-")}

    desc_txt = _fetch_crn_text(DS003126_ID, tag, "dataset_description.json", timeout=timeout)
    part_txt = _fetch_crn_text(DS003126_ID, tag, "participants.tsv", timeout=timeout)
    bold_txt = _fetch_crn_text(DS003126_ID, tag, "task-read_bold.json", timeout=timeout)

    if not part_txt or not desc_txt:
        raise RuntimeError("Failed to retrieve authoritative participants.tsv or dataset_description.json from OpenNeuro.")

    desc_json = json.loads(desc_txt)
    bold_json = json.loads(bold_txt) if bold_txt else {}
    part_df = pd.read_csv(io.StringIO(part_txt), sep="\t")

    # Fetch per-subject file inventories concurrently (metadata queries only, 0 image downloads)
    subj_trees: dict[str, list[dict[str, Any]]] = {}
    with ThreadPoolExecutor(max_workers=6) as pool:
        futs = {
            pool.submit(_list_tree_recursive, DS003126_ID, tree_id, sid, timeout): sid
            for sid, tree_id in sorted(sub_dirs.items())
        }
        for fut in as_completed(futs):
            sid = futs[fut]
            subj_trees[sid] = fut.result()

    participant_rows: list[dict[str, Any]] = []
    missing_event_runs: list[dict[str, Any]] = []
    total_t1w = 0
    total_bold = 0
    total_events = 0
    has_fmap_anywhere = False

    for _, row in part_df.iterrows():
        sid = str(row["participant_id"])
        grp = str(row["group"])
        age = float(row["age"]) if pd.notna(row["age"]) else None
        sex = str(row["sex"]) if pd.notna(row["sex"]) else None

        files = subj_trees.get(sid, [])
        t1_items = [f for f in files if f["rel_path"].endswith("_T1w.nii.gz")]
        bold_items = sorted((f for f in files if f["rel_path"].endswith("_bold.nii.gz")), key=lambda x: x["rel_path"])
        event_stems = {
            Path(f["rel_path"]).name.replace("_events.tsv", "")
            for f in files
            if f["rel_path"].endswith("_events.tsv")
        }
        fmap_items = [f for f in files if "/fmap/" in f["rel_path"]]
        if fmap_items:
            has_fmap_anywhere = True

        total_t1w += len(t1_items)
        total_bold += len(bold_items)
        total_events += len(event_stems)

        valid_runs = 0
        for bf in bold_items:
            stem = Path(bf["rel_path"]).name.replace("_bold.nii.gz", "")
            if stem in event_stems:
                valid_runs += 1
            else:
                run_id = next((t for t in stem.split("_") if t.startswith("run-")), "run-unknown")
                missing_event_runs.append({
                    "subject_id": sid,
                    "group": grp,
                    "run_id": run_id,
                    "bold_rel_path": bf["rel_path"],
                    "bold_size_bytes": bf["size_bytes"],
                })

        is_primary = grp in {"TD", "DL"}
        is_spd = grp == "SpD"
        t1_ok = len(t1_items) >= 1
        smri_ok = t1_ok and is_primary
        fmri_ok = t1_ok and valid_runs >= 1 and is_primary

        participant_rows.append({
            "dataset_id": DS003126_ID,
            "dataset_version": tag,
            "subject_id": sid,
            "group": grp,
            "age": age,
            "sex": sex,
            "cohort_role": "primary_binary" if is_primary else ("exploratory_spd" if is_spd else "other"),
            "t1w_count": len(t1_items),
            "bold_count": len(bold_items),
            "events_count": len(event_stems),
            "valid_bold_runs": valid_runs,
            "fmap_count": len(fmap_items),
            "eligible_primary_smri": smri_ok,
            "eligible_primary_task_fmri": fmri_ok,
            "eligible_exploratory_spd": is_spd and t1_ok,
            "preprocessing_status": "NOT_EXECUTED_BLOCKED",
            "notes": "no_event_backed_bold_runs" if valid_runs == 0 else (
                f"partial_bold_runs_{valid_runs}_of_{len(bold_items)}" if valid_runs < len(bold_items) else "all_runs_have_events"
            ),
        })

    # Inspect pilot subject event trial types directly (tiny TSVs only)
    pilot_files = subj_trees.get(pilot_subject, [])
    pilot_bytes = sum(f["size_bytes"] for f in pilot_files)
    pilot_event_trial_types: list[str] = []
    for pf in pilot_files:
        if pf["rel_path"].endswith("_events.tsv"):
            ev_txt = _fetch_crn_text(DS003126_ID, tag, pf["rel_path"], timeout=timeout)
            if ev_txt:
                ev_df = pd.read_csv(io.StringIO(ev_txt), sep="\t")
                if "trial_type" in ev_df.columns:
                    pilot_event_trial_types = sorted(
                        set(pilot_event_trial_types) | set(ev_df["trial_type"].dropna().astype(str).unique())
                    )

    manifest_df = pd.DataFrame(participant_rows).sort_values("subject_id").reset_index(drop=True)
    return {
        "dataset_id": DS003126_ID,
        "verified_tag": tag,
        "dataset_name": desc_json.get("Name"),
        "license": desc_json.get("License"),
        "dataset_doi": desc_json.get("DatasetDOI") or (snap.get("description") or {}).get("DatasetDOI"),
        "total_size_gb": round(float(snap["size"]) / (1024**3), 3),
        "summary_total_files": snap["summary"]["totalFiles"],
        "n_participants": len(manifest_df),
        "group_counts": {str(k): int(v) for k, v in manifest_df["group"].value_counts().to_dict().items()},
        "eligible_primary_smri": int(manifest_df["eligible_primary_smri"].sum()),
        "eligible_primary_task_fmri": int(manifest_df["eligible_primary_task_fmri"].sum()),
        "eligible_exploratory_spd": int(manifest_df["eligible_exploratory_spd"].sum()),
        "total_t1w": total_t1w,
        "total_bold": total_bold,
        "total_events": total_events,
        "has_fmap_directory": has_fmap_anywhere,
        "non_subject_root_files": non_sub_root,
        "root_task_read_bold_json": bold_json,
        "missing_event_runs": sorted(missing_event_runs, key=lambda x: (x["subject_id"], x["run_id"])),
        "pilot_subject": pilot_subject,
        "pilot_subset_file_count": len(pilot_files),
        "pilot_subset_mb": round(pilot_bytes / (1024**2), 2),
        "pilot_trial_types_verified": pilot_event_trial_types,
        "participant_manifest_df": manifest_df,
    }


def acquire_ds003126_pilot_subset(
    subject_id: str,
    raw_dir: str | Path,
    manifest_dir: str | Path,
    confirm_download: bool = False,
    expected_version: str = DS003126_PINNED_TAG,
) -> dict[str, Any]:
    """Download ONLY BIDS root metadata + one pilot participant's files (gated by confirm_download)."""
    if not confirm_download:
        raise PermissionError(
            "Single-subject pilot download blocked because confirm_download=False. "
            "Pass confirm_download=True only when an approved preprocessing environment is ready."
        )
    if expected_version != DS003126_PINNED_TAG:
        raise ValueError(f"Expected version {DS003126_PINNED_TAG}, got {expected_version}")

    meta = verify_live_ds003126_metadata_and_tree(pilot_subject=subject_id)
    root_items = [{"rel_path": f, "size_bytes": None} for f in meta["non_subject_root_files"] if "." in f]
    # Retrieve root + subject tree sizes directly via _list_tree_recursive
    q = f'{{ dataset(id: "{DS003126_ID}") {{ latestSnapshot {{ files {{ id filename size directory }} }} }} }}'
    top = _gql_query(q)["data"]["dataset"]["latestSnapshot"]["files"]
    items = [{"rel_path": f["filename"], "size": int(f["size"])} for f in top if not f["directory"]]
    sub_entry = next((f for f in top if f["directory"] and f["filename"] == subject_id), None)
    if sub_entry is None:
        raise ValueError(f"Pilot participant '{subject_id}' not found in ds003126 {expected_version}.")
    for it in _list_tree_recursive(DS003126_ID, tree_id=sub_entry["id"], prefix=subject_id):
        items.append({"rel_path": it["rel_path"], "size": it["size_bytes"]})

    raw_root = Path(raw_dir)
    man_root = Path(manifest_dir)
    raw_root.mkdir(parents=True, exist_ok=True)
    man_root.mkdir(parents=True, exist_ok=True)

    checksum_rows = []
    for item in items:
        rel = item["rel_path"]
        crn_path = urllib.parse.quote(rel.replace("/", ":"), safe=":")
        url = f"https://openneuro.org/crn/datasets/{DS003126_ID}/snapshots/{expected_version}/files/{crn_path}"
        dest = raw_root / rel
        download_file_resumable(url, dest, expected_size=item["size"])
        checksum_rows.append({
            "subject_id": subject_id if rel.startswith(subject_id) else "BIDS_ROOT",
            "rel_path": rel,
            "size_bytes": item["size"],
            "sha256": compute_file_checksum(dest, "sha256"),
        })

    chk_path = man_root / f"ds003126_{strip_sub_prefix(subject_id)}_pilot_checksums.csv"
    pd.DataFrame(checksum_rows).to_csv(chk_path, index=False)
    bids_res = check_bids_structure(raw_root)
    return {
        "subject_id": subject_id,
        "version": expected_version,
        "n_files": len(checksum_rows),
        "checksums_csv": str(chk_path),
        "bids_valid": bids_res.is_valid,
    }


def package_bids_subset_for_nsg(
    bids_dir: str | Path,
    subject_ids: list[str],
    output_zip: str | Path,
) -> Path:
    """Create a BIDS archive zip containing root metadata + specified subject directories for NSG-R."""
    root = Path(bids_dir)
    dest = Path(output_zip)
    dest.parent.mkdir(parents=True, exist_ok=True)

    with zipfile.ZipFile(dest, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for root_file in ("dataset_description.json", "participants.tsv", "participants.json", "task-read_bold.json"):
            candidate = root / root_file
            if candidate.exists():
                zf.write(candidate, arcname=f"{root.name}/{root_file}")
        for sid in sorted(subject_ids):
            sub_dir = root / sid
            if not sub_dir.exists():
                raise FileNotFoundError(f"Missing subject directory for NSG packaging: {sub_dir}")
            for fpath in sorted(sub_dir.rglob("*")):
                if fpath.is_file():
                    zf.write(fpath, arcname=f"{root.name}/{fpath.relative_to(root).as_posix()}")
    return dest


def run_prompt10_stage1_and_stage2_audit(
    logs_dir: str | Path = "MRI_PROCESSING_LOGS",
    participant_manifest_csv: str | Path = "MRI_PARTICIPANT_MANIFEST.csv",
    derivatives_manifest_csv: str | Path = "REAL_MRI_DERIVATIVES_MANIFEST.csv",
) -> dict[str, Any]:
    """Run honest Stage 1 infra check + Stage 2 live OpenNeuro verification without downloading raw NIfTIs."""
    log_root = Path(logs_dir)
    log_root.mkdir(parents=True, exist_ok=True)

    from dyslec.automation import AntigravityExecutionController

    ctrl = AntigravityExecutionController(
        repo_root=".",
        log_path=log_root / "prompt10_execution.jsonl",
    )
    infra = ctrl.check_infrastructure_availability()
    (log_root / "prompt10_stage1_infrastructure.json").write_text(
        json.dumps(infra, indent=2), encoding="utf-8"
    )

    live_meta = verify_live_ds003126_metadata_and_tree(pilot_subject="sub-047EPKL011005")
    manifest_df = live_meta.pop("participant_manifest_df")
    manifest_df.to_csv(participant_manifest_csv, index=False)

    (log_root / "prompt10_ds003126_live_audit.json").write_text(
        json.dumps(live_meta, indent=2), encoding="utf-8"
    )

    # Record honest zero-derivatives ledger (never fabricate processed derivatives)
    deriv_ledger = pd.DataFrame([{
        "dataset_id": DS003126_ID,
        "dataset_version": live_meta["verified_tag"],
        "subject_id": live_meta["pilot_subject"],
        "stage": "fMRIPrep_24.1.1_and_FreeSurfer",
        "derivatives_generated": False,
        "status": "BLOCKED_MISSING_AUTH_AND_CONTAINER_RUNTIME",
        "blocker_details": (
            "Kaggle API auth missing (AUTHENTICATION_REQUIRED); NSG-R auth missing (AUTHENTICATION_REQUIRED); "
            "local Docker daemon inaccessible & Apptainer/FreeSurfer/fMRIPrep/nilearn absent (BLOCKED)."
        ),
        "checked_utc": datetime.now(timezone.utc).isoformat(),
    }])
    deriv_ledger.to_csv(derivatives_manifest_csv, index=False)

    return {
        "stage1_infrastructure": infra,
        "stage2_live_metadata": live_meta,
        "participant_manifest_csv": str(participant_manifest_csv),
        "derivatives_manifest_csv": str(derivatives_manifest_csv),
    }

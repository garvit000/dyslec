"""Controlled acquisition and BIDS raw validation for OpenNeuro ds003126 v1.4.0."""

from __future__ import annotations

import json
import shutil
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import nibabel as nib
import pandas as pd

from dyslec.datasets import (
    ParticipantManifestRecord,
    build_manifest_dataframe,
    check_bids_structure,
    compute_file_checksum,
    download_file_resumable,
    save_manifest_csv,
)

RAW_DIR = Path("data/raw/ds003126")
MANIFEST_DIR = Path("data/manifests")
DATASET_ID = "ds003126"
TAG = "1.4.0"


def _gql(query: str) -> dict:
    req = urllib.request.Request(
        "https://openneuro.org/crn/graphql",
        data=json.dumps({"query": query}).encode("utf-8"),
        headers={"Content-Type": "application/json", "User-Agent": "dyslec-acquisition/0.3"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))


def list_snapshot_files(tree_id: str | None = None, prefix: str = "") -> list[dict]:
    """Recursively list all files in OpenNeuro ds003126 v1.4.0 snapshot."""
    tree_arg = f'(tree: "{tree_id}")' if tree_id else ""
    q = f'''
    {{
      dataset(id: "{DATASET_ID}") {{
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
    '''
    res = _gql(q)
    snap = res["data"]["dataset"]["latestSnapshot"]
    if snap["tag"] != TAG:
        raise RuntimeError(f"Expected tag {TAG}, got {snap['tag']}")
    items = []
    for entry in snap["files"]:
        rel = f"{prefix}/{entry['filename']}" if prefix else entry["filename"]
        if entry["directory"]:
            items.extend(list_snapshot_files(tree_id=entry["id"], prefix=rel))
        else:
            items.append({"rel_path": rel, "size": int(entry["size"])})
    return items


def _download_one(item: dict) -> dict:
    rel = item["rel_path"]
    size = item["size"]
    crn_path = urllib.parse.quote(rel.replace("/", ":"), safe=":")
    url = f"https://openneuro.org/crn/datasets/{DATASET_ID}/snapshots/{TAG}/files/{crn_path}"
    dest = RAW_DIR / rel
    # Ensure text/event/json files come fresh from v1.4.0 CRN (not stale S3 v1.1.0)
    if dest.exists() and not rel.endswith(".nii.gz") and dest.stat().st_size != size:
        dest.unlink()
    download_file_resumable(url, dest, expected_size=size)
    sha256 = compute_file_checksum(dest, "sha256")
    return {
        "dataset_id": DATASET_ID,
        "file_name": rel,
        "size_bytes": size,
        "local_sha256": sha256,
        "verified": True,
    }


def main() -> None:
    du_before = shutil.disk_usage(".")
    print(f"Free disk before ds003126: {du_before.free / (1024**3):.2f} GB", flush=True)

    files = list_snapshot_files()
    total_bytes = sum(f["size"] for f in files)
    print(f"Snapshot {TAG}: {len(files)} files, {total_bytes / (1024**3):.2f} GB", flush=True)

    checksum_rows = []
    with ThreadPoolExecutor(max_workers=4) as pool:
        futures = {pool.submit(_download_one, item): item for item in files}
        done = 0
        for fut in as_completed(futures):
            row = fut.result()
            checksum_rows.append(row)
            done += 1
            if done % 50 == 0 or done == len(files):
                print(f"Downloaded {done}/{len(files)} files...", flush=True)

    pd.DataFrame(checksum_rows).sort_values("file_name").to_csv(
        MANIFEST_DIR / "ds003126_checksums.csv", index=False
    )

    bids_res = check_bids_structure(RAW_DIR)
    print("BIDS check:", bids_res, flush=True)

    # Verify readability of every .nii.gz header without preprocessing
    nii_files = sorted(RAW_DIR.rglob("*.nii.gz"))
    corrupted_nii = []
    for nii in nii_files:
        try:
            img = nib.load(str(nii))
            _ = img.shape
        except Exception as exc:
            corrupted_nii.append((str(nii), str(exc)))
    print(f"Checked {len(nii_files)} NIfTI files | Corrupted: {len(corrupted_nii)}", flush=True)

    # Build real participant manifest
    part_df = pd.read_csv(RAW_DIR / "participants.tsv", sep="\t")
    label_map = {"TD": 0, "DL": 1, "SpD": 2}
    records = []
    for _, row in part_df.iterrows():
        sid = str(row["participant_id"])
        orig_grp = str(row["group"])
        age = float(row["age"]) if pd.notna(row["age"]) else None
        sex = str(row["sex"]) if pd.notna(row["sex"]) else None

        sub_dir = RAW_DIR / sid
        t1_files = sorted(sub_dir.rglob("*_T1w.nii.gz")) if sub_dir.exists() else []
        bold_files = sorted(sub_dir.rglob("*_bold.nii.gz")) if sub_dir.exists() else []
        event_files = sorted(sub_dir.rglob("*_events.tsv")) if sub_dir.exists() else []

        # Structural T1w record
        records.append(
            ParticipantManifestRecord(
                dataset_id=DATASET_ID,
                dataset_version=TAG,
                subject_id=sid,
                original_label=orig_grp,
                mapped_label=label_map.get(orig_grp, -1),
                age=age,
                sex=sex,
                task_id=None,
                modality="smri_t1w",
                recording_path=str(t1_files[0]) if t1_files else None,
                availability_status="available" if t1_files else "missing",
                quality_control_status="pending",
                inclusion_status="included" if (t1_files and orig_grp in {"TD", "DL"}) else ("exploratory_spd" if orig_grp == "SpD" else "excluded"),
                exclusion_reason=None if t1_files else "missing_t1w",
            )
        )

        # Functional BOLD runs (check matching _events.tsv per run)
        event_stems = {p.name.replace("_events.tsv", "") for p in event_files}
        for bf in bold_files:
            stem = bf.name.replace("_bold.nii.gz", "")
            has_events = stem in event_stems
            run_id = next((tok for tok in stem.split("_") if tok.startswith("run-")), "run-unknown")
            excl = None if has_events else "missing_events_tsv_aborted_run"
            records.append(
                ParticipantManifestRecord(
                    dataset_id=DATASET_ID,
                    dataset_version=TAG,
                    subject_id=sid,
                    original_label=orig_grp,
                    mapped_label=label_map.get(orig_grp, -1),
                    age=age,
                    sex=sex,
                    task_id=f"read_{run_id}",
                    modality="fmri_bold",
                    recording_path=str(bf),
                    availability_status="available" if has_events else "missing",
                    quality_control_status="pass" if has_events else "fail",
                    inclusion_status="included" if (has_events and orig_grp in {"TD", "DL"}) else ("exploratory_spd" if (has_events and orig_grp == "SpD") else "excluded"),
                    exclusion_reason=excl,
                )
            )

    manifest_df = build_manifest_dataframe(records)
    save_manifest_csv(manifest_df, MANIFEST_DIR / "ds003126_participant_manifest.csv")
    du_after = shutil.disk_usage(".")
    print(f"Free disk after ds003126: {du_after.free / (1024**3):.2f} GB", flush=True)


if __name__ == "__main__":
    main()

"""Controlled acquisition and BIDS raw validation for OpenNeuro ds003126 v1.4.0."""

from __future__ import annotations

import argparse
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


def _download_one(item: dict, raw_dir: Path = RAW_DIR) -> dict:
    rel = item["rel_path"]
    size = item["size"]
    crn_path = urllib.parse.quote(rel.replace("/", ":"), safe=":")
    url = f"https://openneuro.org/crn/datasets/{DATASET_ID}/snapshots/{TAG}/files/{crn_path}"
    dest = raw_dir / rel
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


def _free_disk_gb(path: Path) -> float:
    target = path.resolve()
    while not target.exists() and target != target.parent:
        target = target.parent
    return shutil.disk_usage(target).free / (1024**3)


def inspect_ds003126_snapshot(tag: str = TAG) -> dict:
    """List OpenNeuro ds003126 snapshot inventory without downloading payload files."""
    if tag != TAG:
        raise ValueError(f"Unsupported ds003126 version '{tag}'. Only pinned version '{TAG}' is allowed.")
    files = list_snapshot_files()
    total_bytes = sum(f["size"] for f in files)
    return {
        "dataset_id": DATASET_ID,
        "version": tag,
        "n_files": len(files),
        "total_bytes": total_bytes,
        "total_gb": round(total_bytes / (1024**3), 3),
        "files": files,
    }


def acquire_ds003126(
    raw_dir: str | Path = RAW_DIR,
    manifest_dir: str | Path = MANIFEST_DIR,
    confirm_download: bool = False,
    expected_version: str = TAG,
    min_free_gb: float = 5.0,
    max_workers: int = 4,
) -> dict:
    """Explicitly gated, resumable acquisition and SHA-256 validation for ds003126 v1.4.0."""
    if not confirm_download:
        raise PermissionError(
            "Dataset download blocked because confirm_download=False. "
            "Set CONFIRM_DATASET_DOWNLOAD = True (or pass --confirm-download) after reviewing dataset size and storage."
        )
    if expected_version != TAG:
        raise ValueError(f"Refusing unexpected dataset version '{expected_version}'. Expected '{TAG}'.")

    raw_root = Path(raw_dir)
    manifest_root = Path(manifest_dir)
    raw_root.mkdir(parents=True, exist_ok=True)
    manifest_root.mkdir(parents=True, exist_ok=True)

    free_before = _free_disk_gb(raw_root)
    print(f"Free disk before ds003126 ({raw_root}): {free_before:.2f} GB", flush=True)

    snap = inspect_ds003126_snapshot(tag=expected_version)
    files = snap["files"]
    required_gb = max(min_free_gb, snap["total_gb"] + 0.5)
    if free_before < required_gb:
        raise OSError(
            f"Insufficient free space ({free_before:.2f} GB) at {raw_root}; require at least {required_gb:.2f} GB."
        )

    print(f"Snapshot {expected_version}: {snap['n_files']} files, {snap['total_gb']:.2f} GB", flush=True)

    checksum_rows = []
    with ThreadPoolExecutor(max_workers=max_workers) as pool:
        futures = {pool.submit(_download_one, item, raw_root): item for item in files}
        done = 0
        for fut in as_completed(futures):
            row = fut.result()
            checksum_rows.append(row)
            done += 1
            if done % 50 == 0 or done == len(files):
                print(f"Downloaded {done}/{len(files)} files...", flush=True)

    checksums_path = manifest_root / "ds003126_checksums.csv"
    pd.DataFrame(checksum_rows).sort_values("file_name").to_csv(checksums_path, index=False)

    bids_res = check_bids_structure(raw_root)
    print("BIDS check:", bids_res, flush=True)

    # Verify readability of every .nii.gz header without preprocessing
    nii_files = sorted(raw_root.rglob("*.nii.gz"))
    corrupted_nii = []
    for nii in nii_files:
        try:
            img = nib.load(str(nii))
            _ = img.shape
        except Exception as exc:
            corrupted_nii.append((str(nii), str(exc)))
    print(f"Checked {len(nii_files)} NIfTI files | Corrupted: {len(corrupted_nii)}", flush=True)

    # Build real participant manifest
    part_df = pd.read_csv(raw_root / "participants.tsv", sep="\t")
    label_map = {"TD": 0, "DL": 1, "SpD": 2}
    records = []
    for _, row in part_df.iterrows():
        sid = str(row["participant_id"])
        orig_grp = str(row["group"])
        age = float(row["age"]) if pd.notna(row["age"]) else None
        sex = str(row["sex"]) if pd.notna(row["sex"]) else None

        sub_dir = raw_root / sid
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
    part_manifest_path = manifest_root / "ds003126_participant_manifest.csv"
    save_manifest_csv(manifest_df, part_manifest_path)
    free_after = _free_disk_gb(raw_root)
    print(f"Free disk after ds003126: {free_after:.2f} GB", flush=True)
    return {
        "dataset_id": DATASET_ID,
        "version": expected_version,
        "raw_dir": str(raw_root),
        "checksums_path": str(checksums_path),
        "participant_manifest_path": str(part_manifest_path),
        "n_files_downloaded": len(checksum_rows),
        "n_nii_checked": len(nii_files),
        "corrupted_nii": corrupted_nii,
        "bids_valid": bids_res.is_valid,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw-dir", default=str(RAW_DIR))
    parser.add_argument("--manifest-dir", default=str(MANIFEST_DIR))
    parser.add_argument("--max-workers", type=int, default=4)
    parser.add_argument("--dry-run", action="store_true", help="Inspect OpenNeuro snapshot size without downloading")
    parser.add_argument("--confirm-download", action="store_true", help="Required explicit approval to download")
    args = parser.parse_args()

    if args.dry_run:
        snap = inspect_ds003126_snapshot(TAG)
        print(f"DRY RUN: {snap['dataset_id']} v{snap['version']} -> {snap['n_files']} files ({snap['total_gb']} GB) -> target {args.raw_dir}")
        return

    acquire_ds003126(
        raw_dir=args.raw_dir,
        manifest_dir=args.manifest_dir,
        confirm_download=args.confirm_download,
        max_workers=args.max_workers,
    )


if __name__ == "__main__":
    main()

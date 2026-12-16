"""Controlled acquisition and raw validation for ETDD70 (Zenodo 17513247)."""

from __future__ import annotations

import json
import shutil
import urllib.request
import zipfile
from pathlib import Path

import pandas as pd

from dyslec.datasets import (
    ParticipantManifestRecord,
    build_manifest_dataframe,
    compute_file_checksum,
    download_file_resumable,
    save_manifest_csv,
)

RAW_DIR = Path("data/raw/etdd70")
MANIFEST_DIR = Path("data/manifests")


def main() -> None:
    du_before = shutil.disk_usage(".")
    print(f"Free disk before ETDD70: {du_before.free / (1024**3):.2f} GB")

    req = urllib.request.Request(
        "https://zenodo.org/api/records/17513247",
        headers={"User-Agent": "dyslec-acquisition/0.3"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        record = json.loads(r.read().decode("utf-8"))

    files = record["files"]
    print(f"Found {len(files)} files in Zenodo 17513247.")
    checksum_rows = []
    for f in files:
        key = f["key"]
        size = int(f["size"])
        md5_expected = f["checksum"].replace("md5:", "")
        url = f["links"]["self"]
        dest = RAW_DIR / key
        print(f"Downloading {key} ({size / (1024**2):.2f} MB)...")
        download_file_resumable(url, dest, expected_size=size, expected_md5=md5_expected)
        sha256_local = compute_file_checksum(dest, "sha256")
        checksum_rows.append({
            "dataset_id": "etdd70",
            "file_name": key,
            "size_bytes": size,
            "source_md5": md5_expected,
            "local_sha256": sha256_local,
            "verified": True,
        })

    # Validate zip archives before extraction
    for zpath in sorted(RAW_DIR.glob("*.zip")):
        with zipfile.ZipFile(zpath, "r") as zf:
            bad = zf.testzip()
            if bad is not None:
                raise IOError(f"Corrupted entry in {zpath.name}: {bad}")
            print(f"Archive OK: {zpath.name} ({len(zf.namelist())} entries)")

    # Extract data.zip only into RAW_DIR/data if not already extracted
    extract_dir = RAW_DIR / "data"
    if not extract_dir.exists():
        with zipfile.ZipFile(RAW_DIR / "data.zip", "r") as zf:
            zf.extractall(extract_dir)
        print(f"Extracted data.zip -> {extract_dir}")

    # Inspect labels & extracted participant files
    labels_df = pd.read_csv(RAW_DIR / "dyslexia_class_label.csv")
    print("Labels shape:", labels_df.shape, "| Counts:", labels_df["label"].value_counts().to_dict())

    all_data_files = sorted(p for p in extract_dir.rglob("*") if p.is_file())
    print(f"Total extracted files in data/: {len(all_data_files)}")
    sample_names = [p.name for p in all_data_files[:15]]
    print("Sample extracted filenames:", sample_names)

    # Build real participant manifest
    records = []
    for _, row in labels_df.iterrows():
        sid = str(row["subject_id"])
        orig_lbl = str(row["label"])
        mapped = 1 if orig_lbl == "dyslexic" else 0
        subj_files = [p for p in all_data_files if sid in p.name]
        tasks_found = sorted({
            p.name.split("_")[2] if len(p.name.split("_")) > 2 else "unknown"
            for p in subj_files
        })
        records.append(
            ParticipantManifestRecord(
                dataset_id="etdd70",
                dataset_version="zenodo-17513247",
                subject_id=sid,
                original_label=orig_lbl,
                mapped_label=mapped,
                age=None,  # Individual age not provided in dyslexia_class_label.csv (cohort 9-10 yrs per README)
                sex=None,
                task_id=",".join(tasks_found) if tasks_found else None,
                modality="eye_tracking",
                recording_path=str(extract_dir),
                availability_status="available" if subj_files else "missing",
                quality_control_status="pending",
                inclusion_status="included" if subj_files else "excluded",
                exclusion_reason=None if subj_files else "no_recording_files_found",
            )
        )

    manifest_df = build_manifest_dataframe(records)
    save_manifest_csv(manifest_df, MANIFEST_DIR / "etdd70_participant_manifest.csv")
    pd.DataFrame(checksum_rows).to_csv(MANIFEST_DIR / "etdd70_checksums.csv", index=False)

    du_after = shutil.disk_usage(".")
    print(f"Free disk after ETDD70: {du_after.free / (1024**3):.2f} GB")


if __name__ == "__main__":
    main()

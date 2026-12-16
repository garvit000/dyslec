"""Unit tests for Stage 3 participant manifest, checksums, BIDS checks, and modality availability."""

import hashlib
from pathlib import Path

import pytest

from dyslec.datasets import (
    MANIFEST_COLUMNS,
    DatasetRegistry,
    ParticipantManifestRecord,
    build_download_plan,
    build_manifest_dataframe,
    check_bids_structure,
    check_modality_availability,
    save_manifest_csv,
    summarize_modality_availability,
    validate_participant_table,
    verify_file_checksum,
)


def test_manifest_schema_and_modality_availability(tmp_path):
    records = [
        ParticipantManifestRecord(
            dataset_id="ds003126",
            dataset_version="1.4.0",
            subject_id="sub-01",
            original_label="dyslexia",
            mapped_label=1,
            age=9.5,
            sex="M",
            task_id="read",
            modality="fmri",
            recording_path="sub-01/func/sub-01_task-read_bold.nii.gz",
            availability_status="available",
            quality_control_status="pass",
            inclusion_status="included",
        ),
        ParticipantManifestRecord(
            dataset_id="ds003126",
            dataset_version="1.4.0",
            subject_id="sub-01",
            original_label="dyslexia",
            mapped_label=1,
            age=9.5,
            sex="M",
            task_id=None,
            modality="smri",
            recording_path="sub-01/anat/sub-01_T1w.nii.gz",
            availability_status="available",
            quality_control_status="pass",
            inclusion_status="included",
        ),
        ParticipantManifestRecord(
            dataset_id="ds003126",
            dataset_version="1.4.0",
            subject_id="sub-02",
            original_label="TD",
            mapped_label=0,
            age=10.0,
            sex="F",
            task_id="read",
            modality="fmri",
            recording_path="sub-02/func/sub-02_task-read_bold.nii.gz",
            availability_status="missing",
            quality_control_status="pending",
            inclusion_status="excluded",
            exclusion_reason="missing_bold_scan",
        ),
    ]
    df = build_manifest_dataframe(records)
    assert list(df.columns) == MANIFEST_COLUMNS

    avail = check_modality_availability(df, required_modalities=["fmri", "smri"])
    sub01 = avail[avail["subject_id"] == "sub-01"].iloc[0]
    assert bool(sub01["all_required_available"]) is True

    summary = summarize_modality_availability(df)
    assert not summary.empty

    out_csv = save_manifest_csv(df, tmp_path / "manifest.csv")
    assert out_csv.exists()


def test_duplicate_participant_detection():
    import pandas as pd

    df = pd.DataFrame({
        "subject_id": ["sub-01", "sub-01"],
        "label": ["dyslexic", "dyslexic"],
    })
    res = validate_participant_table(
        df, "subject_id", "label", require_unique_participants=True
    )
    assert res.is_valid is False
    assert any("Expected unique participants" in e for e in res.errors)


def test_checksum_verification_and_missing_file(tmp_path):
    sample = tmp_path / "sample.bin"
    payload = b"dyslec-stage3-checksum-test"
    sample.write_bytes(payload)
    expected_md5 = hashlib.md5(payload).hexdigest()

    assert verify_file_checksum(sample, expected_md5, algorithm="md5") is True
    assert verify_file_checksum(sample, "0" * 32, algorithm="md5") is False

    with pytest.raises(FileNotFoundError):
        verify_file_checksum(tmp_path / "does_not_exist.bin", expected_md5)


def test_bids_structure_check_with_synthetic_fixture(tmp_path):
    bids_root = tmp_path / "ds_synth"
    bids_root.mkdir()
    (bids_root / "dataset_description.json").write_text('{"Name": "Synth"}', encoding="utf-8")
    (bids_root / "participants.tsv").write_text("participant_id\tgroup\nsub-01\tTD\n", encoding="utf-8")
    (bids_root / "sub-01").mkdir()

    res = check_bids_structure(bids_root)
    assert res.is_valid is True
    assert res.n_participants == 1
    assert any("derivatives" in w for w in res.warnings)

    bad_res = check_bids_structure(tmp_path / "missing_dir")
    assert bad_res.is_valid is False


def test_taran_connectivity_structure_with_synthetic_fixture(tmp_path):
    from dyslec.datasets import check_taran_connectivity_structure
    from dyslec.datasets.validator import TARAN_EXPECTED_NETWORKS

    taran_dir = tmp_path / "taran_2024"
    taran_dir.mkdir()
    for net in TARAN_EXPECTED_NETWORKS:
        for grp in ("control", "dyslexia"):
            (taran_dir / f"{net}_features_{grp}.txt").write_text("0.1 0.2\n", encoding="utf-8")

    res = check_taran_connectivity_structure(taran_dir)
    assert res.is_valid is True
    assert res.n_rows == 14
    assert len(res.warnings) == 3  # missing 2 btw-network zips + .sav in minimal fixture

    bad_res = check_taran_connectivity_structure(tmp_path / "missing_taran")
    assert bad_res.is_valid is False


def test_download_plans_generated_for_all_datasets():
    reg = DatasetRegistry("configs/datasets")
    for ds_id in reg.list_ids():
        plan = build_download_plan(reg.get(ds_id))
        assert plan.dataset_id == ds_id
        assert plan.recommended_command

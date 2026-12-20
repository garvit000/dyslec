"""Unit tests for Prompt 10 manifests, pilot download gate, and NSG BIDS zip packaging."""

from __future__ import annotations

import json
import zipfile
from pathlib import Path

import pandas as pd
import pytest

from dyslec.preprocessing import acquire_ds003126_pilot_subset, package_bids_subset_for_nsg
from scripts.antigravity_controller import verify_etdd70_hashes


def test_prompt10_participant_and_derivatives_manifests_valid():
    p_path = Path("MRI_PARTICIPANT_MANIFEST.csv")
    d_path = Path("REAL_MRI_DERIVATIVES_MANIFEST.csv")
    assert p_path.exists()
    assert d_path.exists()

    df = pd.read_csv(p_path)
    assert len(df) == 58
    assert df["subject_id"].nunique() == 58
    assert df["group"].value_counts().to_dict() == {"TD": 22, "DL": 20, "SpD": 16}
    assert int(df["eligible_primary_smri"].sum()) == 42
    assert int(df["eligible_primary_task_fmri"].sum()) == 41
    assert int(df["eligible_exploratory_spd"].sum()) == 16
    assert (df["preprocessing_status"] == "NOT_EXECUTED_BLOCKED").all()

    deriv = pd.read_csv(d_path)
    assert len(deriv) >= 1
    assert bool(deriv.loc[0, "derivatives_generated"]) is False
    assert "BLOCKED" in str(deriv.loc[0, "status"])

    audit_log = Path("MRI_PROCESSING_LOGS/prompt10_ds003126_live_audit.json")
    assert audit_log.exists()
    audit_data = json.loads(audit_log.read_text(encoding="utf-8"))
    assert audit_data["verified_tag"] == "1.4.0"
    assert len(audit_data["missing_event_runs"]) == 6
    assert audit_data["pilot_subject"] == "sub-047EPKL011005"


def test_prompt10_pilot_download_gate_and_nsg_zip_packager(tmp_path):
    with pytest.raises(PermissionError, match="confirm_download=False"):
        acquire_ds003126_pilot_subset(
            subject_id="sub-047EPKL011005",
            raw_dir=tmp_path / "raw",
            manifest_dir=tmp_path / "man",
            confirm_download=False,
        )

    bids = tmp_path / "ds003126"
    (bids / "sub-01" / "anat").mkdir(parents=True)
    (bids / "dataset_description.json").write_text('{"Name": "ds003126"}', encoding="utf-8")
    (bids / "participants.tsv").write_text("participant_id\tgroup\nsub-01\tTD\n", encoding="utf-8")
    (bids / "sub-01" / "anat" / "sub-01_T1w.nii.gz").write_bytes(b"hdr")

    zpath = package_bids_subset_for_nsg(bids, ["sub-01"], tmp_path / "pilot.zip")
    assert zpath.exists()
    with zipfile.ZipFile(zpath, "r") as zf:
        names = set(zf.namelist())
        assert "ds003126/dataset_description.json" in names
        assert "ds003126/sub-01/anat/sub-01_T1w.nii.gz" in names


def test_prompt10_preserved_etdd70_hashes():
    res = verify_etdd70_hashes(".")
    if res["7A_results"]["exists"]:
        assert all(v["match"] is True for v in res.values())

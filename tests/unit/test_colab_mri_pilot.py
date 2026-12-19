"""Unit and synthetic integration tests for Prompt 9B Colab MRI readiness, gates, and pilot helpers."""

from __future__ import annotations

import ast
import json
import subprocess
from pathlib import Path

import nibabel as nib
import numpy as np
import pandas as pd
import pytest

from dyslec.datasets.downloader import compute_file_checksum
from dyslec.preprocessing import (
    HISTORICAL_MISSING_EVENT_RUNS,
    assess_mri_storage_budget,
    audit_colab_runtime,
    audit_ds003126_missing_events_and_metadata,
    build_colab_workspace_paths,
    build_ds003126_eligibility_manifests,
    check_container_runtime_feasibility,
    discover_ds003126_dataset,
    record_pilot_manifest,
    run_bids_validator_subprocess,
    select_pilot_participant,
    validate_fmriprep_pilot_outputs,
    validate_freesurfer_license,
    verify_ds003126_checksums,
)
from scripts.acquire_ds003126 import acquire_ds003126


def _write_nii(path: Path, shape: tuple[int, ...], zooms: tuple[float, ...], ras: bool = True) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    data = np.zeros(shape, dtype=np.float32)
    affine = np.diag([zooms[0] if ras else -zooms[0], zooms[1], zooms[2], 1.0])
    img = nib.Nifti1Image(data, affine)
    img.header.set_zooms(zooms)
    nib.save(img, str(path))


def test_colab_mri_notebook_valid_nbformat_ast_and_safety_gates():
    nb_path = Path("notebooks/mri/DS003126_Colab_Environment_and_Preprocessing_Pilot.ipynb")
    assert nb_path.exists()
    nb = json.loads(nb_path.read_text(encoding="utf-8"))
    assert nb["nbformat"] == 4

    markdown_text = "\n".join("".join(c["source"]) for c in nb["cells"] if c["cell_type"] == "markdown")
    for idx in range(1, 16):
        assert f"## Section {idx} " in markdown_text

    code_sources = ["".join(c["source"]) for c in nb["cells"] if c["cell_type"] == "code"]
    assert len(code_sources) == 15
    for src in code_sources:
        ast.parse(src)

    combined_code = "\n".join(code_sources)
    assert "CONFIRM_DATASET_DOWNLOAD = False" in combined_code
    assert "CONFIRM_FMRIPREP_PILOT = False" in combined_code
    assert "MOUNT_GOOGLE_DRIVE = False" in combined_code
    assert "AIza" not in combined_code  # No hardcoded Google API keys/tokens


def test_workspace_paths_and_storage_budget_gates():
    paths = build_colab_workspace_paths(
        drive_root="/content/drive/MyDrive/Dyslec_MRI",
        local_work_root="/content/ds003126_work",
    )
    assert "Dyslec_MRI" in str(paths["raw_bids_dir"])
    assert "ds003126_work" in str(paths["work_dir"])
    assert str(paths["raw_bids_dir"]) != str(paths["work_dir"])

    blocked_local = assess_mri_storage_budget(
        local_free_gb=20.0,
        drive_free_gb=50.0,
        dataset_already_on_drive=True,
    )
    assert blocked_local["local_sufficient"] is False
    assert blocked_local["overall_sufficient"] is False

    unmounted_drive = assess_mri_storage_budget(
        local_free_gb=60.0,
        drive_free_gb=None,
        dataset_already_on_drive=False,
    )
    assert unmounted_drive["drive_sufficient"] is False
    assert unmounted_drive["overall_sufficient"] is False

    ok_budget = assess_mri_storage_budget(
        local_free_gb=60.0,
        drive_free_gb=40.0,
        dataset_already_on_drive=True,
        fs_no_reconall=False,
    )
    assert ok_budget["overall_sufficient"] is True


def test_acquire_ds003126_confirmation_and_version_gates(tmp_path):
    with pytest.raises(PermissionError, match="confirm_download=False"):
        acquire_ds003126(
            raw_dir=tmp_path / "raw",
            manifest_dir=tmp_path / "manifests",
            confirm_download=False,
        )
    with pytest.raises(ValueError, match="unexpected dataset version"):
        acquire_ds003126(
            raw_dir=tmp_path / "raw",
            manifest_dir=tmp_path / "manifests",
            confirm_download=True,
            expected_version="1.1.0",
        )


def test_discovery_checksum_six_missing_runs_and_pilot_selection(tmp_path):
    bids_dir = tmp_path / "ds003126"
    bids_dir.mkdir(parents=True)
    (bids_dir / "dataset_description.json").write_text(
        json.dumps({"Name": "ds003126", "DatasetVersion": "1.4.0"}), encoding="utf-8"
    )
    (bids_dir / "task-read_bold.json").write_text(
        json.dumps({"RepetitionTime": 2.34, "TaskName": "read"}), encoding="utf-8"
    )

    subjects = [
        ("sub-047EPKL011005", "TD"),
        ("sub-047EPKL011041", "TD"),
        ("sub-047EPKL011049", "TD"),
        ("sub-047EPKL012017", "DL"),
        ("sub-047EPKL012071", "DL"),
        ("sub-047EPKL013001", "SpD"),
    ]
    pd.DataFrame({
        "participant_id": [s[0] for s in subjects],
        "group": [s[1] for s in subjects],
        "age": [9.5] * len(subjects),
        "sex": ["F", "M", "F", "M", "F", "M"],
    }).to_csv(bids_dir / "participants.tsv", sep="\t", index=False)

    missing_set = set(HISTORICAL_MISSING_EVENT_RUNS)
    for sid, _ in subjects:
        _write_nii(bids_dir / sid / "anat" / f"{sid}_T1w.nii.gz", (4, 4, 4), (1.0, 1.0, 1.0), ras=True)
        for run in ("run-01", "run-02", "run-03"):
            nvols = 4 if (sid, run) == ("sub-047EPKL012017", "run-02") else 60
            _write_nii(
                bids_dir / sid / "func" / f"{sid}_task-read_{run}_bold.nii.gz",
                (4, 4, 4, nvols),
                (3.0, 3.0, 3.3, 2.34),
                ras=False,
            )
            if (sid, run) not in missing_set:
                pd.DataFrame({"onset": [0.0], "duration": [2.0], "trial_type": ["word"]}).to_csv(
                    bids_dir / sid / "func" / f"{sid}_task-read_{run}_events.tsv", sep="\t", index=False
                )

    disc = discover_ds003126_dataset([tmp_path / "absent", bids_dir])
    assert disc["found"] is True
    assert disc["description_version_field"] == "1.4.0"
    assert disc["subject_dir_count"] == 6

    # Checksum validation (pass & mismatch detection)
    part_rel = "participants.tsv"
    chk_csv = tmp_path / "checksums.csv"
    pd.DataFrame([{
        "dataset_id": "ds003126",
        "file_name": part_rel,
        "local_sha256": compute_file_checksum(bids_dir / part_rel, "sha256"),
    }]).to_csv(chk_csv, index=False)
    assert verify_ds003126_checksums(bids_dir, chk_csv)["passed"] is True
    pd.DataFrame([{
        "dataset_id": "ds003126",
        "file_name": part_rel,
        "local_sha256": "0" * 64,
    }]).to_csv(chk_csv, index=False)
    assert verify_ds003126_checksums(bids_dir, chk_csv)["passed"] is False

    # Audit six historically missing runs + dynamic group counts
    audit = audit_ds003126_missing_events_and_metadata(bids_dir)
    assert audit["total_missing_events_runs"] == 6
    assert audit["group_counts"] == {"TD": 3, "DL": 2, "SpD": 1}
    assert audit["root_bold_metadata"]["RepetitionTime"] == 2.34
    aborted = [r for r in audit["historical_six_runs_audit"] if r["subject_id"] == "sub-047EPKL012017"][0]
    assert aborted["incomplete_or_aborted_run"] is True
    no_ev = [r for r in audit["historical_six_runs_audit"] if r["subject_id"] == "sub-047EPKL012071"]
    assert all(r["remaining_valid_runs_for_subject"] == 0 for r in no_ev)

    # Eligibility manifests preserve sMRI vs task-fMRI distinction
    p_elig = tmp_path / "manifests" / "p_elig.csv"
    r_elig = tmp_path / "manifests" / "r_elig.csv"
    summary = build_ds003126_eligibility_manifests({
        "dataset_version": "1.4.0",
        "raw_bids_dir": str(bids_dir),
        "qc_output_dir": str(tmp_path / "qc"),
        "participant_eligibility_path": str(p_elig),
        "run_eligibility_path": str(r_elig),
        "primary_groups": ["DL", "TD"],
        "exploratory_groups": ["SpD"],
    })
    assert summary["primary_smri_eligible"] == 5
    assert summary["primary_task_fmri_eligible"] == 4
    assert summary["excluded_bold_runs"] == 6

    pick_pref = select_pilot_participant(p_elig, preferred_subject="sub-047EPKL011005", modality="task_fmri")
    assert pick_pref["selected_subject"] == "sub-047EPKL011005"
    assert pick_pref["selection_basis"] == "prespecified_preferred_pilot"

    pick_fb = select_pilot_participant(p_elig, preferred_subject="sub-047EPKL012071", modality="task_fmri")
    assert pick_fb["selected_subject"] == "sub-047EPKL011005"
    assert pick_fb["selection_basis"].startswith("deterministic_fallback")


def test_container_runtime_gate_blocked_vs_ready(monkeypatch, tmp_path):
    # Case 1: docker binary exists on Colab/sandbox, but daemon is unreachable -> BLOCKED
    monkeypatch.setattr("shutil.which", lambda name: "/usr/bin/docker" if name == "docker" else None)

    def _fake_run(cmd, **kwargs):
        if cmd[1] == "--version":
            return subprocess.CompletedProcess(cmd, 0, stdout="Docker version 28.4.0\n", stderr="")
        return subprocess.CompletedProcess(cmd, 1, stdout="", stderr="Cannot connect to the Docker daemon")

    monkeypatch.setattr("subprocess.run", _fake_run)
    blocked = check_container_runtime_feasibility("24.1.1", scratch_dir=tmp_path)
    assert blocked["status"] == "BLOCKED"
    assert blocked["pilot_allowed"] is False

    # Case 2: docker daemon healthy -> READY
    def _ok_run(cmd, **kwargs):
        return subprocess.CompletedProcess(cmd, 0, stdout="OK\n", stderr="")

    monkeypatch.setattr("subprocess.run", _ok_run)
    ready = check_container_runtime_feasibility("24.1.1", scratch_dir=tmp_path)
    assert ready["status"] == "READY"
    assert ready["pilot_allowed"] is True
    assert ready["recommended_runtime"] == "docker"


def test_freesurfer_license_and_pilot_derivative_validation(tmp_path):
    lic = tmp_path / "license.txt"
    assert validate_freesurfer_license(lic)["available"] is False
    lic.write_text("researcher@example.edu\n12345\n *DUMMY_KEY_DO_NOT_LOG\n", encoding="utf-8")
    res_lic = validate_freesurfer_license(lic)
    assert res_lic["available"] is True
    assert "DUMMY_KEY" not in json.dumps(res_lic)

    deriv = tmp_path / "fmriprep"
    sid = "sub-047EPKL011005"
    (deriv / sid / "anat").mkdir(parents=True)
    (deriv / sid / "func").mkdir(parents=True)
    (deriv / f"{sid}.html").write_text("<html><body>QC Report</body></html>", encoding="utf-8")
    _write_nii(deriv / sid / "anat" / f"{sid}_space-MNI152NLin2009cAsym_res-2_desc-preproc_T1w.nii.gz", (4, 4, 4), (2.0, 2.0, 2.0))
    _write_nii(deriv / sid / "func" / f"{sid}_task-read_run-01_space-MNI152NLin2009cAsym_res-2_desc-preproc_bold.nii.gz", (4, 4, 4, 5), (2.0, 2.0, 2.0, 2.34))
    _write_nii(deriv / sid / "func" / f"{sid}_task-read_run-01_space-MNI152NLin2009cAsym_res-2_desc-brain_mask.nii.gz", (4, 4, 4), (2.0, 2.0, 2.0))
    pd.DataFrame({
        "trans_x": [0.0, 0.1],
        "rot_x": [0.0, 0.01],
        "framewise_displacement": [0.0, 0.15],
        "dvars": [1.0, 1.1],
        "a_comp_cor_00": [0.2, -0.1],
        "cosine_00": [0.1, 0.2],
    }).to_csv(deriv / sid / "func" / f"{sid}_task-read_run-01_desc-confounds_timeseries.tsv", sep="\t", index=False)

    val = validate_fmriprep_pilot_outputs(deriv, sid)
    assert val["status"] == "PASS"
    assert val["n_t1w_preproc"] == 1
    assert val["n_bold_preproc"] == 1
    assert val["confounds_summary"][f"{sid}_task-read_run-01_desc-confounds_timeseries.tsv"]["has_acompcor"] is True

    m_path = record_pilot_manifest(tmp_path / "manifests" / "pilot.json", {"subject_id": sid, "status": "dry_run"})
    assert m_path.exists()
    rt = audit_colab_runtime(local_path=tmp_path, check_network=False)
    assert "python_version" in rt and "nibabel" in rt["packages"]
    assert run_bids_validator_subprocess(tmp_path)["status"] in {"NOT_AVAILABLE", "PASS", "ERRORS_OR_WARNINGS"}

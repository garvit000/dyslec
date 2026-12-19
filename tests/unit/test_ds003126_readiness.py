"""Unit and integration tests for ds003126 cohort eligibility, BIDS metadata, and MRI runner guards."""

from __future__ import annotations

import json
from pathlib import Path

import nibabel as nib
import numpy as np
import pandas as pd
import pytest

from dyslec.datasets import check_bids_structure
from dyslec.preprocessing import (
    StorageManager,
    build_ds003126_eligibility_manifests,
    select_eligible_participants,
)


def _write_nifti(path: Path, shape: tuple[int, ...], zooms: tuple[float, ...], ras: bool = True) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    data = np.zeros(shape, dtype=np.float32)
    affine = np.diag([zooms[0] if ras else -zooms[0], zooms[1], zooms[2], 1.0])
    img = nib.Nifti1Image(data, affine)
    img.header.set_zooms(zooms)
    nib.save(img, str(path))


def test_storage_manager_handles_nonexistent_scratch_path(tmp_path):
    mgr = StorageManager(
        protected_paths=[tmp_path / "raw"],
        allowed_temp_dirs=[tmp_path / "scratch"],
        min_free_reserve_gb=0.001,
    )
    nested_missing = tmp_path / "scratch" / "fmriprep_work" / "sub-01"
    free_gb = mgr.ensure_disk_reserve(nested_missing, required_gb=0.001)
    assert free_gb > 0.0


def test_ds003126_eligibility_manifest_synthetic_bids(tmp_path):
    bids_dir = tmp_path / "ds003126"
    qc_dir = tmp_path / "qc"
    bids_dir.mkdir(parents=True)
    (bids_dir / "dataset_description.json").write_text(
        json.dumps({"Name": "ds003126", "BIDSVersion": "1.6.0"}), encoding="utf-8"
    )
    (bids_dir / "task-read_bold.json").write_text(
        json.dumps({"RepetitionTime": 2.34, "TaskName": "read"}), encoding="utf-8"
    )

    # 3 participants mirroring real ds003126 edge cases:
    # 1) TD with T1w + 2 BOLD + 2 events (eligible both)
    # 2) DL with T1w + 2 BOLD + 0 events (eligible sMRI only, excluded task-fMRI)
    # 3) SpD with T1w + 1 BOLD + 1 events (exploratory only)
    pd.DataFrame({
        "participant_id": ["sub-TD01", "sub-DL01", "sub-SPD01"],
        "group": ["TD", "DL", "SpD"],
        "age": [9.0, 10.0, 8.5],
        "sex": ["F", "M", "F"],
    }).to_csv(bids_dir / "participants.tsv", sep="\t", index=False)

    # sub-TD01
    _write_nifti(bids_dir / "sub-TD01" / "anat" / "sub-TD01_T1w.nii.gz", (4, 4, 4), (1.0, 1.0, 1.0), ras=True)
    for run in ("01", "02"):
        _write_nifti(bids_dir / "sub-TD01" / "func" / f"sub-TD01_task-read_run-{run}_bold.nii.gz", (4, 4, 4, 5), (3.0, 3.0, 3.3, 2.34), ras=False)
        pd.DataFrame({"onset": [0.0], "duration": [2.0], "trial_type": ["word"]}).to_csv(
            bids_dir / "sub-TD01" / "func" / f"sub-TD01_task-read_run-{run}_events.tsv", sep="\t", index=False
        )

    # sub-DL01 (missing events for both runs, like sub-047EPKL012071)
    _write_nifti(bids_dir / "sub-DL01" / "anat" / "sub-DL01_T1w.nii.gz", (4, 4, 4), (1.0, 1.0, 1.0), ras=True)
    for run in ("01", "02"):
        _write_nifti(bids_dir / "sub-DL01" / "func" / f"sub-DL01_task-read_run-{run}_bold.nii.gz", (4, 4, 4, 5), (3.0, 3.0, 3.3, 2.34), ras=False)

    # sub-SPD01
    _write_nifti(bids_dir / "sub-SPD01" / "anat" / "sub-SPD01_T1w.nii.gz", (4, 4, 4), (1.0, 1.0, 1.0), ras=True)
    _write_nifti(bids_dir / "sub-SPD01" / "func" / "sub-SPD01_task-read_run-01_bold.nii.gz", (4, 4, 4, 5), (3.0, 3.0, 3.3, 2.34), ras=False)
    pd.DataFrame({"onset": [0.0], "duration": [2.0], "trial_type": ["word"]}).to_csv(
        bids_dir / "sub-SPD01" / "func" / "sub-SPD01_task-read_run-01_events.tsv", sep="\t", index=False
    )

    bids_res = check_bids_structure(bids_dir)
    assert bids_res.is_valid
    assert bids_res.n_participants == 3

    p_elig = tmp_path / "manifests" / "participant_elig.csv"
    r_elig = tmp_path / "manifests" / "run_elig.csv"
    summary = build_ds003126_eligibility_manifests({
        "dataset_version": "1.4.0",
        "raw_bids_dir": str(bids_dir),
        "qc_output_dir": str(qc_dir),
        "participant_eligibility_path": str(p_elig),
        "run_eligibility_path": str(r_elig),
        "primary_groups": ["DL", "TD"],
        "exploratory_groups": ["SpD"],
    })
    assert summary["primary_smri_eligible"] == 2
    assert summary["primary_task_fmri_eligible"] == 1

    smri_subs = select_eligible_participants(p_elig, include_exploratory_spd=False, modality="smri")
    fmri_subs = select_eligible_participants(p_elig, include_exploratory_spd=False, modality="task_fmri")
    assert smri_subs == ["sub-TD01", "sub-DL01"]
    assert fmri_subs == ["sub-TD01"]
    with pytest.raises(ValueError, match="Unsupported modality"):
        select_eligible_participants(p_elig, modality="dwi")  # type: ignore[arg-type]

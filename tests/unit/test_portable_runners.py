"""Unit tests for portable MRI runners, cloud_vm config, Colab setup, and ETDD70 zero-gaze check."""

import json
from pathlib import Path

import pandas as pd

from dyslec.config import load_environment_config
from dyslec.preprocessing import (
    ETDD70Preprocessor,
    FMRIPrepSpec,
    PortableFMRIPrepBatchRunner,
    StorageManager,
    build_fmriprep_command,
    select_eligible_participants,
)
from scripts.colab_setup import verify_colab_environment


def test_cloud_vm_config_loads():
    cfg = load_environment_config("configs/environments/cloud_vm.yaml")
    assert cfg.environment_id == "cloud_vm"
    assert cfg.allow_cloud_upload is False
    assert cfg.max_ram_gb == 32.0


def test_fmriprep_command_generation_docker_and_apptainer(tmp_path):
    spec_docker = FMRIPrepSpec(
        runtime="docker",
        fmriprep_version="24.1.1",
        bids_dir=tmp_path / "raw",
        derivatives_dir=tmp_path / "out",
        work_dir=tmp_path / "work",
        fs_license_path=tmp_path / "license.txt",
        templateflow_dir=tmp_path / "tf",
        nthreads=4,
        omp_nthreads=2,
        mem_mb=12000,
    )
    cmd_docker = build_fmriprep_command(spec_docker, "sub-047EPKL011005")
    assert cmd_docker[0] == "docker"
    assert "nipreps/fmriprep:24.1.1" in cmd_docker
    assert "--participant-label" in cmd_docker
    assert "047EPKL011005" in cmd_docker
    assert "--mem-mb" in cmd_docker and "12000" in cmd_docker

    spec_app = FMRIPrepSpec(
        runtime="apptainer",
        fmriprep_version="24.1.1",
        sif_image_path=Path("containers/fmriprep-24.1.1.sif"),
        fs_no_reconall=True,
    )
    cmd_app = build_fmriprep_command(spec_app, "sub-047EPKL011005")
    assert cmd_app[0] == "apptainer"
    assert "--cleanenv" in cmd_app
    assert "--fs-no-reconall" in cmd_app


def test_batch_runner_dry_run_and_resumable_skip(tmp_path):
    elig_csv = tmp_path / "elig.csv"
    pd.DataFrame({
        "subject_id": ["sub-01", "sub-02", "sub-03"],
        "eligible_primary_smri": [True, True, False],
        "eligible_exploratory_spd_smri": [False, False, True],
    }).to_csv(elig_csv, index=False)

    primary = select_eligible_participants(elig_csv, include_exploratory_spd=False)
    assert primary == ["sub-01", "sub-02"]
    with_spd = select_eligible_participants(elig_csv, include_exploratory_spd=True)
    assert with_spd == ["sub-01", "sub-02", "sub-03"]

    status_file = tmp_path / "status.json"
    status_file.write_text(
        json.dumps({"sub-01": {"subject_id": "sub-01", "status": "completed"}}),
        encoding="utf-8",
    )
    storage = StorageManager(
        protected_paths=[tmp_path / "raw"],
        allowed_temp_dirs=[tmp_path / "work"],
    )
    runner = PortableFMRIPrepBatchRunner(
        spec=FMRIPrepSpec(runtime="apptainer", work_dir=tmp_path / "work"),
        storage_manager=storage,
        status_path=status_file,
    )
    res = runner.run_batch(primary, dry_run=True, resume=True)
    assert res[0]["status"] == "skipped_already_completed"
    assert res[1]["status"] == "dry_run"
    assert "02" in res[1]["command"]


def test_etdd70_zero_gaze_blink_detection(tmp_path):
    pre = ETDD70Preprocessor({"qc_output_dir": str(tmp_path / "qc")})
    df = pd.DataFrame({
        "time": [1, 5, 9, 13],
        "gaze_x_left": [0.0, 100.0, 110.0, 120.0],
        "gaze_y_left": [0.0, 200.0, 205.0, 210.0],
        "gaze_x_right": [0.0, 101.0, 111.0, 121.0],
        "gaze_y_right": [0.0, 201.0, 206.0, 211.0],
        "pupil_left": [0.0, 3.5, 3.6, 3.5],
        "pupil_right": [0.0, 3.4, 3.5, 3.4],
    })
    stats = pre._inspect_dataframe(df, "raw")
    assert stats["missing_gaze_pct"] == 0.0
    assert stats["zero_gaze_both_pct"] == 25.0


def test_colab_setup_and_notebook_valid():
    summary = verify_colab_environment("configs/environments/colab.yaml")
    assert summary["environment_id"] == "colab"
    assert summary["allow_cloud_upload"] is False
    assert summary["outer_folds"] == 5

    nb = json.loads(Path("notebooks/dyslec_colab_runner.ipynb").read_text(encoding="utf-8"))
    assert nb["nbformat"] == 4
    assert any("verify_colab_environment" in "".join(c["source"]) for c in nb["cells"])

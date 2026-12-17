"""Unit and integration tests for Stage 5 preprocessing, storage safety, and environment configs."""

from pathlib import Path

import pandas as pd
import pytest

from dyslec.config import load_environment_config
from dyslec.preprocessing import (
    ETDD70Preprocessor,
    StorageManager,
    StorageSafetyError,
    Taran2024Preprocessor,
    is_appledouble_artifact,
)
from dyslec.preprocessing.etdd70 import APPLEDOUBLE_MAGIC


def test_environment_configs_load_safely():
    for env_name in ("local_windows", "colab", "hpc"):
        cfg = load_environment_config(f"configs/environments/{env_name}.yaml")
        assert cfg.environment_id == env_name
        assert cfg.allow_cloud_upload is False


def test_taran_preprocessor_is_blocked(tmp_path):
    pre = Taran2024Preprocessor(config={}, status_path=tmp_path / "status.json")
    with pytest.raises(PermissionError, match="BLOCKED_PENDING_PERMISSION"):
        pre.run()


def test_storage_manager_safety_guards(tmp_path):
    raw_dir = tmp_path / "data" / "raw"
    manifest_dir = tmp_path / "data" / "manifests"
    tmp_work = tmp_path / "data" / "tmp_work"
    outside_dir = tmp_path / "other"
    for d in (raw_dir, manifest_dir, tmp_work, outside_dir):
        d.mkdir(parents=True, exist_ok=True)

    temp_file = tmp_work / "scratch.nii"
    temp_file.write_text("temp", encoding="utf-8")
    log_file = tmp_work / "run.log"
    log_file.write_text("keep log", encoding="utf-8")

    mgr = StorageManager(
        protected_paths=[raw_dir, manifest_dir],
        allowed_temp_dirs=[tmp_work],
        audit_log_path=tmp_path / "outputs" / "cleanup_audit.jsonl",
        min_free_reserve_gb=0.001,
    )

    with pytest.raises(StorageSafetyError, match="protected"):
        mgr.clean_temp_dir(raw_dir, validation_passed=True, dry_run=False)

    with pytest.raises(StorageSafetyError, match="outside allowed"):
        mgr.clean_temp_dir(outside_dir, validation_passed=True, dry_run=False)

    skipped = mgr.clean_temp_dir(tmp_work, validation_passed=False, dry_run=False)
    assert skipped.status == "skipped_validation_not_passed"
    assert temp_file.exists()

    dry = mgr.clean_temp_dir(tmp_work, validation_passed=True, dry_run=True)
    assert dry.status == "dry_run"
    assert dry.deleted_files == 1
    assert temp_file.exists()

    cleaned = mgr.clean_temp_dir(tmp_work, validation_passed=True, dry_run=False, preserve_logs=True)
    assert cleaned.status == "cleaned"
    assert not temp_file.exists()
    assert log_file.exists()

    with pytest.raises(StorageSafetyError, match="below minimum safe reserve"):
        mgr.ensure_disk_reserve(tmp_path, required_gb=1e9)


def test_etdd70_preprocessor_excludes_appledouble_and_preserves_tasks(tmp_path):
    raw_dir = tmp_path / "raw_etdd"
    raw_dir.mkdir()
    processed_dir = tmp_path / "processed_etdd"
    qc_dir = tmp_path / "qc_etdd"
    manifest_path = tmp_path / "manifest.csv"
    labels_csv = tmp_path / "labels.csv"

    pd.DataFrame({
        "subject_id": ["1001", "1002"],
        "class_id": [1, 0],
        "label": ["dyslexic", "non-dyslexic"],
    }).to_csv(labels_csv, index=False)

    tasks = ["T1_Syllables", "T4_Meaningful_Text", "T5_Pseudo_Text"]
    for sid in ("1001", "1002"):
        for task in tasks:
            # Create valid AppleDouble artifact that MUST be ignored
            dot_file = raw_dir / f"._Subject_{sid}_{task}_raw.csv"
            dot_file.write_bytes(APPLEDOUBLE_MAGIC + b"\x00" * 20)
            assert is_appledouble_artifact(dot_file) is True

            pd.DataFrame({
                "time": [1, 5, 9],
                "gaze_x_left": [100.0, 110.0, 120.0],
                "gaze_y_left": [200.0, 200.0, 205.0],
                "gaze_x_right": [101.0, 111.0, 121.0],
                "gaze_y_right": [201.0, 201.0, 206.0],
                "pupil_left": [3.5, 3.6, 3.5],
                "pupil_right": [3.4, 3.5, 3.4],
                "stimfile": ["s.jpg", "s.jpg", "s.jpg"],
                "subject_id": [int(sid)] * 3,
            }).to_csv(raw_dir / f"Subject_{sid}_{task}_raw.csv", index=False)

            pd.DataFrame({"id": [0], "duration_ms": [200.0]}).to_csv(
                raw_dir / f"Subject_{sid}_{task}_fixations.csv", index=False
            )
            pd.DataFrame({"id": [0], "duration_ms": [40.0]}).to_csv(
                raw_dir / f"Subject_{sid}_{task}_saccades.csv", index=False
            )
            pd.DataFrame({"sid": [int(sid)], "n_fix_trial": [10], "mean_fix_dur_trial": [200.0]}).to_csv(
                raw_dir / f"Subject_{sid}_{task}_metrics.csv", index=False
            )

    cfg = {
        "raw_data_dir": str(raw_dir),
        "labels_csv": str(labels_csv),
        "processed_dir": str(processed_dir),
        "qc_output_dir": str(qc_dir),
        "manifest_path": str(manifest_path),
        "tasks": tasks,
        "qc_thresholds": {"min_tasks_required": 3, "max_raw_missing_gaze_pct": 50.0},
    }
    pre = ETDD70Preprocessor(cfg)
    summary = pre.run()

    assert summary["n_participants_total"] == 2
    assert summary["n_participants_eligible"] == 2
    assert summary["appledouble_audit"]["appledouble_files_found"] == 6
    assert summary["appledouble_audit"]["appledouble_magic_verified"] == 6
    assert not list(processed_dir.rglob("._*"))
    assert (qc_dir / "qc_summary.json").exists()
    assert (qc_dir / "missingness_summary.csv").exists()
    assert (qc_dir / "participant_qc_and_exclusions.csv").exists()
    assert manifest_path.exists()

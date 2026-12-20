"""Unit tests for Kaggle-first MRI config, 4 modular notebooks, storage guards, and batch recovery."""

from __future__ import annotations

import ast
import json
from pathlib import Path

import pytest

from dyslec.config import load_environment_config
from dyslec.preprocessing import (
    ResumableCohortBatchManager,
    assess_kaggle_storage_budget,
    build_kaggle_workspace_paths,
    run_kaggle_runtime_diagnostics,
    verify_openneuro_confirmation_gate,
)


def test_kaggle_env_config_and_workspace_paths():
    cfg = load_environment_config("configs/environments/kaggle.yaml")
    assert cfg.environment_id == "kaggle"
    assert cfg.allow_cloud_upload is False
    assert "/kaggle/tmp" in cfg.raw_data_dir
    assert "/kaggle/working" in cfg.processed_data_dir
    assert "drive" not in str(cfg).lower()

    paths = build_kaggle_workspace_paths()
    assert str(paths["raw_bids_dir"]).replace("\\", "/").startswith("/kaggle/tmp")
    assert str(paths["derivatives_dir"]).replace("\\", "/").startswith("/kaggle/working")


def test_all_four_kaggle_notebooks_valid_ast_and_safety_gates():
    expected_gates = {
        "Kaggle_Runtime_Diagnostics.ipynb": "run_kaggle_runtime_diagnostics",
        "DS003126_Kaggle_Real_Data_Pilot.ipynb": "CONFIRM_OPENNEURO_DOWNLOAD = False",
        "DS003126_Kaggle_Batch_Processing.ipynb": "CONFIRM_BATCH_RUN = False",
        "DS003126_Kaggle_Feature_Extraction.ipynb": "allow_synthetic_test_only=False",
    }
    for nb_name, required_token in expected_gates.items():
        path = Path("notebooks/mri") / nb_name
        assert path.exists(), f"Missing required notebook: {path}"
        nb = json.loads(path.read_text(encoding="utf-8"))
        assert nb["nbformat"] == 4
        code_cells = ["".join(c["source"]) for c in nb["cells"] if c["cell_type"] == "code"]
        assert len(code_cells) >= 3
        for code in code_cells:
            ast.parse(code)
        combined = "\n".join(code_cells)
        assert required_token in combined
        assert "from google.colab import drive" not in combined

    pilot_src = "\n".join(
        "".join(c["source"])
        for c in json.loads(
            Path("notebooks/mri/DS003126_Kaggle_Real_Data_Pilot.ipynb").read_text(encoding="utf-8")
        )["cells"]
        if c["cell_type"] == "code"
    )
    assert "CONFIRM_REAL_PILOT = False" in pilot_src


def test_kaggle_runtime_diagnostics_storage_budget_and_download_gate(tmp_path):
    diag = run_kaggle_runtime_diagnostics(working_dir=tmp_path, tmp_dir=tmp_path, check_network=False)
    assert diag["cpu_count"] >= 1
    assert diag["container_gate"]["status"] in {"BLOCKED", "READY"}

    # Exceeding 20 GB Kaggle /kaggle/working output cap must block
    over_cap = assess_kaggle_storage_budget(
        tmp_free_gb=60.0,
        working_free_gb=25.0,
        n_subjects_in_batch=58,
        fs_no_reconall=False,
        kaggle_working_output_cap_gb=20.0,
    )
    assert over_cap["working_sufficient"] is False
    assert over_cap["overall_sufficient"] is False

    # Chunked 5-subject batch passes cleanly when /kaggle/tmp >= 42 GB & working >= 3 GB
    chunk_ok = assess_kaggle_storage_budget(
        tmp_free_gb=50.0,
        working_free_gb=18.0,
        n_subjects_in_batch=5,
        require_container_image=True,
    )
    assert chunk_ok["overall_sufficient"] is True

    with pytest.raises(PermissionError, match="CONFIRM_OPENNEURO_DOWNLOAD"):
        verify_openneuro_confirmation_gate(confirm_download=False, free_tmp_gb=50.0)
    with pytest.raises(OSError, match="Insufficient /kaggle/tmp space"):
        verify_openneuro_confirmation_gate(confirm_download=True, free_tmp_gb=2.0, required_gb=5.0)


def test_resumable_batch_manager_checkpoint_integrity_and_failure_recovery(tmp_path):
    state_path = tmp_path / "manifests" / "batch_state.json"
    deriv_dir = tmp_path / "fmriprep"
    mgr = ResumableCohortBatchManager(state_path=state_path, derivatives_dir=deriv_dir)
    mgr.initialize_subjects({
        "sub-01": {"runs_valid": ["run-01", "run-02"], "runs_excluded": []},
        "sub-02": {"runs_valid": ["run-01"], "runs_excluded": ["run-02"]},
        "sub-03": {"runs_valid": ["run-01"], "runs_excluded": []},
    })
    assert mgr.select_next_batch(batch_size=2) == ["sub-01", "sub-02"]

    def _mock_worker(sid: str) -> bool:
        if sid == "sub-02":
            return False
        deriv_dir.mkdir(parents=True, exist_ok=True)
        (deriv_dir / f"{sid}.html").write_text("<html>OK</html>", encoding="utf-8")
        (deriv_dir / sid).mkdir(exist_ok=True)
        return True

    assert mgr.process_subject("sub-01", _mock_worker) == "completed"
    assert mgr.process_subject("sub-02", _mock_worker) == "failed"

    # Restart simulation: sub-01 skipped safely without calling worker
    mgr_restarted = ResumableCohortBatchManager(state_path=state_path, derivatives_dir=deriv_dir)
    assert mgr_restarted.process_subject("sub-01", lambda _s: (_ for _ in ()).throw(AssertionError("Should skip"))) == "skipped_verified_completed"
    assert mgr_restarted.select_next_batch(batch_size=5, retry_failed=False) == ["sub-03"]

    # Simulate missing output on disk -> manager downgrades sub-01 back to pending
    (deriv_dir / "sub-01.html").unlink()
    downgraded = mgr_restarted.verify_completed_integrity()
    assert downgraded == ["sub-01"]
    assert "sub-01" in mgr_restarted.select_next_batch(batch_size=5)

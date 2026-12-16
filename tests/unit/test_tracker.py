"""Unit tests for ExperimentTracker and manifest validation."""

from dyslec.experiments import ExperimentTracker, validate_manifest


def test_tracker_records_completed_and_failed_runs(tmp_path):
    tracker_ok = ExperimentTracker(
        outputs_dir=tmp_path,
        experiment_id="baseline_vs_optimised",
        dataset_id="etdd70",
        random_seed=42,
        run_id="run_ok",
    )
    tracker_ok.save_config_snapshot({"outer_folds": 5, "primary_metric": "roc_auc"})
    tracker_ok.mark_completed()

    manifest_ok = validate_manifest(tracker_ok.manifest_path)
    assert manifest_ok["status"] == "completed"
    assert "config_snapshot" in manifest_ok["artifacts"]

    tracker_fail = ExperimentTracker(
        outputs_dir=tmp_path,
        experiment_id="baseline_vs_optimised",
        dataset_id="ds003126",
        random_seed=42,
        run_id="run_fail",
    )
    tracker_fail.mark_failed("Missing preprocessed derivatives")

    manifest_fail = validate_manifest(tracker_fail.manifest_path)
    assert manifest_fail["status"] == "failed"
    assert manifest_fail["error"] == "Missing preprocessed derivatives"

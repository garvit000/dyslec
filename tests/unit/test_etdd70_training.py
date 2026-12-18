"""Unit and integration tests for Prompt 7A ETDD70 training, nested CV, and leakage guards."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from dyslec.experiments.etdd70_runner import (
    ETDD70TrainingRunner,
    verify_etdd70_cohort,
    verify_outer_splits_integrity,
)
from dyslec.experiments.metrics import compute_binary_classification_metrics
from dyslec.experiments.models import ALL_MODEL_NAMES, CorrelationThresholdFilter, build_model_spec
from dyslec.experiments.splits import ParticipantSplitManager


def test_correlation_threshold_filter_in_fold():
    rng = np.random.default_rng(42)
    x0 = rng.normal(size=30)
    x1 = x0 * 2.0 + 1.0  # |r| = 1.0 with x0
    x2 = np.zeros(30)     # constant column
    x3 = rng.normal(size=30)
    X_train = np.column_stack([x0, x1, x2, x3])

    flt_off = CorrelationThresholdFilter(threshold=None).fit(X_train)
    assert flt_off.transform(X_train).shape == (30, 4)

    flt_on = CorrelationThresholdFilter(threshold=0.98).fit(X_train)
    support = flt_on.get_support()
    assert support.tolist() == [True, False, True, True]
    assert flt_on.transform(X_train).shape == (30, 3)


def test_pipeline_scaling_policy_by_model_family():
    for name in ALL_MODEL_NAMES:
        spec = build_model_spec(name, random_seed=42, randomized_n_iter=4)
        step_names = [s[0] for s in spec["pipeline"].steps]
        if name in {"logistic_regression", "svm"}:
            assert "scaler" in step_names
        else:
            assert "scaler" not in step_names


def test_compute_binary_classification_metrics_exact():
    y_true = np.array([1, 1, 0, 0])
    y_pred = np.array([1, 0, 0, 1])
    y_score = np.array([0.9, 0.4, 0.1, 0.6])
    m = compute_binary_classification_metrics(y_true, y_pred, y_score)
    assert m["tp"] == 1 and m["fn"] == 1 and m["tn"] == 1 and m["fp"] == 1
    assert m["sensitivity"] == pytest.approx(0.5)
    assert m["specificity"] == pytest.approx(0.5)
    assert m["balanced_accuracy"] == pytest.approx(0.5)
    assert m["accuracy"] == pytest.approx(0.5)
    assert m["f1"] == pytest.approx(0.5)
    assert m["roc_auc"] == pytest.approx(0.75)


def _create_synthetic_etdd70_features(base_dir: Path, n_participants: int = 20):
    rng = np.random.default_rng(42)
    feat_dir = base_dir / "features"
    feat_dir.mkdir(parents=True, exist_ok=True)
    sids = [f"10{i:02d}" for i in range(n_participants)]
    y = np.array([1 if i < n_participants // 2 else 0 for i in range(n_participants)])
    labels_df = pd.DataFrame({
        "subject_id": sids,
        "original_label": ["dyslexic" if v == 1 else "non-dyslexic" for v in y],
        "mapped_label": y,
    })
    labels_df.to_parquet(feat_dir / "etdd70_labels.parquet", index=False)

    qc_df = pd.DataFrame({
        "subject_id": sids,
        "T1_qc_zero_gaze_both_pct": rng.uniform(0, 5, size=n_participants),
    })
    qc_df.to_parquet(feat_dir / "etdd70_qc_pupil_separate.parquet", index=False)

    def _make_table(n_cols: int, prefix: str) -> pd.DataFrame:
        data = {"subject_id": sids}
        signal = y * 1.2 + rng.normal(0, 0.5, size=n_participants)
        data[f"{prefix}_signal"] = signal
        data[f"{prefix}_collinear"] = signal * 3.0 - 0.5  # |r| = 1.0
        data[f"{prefix}_const"] = np.zeros(n_participants)
        for c in range(3, n_cols):
            data[f"{prefix}_f{c}"] = rng.normal(size=n_participants)
        return pd.DataFrame(data)

    _make_table(5, "T1").to_parquet(feat_dir / "etdd70_features_T1_Syllables.parquet", index=False)
    _make_table(5, "T4").to_parquet(feat_dir / "etdd70_features_T4_Meaningful_Text.parquet", index=False)
    _make_table(5, "T5").to_parquet(feat_dir / "etdd70_features_T5_Pseudo_Text.parquet", index=False)
    _make_table(10, "C3").to_parquet(feat_dir / "etdd70_features_combined_3task.parquet", index=False)
    _make_table(12, "C4").to_parquet(feat_dir / "etdd70_features_combined_with_contrasts.parquet", index=False)

    cfg = {
        "experiment_id": "etdd70_prompt7a_test",
        "dataset_id": "etdd70",
        "random_seed": 42,
        "n_jobs_search": 1,
        "max_estimated_runtime_minutes": 10.0,
        "resume": True,
        "paths": {
            "features_dir": str(feat_dir),
            "labels_file": str(feat_dir / "etdd70_labels.parquet"),
            "qc_pupil_file": str(feat_dir / "etdd70_qc_pupil_separate.parquet"),
            "outputs_dir": str(base_dir / "outputs"),
        },
        "cohort_assertions": {
            "expected_participants": n_participants,
            "expected_positive_count": n_participants // 2,
            "expected_negative_count": n_participants // 2,
            "positive_class_label": "dyslexic",
            "positive_class_value": 1,
            "forbidden_columns": ["subject_id", "trialid", "label"],
        },
        "feature_sets": [
            {"key": "E1_T1_Syllables", "name": "T1_Syllables", "file": "etdd70_features_T1_Syllables.parquet", "expected_features": 5, "role": "secondary"},
            {"key": "E4_combined_3task", "name": "combined_3task", "file": "etdd70_features_combined_3task.parquet", "expected_features": 10, "role": "primary"},
        ],
        "models": ["dummy", "logistic_regression", "svm", "random_forest", "xgboost", "lightgbm"],
        "model_selection": {
            "enabled": True,
            "primary_feature_set_key": "E4_combined_3task",
            "candidate_models": ["logistic_regression", "svm", "random_forest", "xgboost", "lightgbm"],
        },
        "cross_validation": {
            "strategy": "nested_stratified_group_kfold",
            "outer_folds": 5,
            "inner_folds": 3,
            "group_column": "subject_id",
            "random_seed": 42,
        },
        "optimisation": {
            "primary_metric": "balanced_accuracy",
            "secondary_metrics": ["f1", "roc_auc", "sensitivity", "specificity"],
            "randomized_n_iter": 2,
        },
    }
    return cfg


def test_verify_cohort_rejects_forbidden_column(tmp_path):
    cfg = _create_synthetic_etdd70_features(tmp_path, n_participants=20)
    t1_path = tmp_path / "features" / "etdd70_features_T1_Syllables.parquet"
    df = pd.read_parquet(t1_path)
    df["trialid"] = 1
    df = df.drop(columns=["T1_f4"])
    df.to_parquet(t1_path, index=False)

    with pytest.raises(ValueError, match="Forbidden columns"):
        verify_etdd70_cohort(cfg)


def test_end_to_end_training_runner_and_resume(tmp_path):
    cfg = _create_synthetic_etdd70_features(tmp_path, n_participants=20)
    runner = ETDD70TrainingRunner(cfg, run_id="test_run")
    manifest = runner.run()

    assert manifest["n_participants"] == 20
    assert manifest["n_configurations_completed"] == 12
    assert manifest["n_configurations_failed"] == 0

    run_dir = runner.run_dir
    assert (run_dir / "experiment_results.csv").exists()
    assert (run_dir / "fold_metrics.csv").exists()
    assert (run_dir / "hyperparameter_search_results.csv").exists()
    assert (run_dir / "oof_predictions.csv").exists()
    assert (run_dir / "nested_model_selection_results.csv").exists()
    assert (run_dir / "nested_model_selection_oof.csv").exists()
    assert (run_dir / "plots" / "roc_curves_e4.png").exists()

    # Check in-fold constant removal reduced retained features below 10 for E4
    fold_df = pd.read_csv(run_dir / "fold_metrics.csv")
    e4_folds = fold_df[fold_df["feature_set_key"] == "E4_combined_3task"]
    assert (e4_folds["n_features_retained"] <= 9).all()

    # Check OOF has exactly 20 unique participants per model
    sel_oof = pd.read_csv(run_dir / "nested_model_selection_oof.csv")
    assert len(sel_oof) == 20
    assert sel_oof["subject_id"].nunique() == 20

    # Check outer split manifest integrity
    with (run_dir / "split_manifest.json").open("r", encoding="utf-8") as fh:
        sm = json.load(fh)
    all_test = [p for f in sm["folds"] for p in f["test_participants"]]
    assert len(all_test) == 20 and len(set(all_test)) == 20

    # Resume run should succeed cleanly using checkpoints
    runner_resume = ETDD70TrainingRunner(cfg, run_id="test_run")
    manifest_resumed = runner_resume.run()
    assert manifest_resumed["n_configurations_completed"] == 12

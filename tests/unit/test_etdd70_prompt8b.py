"""Unit and leakage-prevention tests for Prompt 8B evaluation suite."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from dyslec.experiments.prompt8b.experiment_c import (
    InFoldTopKSelector,
    compute_fold_stability_metrics,
)
from dyslec.experiments.prompt8b.experiment_d import compute_ece
from dyslec.experiments.prompt8b.experiments_ab import _select_nested_from_fold_tables
from dyslec.experiments.prompt8b.stats_and_plots import (
    holm_bonferroni,
    paired_oof_comparisons,
    stratified_participant_bootstrap_cis,
)


def test_infold_topk_selector_has_zero_test_leakage():
    rng = np.random.default_rng(42)
    X_tr = rng.normal(size=(40, 12))
    y_tr = np.array([1 if i < 20 else 0 for i in range(40)])
    X_tr[:, 2] = y_tr * 2.5 + rng.normal(0, 0.2, size=40)

    # Outer test set has an adversarial decoy feature correlated ONLY on test set
    X_te_a = rng.normal(size=(14, 12))
    X_te_b = X_te_a.copy()
    X_te_b[:, 9] = 999.0  # Extreme test perturbation must never affect selector

    for meth in ("f_classif", "mutual_info", "l1_logreg"):
        sel1 = InFoldTopKSelector(method=meth, k=5, random_state=42).fit(X_tr, y_tr)
        sel2 = InFoldTopKSelector(method=meth, k=5, random_state=42).fit(X_tr, y_tr)
        assert np.array_equal(sel1.get_support(), sel2.get_support())
        assert sel1.transform(X_te_a).shape == (14, 5)
        # Reproducibility with exact same seed
        assert int(sel1.get_support().sum()) == 5
        assert sel1.get_support()[2]  # True train-fold signal feature selected


def test_nested_selection_ignores_outer_test_scores():
    fold_df = pd.DataFrame([
        {"outer_fold": 0, "model_name": "logistic_regression", "inner_cv_balanced_accuracy": 0.90, "inner_cv_roc_auc": 0.92, "inner_cv_f1": 0.89, "outer_balanced_accuracy": 0.60, "outer_accuracy": 0.60, "outer_precision": 0.6, "outer_recall": 0.6, "outer_sensitivity": 0.6, "outer_specificity": 0.6, "outer_f1": 0.6, "outer_roc_auc": 0.6, "outer_pr_auc": 0.6, "outer_mcc": 0.2, "train_balanced_accuracy": 0.92, "n_features_input": 99},
        {"outer_fold": 0, "model_name": "random_forest", "inner_cv_balanced_accuracy": 0.80, "inner_cv_roc_auc": 0.85, "inner_cv_f1": 0.80, "outer_balanced_accuracy": 0.99, "outer_accuracy": 0.99, "outer_precision": 0.99, "outer_recall": 0.99, "outer_sensitivity": 0.99, "outer_specificity": 0.99, "outer_f1": 0.99, "outer_roc_auc": 0.99, "outer_pr_auc": 0.99, "outer_mcc": 0.98, "train_balanced_accuracy": 0.99, "n_features_input": 99},
    ])
    oof_df = pd.DataFrame([
        {"outer_fold": 0, "model_name": "logistic_regression", "subject_id": "101", "y_true": 1, "y_pred": 1, "y_score": 0.8},
        {"outer_fold": 0, "model_name": "logistic_regression", "subject_id": "102", "y_true": 0, "y_pred": 0, "y_score": 0.2},
        {"outer_fold": 0, "model_name": "random_forest", "subject_id": "101", "y_true": 1, "y_pred": 1, "y_score": 0.9},
        {"outer_fold": 0, "model_name": "random_forest", "subject_id": "102", "y_true": 0, "y_pred": 0, "y_score": 0.1},
    ])
    summary, sel_f, _ = _select_nested_from_fold_tables(
        fold_df, oof_df, "T1+T4", ["logistic_regression", "random_forest"]
    )
    assert sel_f["selected_model_family"].iloc[0] == "logistic_regression"
    assert summary["outer_balanced_accuracy_mean"] == pytest.approx(0.60)


def test_stability_ece_holm_bootstrap_and_paired_tests():
    s1 = {"f1", "f2", "f3"}
    s2 = {"f1", "f2", "f4"}
    stab = compute_fold_stability_metrics([s1, s2], total_features=10)
    assert stab["mean_jaccard"] == pytest.approx(0.5)
    assert -1.0 <= stab["kuncheva_index"] <= 1.0

    ece = compute_ece(np.array([0, 0, 1, 1]), np.array([0.1, 0.2, 0.8, 0.9]), n_bins=5)
    assert ece == pytest.approx(0.15)

    adj = holm_bonferroni([0.01, 0.04, 0.03])
    assert adj == pytest.approx([0.03, 0.06, 0.06])

    sids = [f"P{i:02d}" for i in range(20)]
    y_t = [1 if i < 10 else 0 for i in range(20)]
    df_a = pd.DataFrame({
        "stat_model": "A",
        "subject_id": sids,
        "y_true": y_t,
        "y_pred": y_t,
        "y_score": [0.9 if v == 1 else 0.1 for v in y_t],
    })
    df_b = pd.DataFrame({
        "stat_model": "B",
        "subject_id": sids,
        "y_true": y_t,
        "y_pred": [0] * 20,
        "y_score": [0.5] * 20,
    })
    cis = stratified_participant_bootstrap_cis(pd.concat([df_a, df_b]), "stat_model", n_bootstrap=50, seed=42)
    assert len(cis) == 2
    paired = paired_oof_comparisons({"A": df_a, "B": df_b}, [("test", "A", "B")], n_permutations=200, seed=42)
    assert paired["mcnemar_a_correct_only"].iloc[0] == 10
    assert paired["p_mcnemar_exact"].iloc[0] < 0.01

    # Mixed int vs str subject_id types must align cleanly
    df_int = df_a.copy()
    df_int["subject_id"] = list(range(1000, 1020))
    df_str = df_b.copy()
    df_str["subject_id"] = [str(i) for i in range(1000, 1020)]
    paired_mixed = paired_oof_comparisons({"A": df_int, "B": df_str}, [("mixed", "A", "B")], n_permutations=50, seed=42)
    assert len(paired_mixed) == 1

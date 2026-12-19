"""Unit and leakage-prevention tests for Prompt 8A SHAP, stability & label permutation."""

from __future__ import annotations

from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import pytest
from sklearn.feature_selection import VarianceThreshold
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from dyslec.experiments.models import CorrelationThresholdFilter
from dyslec.experiments.prompt8a.permutation_test import (
    compute_empirical_p_value,
    permute_participant_labels,
    validate_permuted_splits,
)
from dyslec.experiments.prompt8a.shap_eval import compute_fold_shap_for_track
from dyslec.experiments.prompt8a.stability import (
    compute_cross_fold_stability_summary,
    compute_heldout_permutation_importance,
)
from dyslec.experiments.prompt8b.core import Prompt8BContext
from dyslec.experiments.splits import ParticipantSplitManager


def test_participant_label_permutation_deterministic_and_balanced():
    y = np.array([1] * 35 + [0] * 35)
    p1 = permute_participant_labels(y, seed=42)
    p2 = permute_participant_labels(y, seed=42)
    p3 = permute_participant_labels(y, seed=99)

    assert np.array_equal(p1, p2)
    assert not np.array_equal(p1, p3)
    assert int(np.sum(p1 == 1)) == 35
    assert int(np.sum(p1 == 0)) == 35
    assert not np.array_equal(p1, y)


def test_empirical_p_value_exact_formula():
    nulls = [0.40, 0.50, 0.60, 0.85, 0.90]
    # 2 null scores >= 0.85 -> (1 + 2) / (1 + 5) = 0.5
    assert compute_empirical_p_value(0.85, nulls) == pytest.approx(0.5)
    # 0 null scores >= 0.95 -> (1 + 0) / (1 + 5) = 1/6
    assert compute_empirical_p_value(0.95, nulls) == pytest.approx(1.0 / 6.0)
    with pytest.raises(ValueError, match="zero valid permutations"):
        compute_empirical_p_value(0.8, [])


def test_validate_permuted_splits_rejects_degenerate_folds():
    sids = np.array([f"S{i:02d}" for i in range(70)])
    y_orig = np.array([1] * 35 + [0] * 35)
    X_dummy = np.zeros((70, 3))
    mgr = ParticipantSplitManager(outer_folds=5, inner_folds=3, random_seed=42)
    folds = mgr.create_outer_splits(X_dummy, y_orig, sids)
    ctx = Prompt8BContext(
        subject_ids=sids,
        y=y_orig,
        e4_df=pd.DataFrame({"subject_id": sids}),
        e4_feature_cols=[],
        outer_folds=folds,
        split_mgr=mgr,
        prompt7a_run_dir=Path("."),
        outputs_dir=Path("."),
        random_seed=42,
    )

    ok, reason = validate_permuted_splits(ctx, y_orig, min_train_class=3, min_test_class=1)
    assert ok and reason is None

    # Construct an invalid 35/35 assignment where fold 0 test gets all 14 positives
    y_bad = np.zeros(70, dtype=int)
    y_bad[folds[0].test_indices] = 1
    rem = [i for i in range(70) if i not in set(folds[0].test_indices)]
    y_bad[rem[:21]] = 1
    ok_bad, reason_bad = validate_permuted_splits(ctx, y_bad, min_train_class=3, min_test_class=1)
    assert not ok_bad
    assert "missing_test_class" in str(reason_bad)


def test_shap_feature_mapping_and_heldout_perm_importance(tmp_path):
    rng = np.random.default_rng(42)
    n = 30
    sids = np.array([f"P{i:02d}" for i in range(n)])
    y = np.array([1 if i % 2 == 0 else 0 for i in range(n)])

    # f0=constant (dropped by VarianceThreshold), f1=signal, f2=collinear duplicate of f1 (dropped by corr), f3..f5=noise
    f1 = y * 3.0 + rng.normal(0, 0.3, size=n)
    df = pd.DataFrame({
        "subject_id": sids,
        "T1_const": np.zeros(n),
        "T4_signal": f1,
        "T5_dup": f1 * 2.0 + 1.0,
        "T1_noiseA": rng.normal(size=n),
        "T4_noiseB": rng.normal(size=n),
        "T5_noiseC": rng.normal(size=n),
    })
    feat_cols = [c for c in df.columns if c != "subject_id"]

    mgr = ParticipantSplitManager(outer_folds=5, inner_folds=3, random_seed=42)
    folds = mgr.create_outer_splits(df[feat_cols].to_numpy(), y, sids)
    ctx = Prompt8BContext(
        subject_ids=sids,
        y=y,
        e4_df=df,
        e4_feature_cols=feat_cols,
        outer_folds=folds,
        split_mgr=mgr,
        prompt7a_run_dir=tmp_path,
        outputs_dir=tmp_path,
        random_seed=42,
    )

    pipe_map: dict[int, Path] = {}
    for fold in folds:
        ParticipantSplitManager.verify_no_participant_overlap(fold.train_participants, fold.test_participants)
        pipe = Pipeline([
            ("imputer", SimpleImputer(strategy="median")),
            ("var", VarianceThreshold(threshold=0.0)),
            ("corr", CorrelationThresholdFilter(threshold=0.98)),
            ("scaler", StandardScaler()),
            ("clf", LogisticRegression(C=1.0, random_state=42)),
        ])
        pipe.fit(df[feat_cols].to_numpy()[fold.train_indices], y[fold.train_indices])
        pp = tmp_path / f"fold_{fold.fold_index}.joblib"
        joblib.dump(pipe, pp)
        pipe_map[fold.fold_index] = pp

    shap_fold, part_df, task_df, oof_df = compute_fold_shap_for_track(ctx, pipe_map, "synth_lr")
    assert len(part_df) == n
    assert len(oof_df) == n
    # Dropped constant & duplicate features must have 0.0 SHAP attribution while T4_signal dominates
    mean_imp = shap_fold.groupby("feature_name")["mean_abs_shap"].mean()
    assert mean_imp["T1_const"] == pytest.approx(0.0)
    assert mean_imp["T5_dup"] == pytest.approx(0.0)
    assert mean_imp.idxmax() == "T4_signal"
    assert task_df["task_shap_share"].sum() == pytest.approx(5.0)  # sums to 1.0 per fold * 5 folds

    perm_fold = compute_heldout_permutation_importance(ctx, pipe_map, "synth_lr", n_repeats=5)
    stab_sum, feat_sum = compute_cross_fold_stability_summary(shap_fold, perm_fold, top_k_values=[2, 3])
    assert len(stab_sum) == 1
    assert feat_sum.sort_values("perm_bal_drop_mean", ascending=False).iloc[0]["feature_name"] == "T4_signal"

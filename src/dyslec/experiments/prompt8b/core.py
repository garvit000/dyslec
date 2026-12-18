"""Shared split-loading, fold-evaluation, and summary utilities for Prompt 8B."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable

import numpy as np
import pandas as pd

from dyslec.experiments.etdd70_runner import verify_outer_splits_integrity
from dyslec.experiments.metrics import compute_binary_classification_metrics, get_inner_scoring_dict
from dyslec.experiments.models import create_inner_search
from dyslec.experiments.splits import ParticipantSplitManager, SplitFold


@dataclass
class Prompt8BContext:
    """Immutable verified cohort, labels, feature table, and Prompt 7A outer folds."""

    subject_ids: np.ndarray
    y: np.ndarray
    e4_df: pd.DataFrame
    e4_feature_cols: list[str]
    outer_folds: list[SplitFold]
    split_mgr: ParticipantSplitManager
    prompt7a_run_dir: Path
    outputs_dir: Path
    random_seed: int = 42


def load_prompt8b_context(config: dict[str, Any]) -> Prompt8BContext:
    """Load verified ETDD70 cohort and exact Prompt 7A outer-fold participant splits."""
    paths = config["paths"]
    labels_df = pd.read_parquet(paths["labels_file"]).sort_values("subject_id").reset_index(drop=True)
    labels_df["subject_id"] = labels_df["subject_id"].astype(str)
    if len(labels_df) != 70 or labels_df["subject_id"].nunique() != 70:
        raise ValueError(f"Expected 70 unique participants, got {len(labels_df)}.")

    e4_path = Path(paths["features_dir"]) / "etdd70_features_combined_3task.parquet"
    e4_df = pd.read_parquet(e4_path).sort_values("subject_id").reset_index(drop=True)
    e4_df["subject_id"] = e4_df["subject_id"].astype(str)
    if not np.array_equal(e4_df["subject_id"].to_numpy(), labels_df["subject_id"].to_numpy()):
        raise ValueError("Subject ID alignment mismatch between labels and E4 feature table.")

    e4_cols = [c for c in e4_df.columns if c != "subject_id"]
    if len(e4_cols) != 99:
        raise ValueError(f"Expected 99 features in E4, got {len(e4_cols)}.")

    p7a_dir = Path(paths["prompt7a_run_dir"])
    manifest = ParticipantSplitManager.load_split_manifest(p7a_dir / "split_manifest.json")
    sid_to_idx = {sid: i for i, sid in enumerate(labels_df["subject_id"].tolist())}

    outer_folds: list[SplitFold] = []
    for f in manifest["folds"]:
        tr_idx = np.array([sid_to_idx[s] for s in f["train_participants"]], dtype=int)
        te_idx = np.array([sid_to_idx[s] for s in f["test_participants"]], dtype=int)
        ParticipantSplitManager.verify_no_participant_overlap(
            f["train_participants"], f["test_participants"]
        )
        outer_folds.append(
            SplitFold(
                fold_index=int(f["fold_index"]),
                train_indices=tr_idx,
                test_indices=te_idx,
                train_participants=list(f["train_participants"]),
                test_participants=list(f["test_participants"]),
            )
        )

    subject_ids = labels_df["subject_id"].to_numpy()
    verify_outer_splits_integrity(outer_folds, subject_ids)

    seed = int(config.get("random_seed", 42))
    split_mgr = ParticipantSplitManager(
        outer_folds=int(manifest["outer_folds"]),
        inner_folds=int(manifest["inner_folds"]),
        random_seed=int(manifest["random_seed"]),
    )
    out_dir = Path(paths["outputs_dir"])
    out_dir.mkdir(parents=True, exist_ok=True)
    return Prompt8BContext(
        subject_ids=subject_ids,
        y=labels_df["mapped_label"].to_numpy(dtype=int),
        e4_df=e4_df,
        e4_feature_cols=e4_cols,
        outer_folds=outer_folds,
        split_mgr=split_mgr,
        prompt7a_run_dir=p7a_dir,
        outputs_dir=out_dir,
        random_seed=seed,
    )


def extract_scores(estimator: Any, X: np.ndarray) -> np.ndarray:
    if hasattr(estimator, "predict_proba"):
        return np.asarray(estimator.predict_proba(X)[:, 1], dtype=float)
    if hasattr(estimator, "decision_function"):
        return np.asarray(estimator.decision_function(X), dtype=float)
    return np.asarray(estimator.predict(X), dtype=float)


def build_inner_cv_indices(
    ctx: Prompt8BContext,
    X_tr: np.ndarray,
    y_tr: np.ndarray,
    g_tr: np.ndarray,
    outer_test_participants: list[str],
) -> list[tuple[np.ndarray, np.ndarray]]:
    """Create participant-grouped inner splits and assert zero leakage against outer test."""
    inner_folds = ctx.split_mgr.create_inner_splits(X_tr, y_tr, g_tr)
    pairs: list[tuple[np.ndarray, np.ndarray]] = []
    for inf in inner_folds:
        ParticipantSplitManager.verify_no_participant_overlap(
            inf.train_participants, inf.test_participants
        )
        ParticipantSplitManager.verify_no_participant_overlap(
            inf.train_participants, outer_test_participants
        )
        ParticipantSplitManager.verify_no_participant_overlap(
            inf.test_participants, outer_test_participants
        )
        pairs.append((inf.train_indices, inf.test_indices))
    return pairs


def evaluate_outer_cv_estimator(
    ctx: Prompt8BContext,
    X_all: np.ndarray,
    experiment_label: str,
    fit_fn: Callable[[np.ndarray, np.ndarray, np.ndarray, list[str], int], tuple[Any, dict[str, Any]]],
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], dict[str, Any]]:
    """Evaluate any fold-local estimator builder across the exact Prompt 7A outer folds."""
    fold_rows: list[dict[str, Any]] = []
    oof_rows: list[dict[str, Any]] = []

    for fold in ctx.outer_folds:
        tr_idx, te_idx = fold.train_indices, fold.test_indices
        X_tr, y_tr, g_tr = X_all[tr_idx], ctx.y[tr_idx], ctx.subject_ids[tr_idx]
        X_te, y_te, g_te = X_all[te_idx], ctx.y[te_idx], ctx.subject_ids[te_idx]
        ParticipantSplitManager.verify_no_participant_overlap(g_tr, g_te)

        fitted_est, extra_meta = fit_fn(X_tr, y_tr, g_tr, fold.test_participants, fold.fold_index)
        y_tr_pred = fitted_est.predict(X_tr)
        y_tr_score = extract_scores(fitted_est, X_tr)
        tr_m = compute_binary_classification_metrics(y_tr, y_tr_pred, y_tr_score)

        y_te_pred = fitted_est.predict(X_te)
        y_te_score = extract_scores(fitted_est, X_te)
        te_m = compute_binary_classification_metrics(y_te, y_te_pred, y_te_score)

        fold_rows.append(
            {
                "experiment_label": experiment_label,
                "outer_fold": fold.fold_index,
                "train_balanced_accuracy": tr_m["balanced_accuracy"],
                "train_roc_auc": tr_m["roc_auc"],
                **extra_meta,
                **{f"outer_{k}": v for k, v in te_m.items()},
            }
        )
        for i in range(len(te_idx)):
            oof_rows.append(
                {
                    "experiment_label": experiment_label,
                    "outer_fold": fold.fold_index,
                    "subject_id": str(g_te[i]),
                    "y_true": int(y_te[i]),
                    "y_pred": int(y_te_pred[i]),
                    "y_score": float(y_te_score[i]),
                }
            )

    summary = summarize_oof_and_folds(experiment_label, pd.DataFrame(fold_rows), pd.DataFrame(oof_rows))
    return fold_rows, oof_rows, summary


def summarize_oof_and_folds(
    experiment_label: str,
    fold_df: pd.DataFrame,
    oof_df: pd.DataFrame,
) -> dict[str, Any]:
    """Compute fold means/SDs and pooled OOF metrics for one Prompt 8B configuration."""
    pooled = compute_binary_classification_metrics(
        oof_df["y_true"].to_numpy(),
        oof_df["y_pred"].to_numpy(),
        oof_df["y_score"].to_numpy(),
    )
    summary: dict[str, Any] = {
        "experiment_label": experiment_label,
        "n_outer_folds": int(len(fold_df)),
        "n_oof_participants": int(len(oof_df)),
        "train_balanced_accuracy_mean": float(fold_df["train_balanced_accuracy"].mean()),
    }
    if "inner_cv_balanced_accuracy" in fold_df.columns:
        summary["inner_cv_balanced_accuracy_mean"] = float(fold_df["inner_cv_balanced_accuracy"].mean())
    for metric in (
        "balanced_accuracy",
        "accuracy",
        "precision",
        "recall",
        "sensitivity",
        "specificity",
        "f1",
        "roc_auc",
        "pr_auc",
        "mcc",
    ):
        col = f"outer_{metric}"
        summary[f"{col}_mean"] = float(fold_df[col].mean())
        summary[f"{col}_std"] = float(fold_df[col].std(ddof=1))
    summary["train_minus_outer_bal_acc_gap"] = (
        summary["train_balanced_accuracy_mean"] - summary["outer_balanced_accuracy_mean"]
    )
    for k, v in pooled.items():
        summary[f"pooled_oof_{k}"] = v
    return summary


def run_serial_nested_search_fold(
    ctx: Prompt8BContext,
    model_name: str,
    X_tr: np.ndarray,
    y_tr: np.ndarray,
    g_tr: np.ndarray,
    outer_test_participants: list[str],
    randomized_n_iter: int = 24,
) -> tuple[Any, dict[str, Any]]:
    """Run serial (n_jobs=1) inner-CV search using Prompt 7A's exact model specs."""
    inner_cv = build_inner_cv_indices(ctx, X_tr, y_tr, g_tr, outer_test_participants)
    search = create_inner_search(
        model_name=model_name,
        inner_cv_splits=inner_cv,
        scoring=get_inner_scoring_dict(),
        refit_metric="balanced_accuracy",
        random_seed=ctx.random_seed,
        randomized_n_iter=randomized_n_iter,
        n_jobs=1,
    )
    search.fit(X_tr, y_tr)
    best_idx = int(search.best_index_)
    cv_res = search.cv_results_
    return search.best_estimator_, {
        "model_name": model_name,
        "inner_cv_balanced_accuracy": float(cv_res["mean_test_balanced_accuracy"][best_idx]),
        "inner_cv_roc_auc": float(cv_res["mean_test_roc_auc"][best_idx]),
        "inner_cv_f1": float(cv_res["mean_test_f1"][best_idx]),
        "best_params_json": json.dumps(search.best_params_, sort_keys=True, default=str),
    }

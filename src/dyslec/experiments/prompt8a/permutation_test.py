"""Experiment C: Participant-level label permutation test for full nested model selection."""

from __future__ import annotations

import time
from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from dyslec.experiments.metrics import compute_binary_classification_metrics
from dyslec.experiments.prompt8b.core import (
    Prompt8BContext,
    extract_scores,
    run_serial_nested_search_fold,
)


def permute_participant_labels(
    y: np.ndarray,
    seed: int,
) -> np.ndarray:
    """Deterministically permute binary labels across participants preserving class counts."""
    y_arr = np.asarray(y, dtype=int)
    rng = np.random.default_rng(seed)
    y_perm = rng.permutation(y_arr)
    if int(np.sum(y_perm == 1)) != int(np.sum(y_arr == 1)) or int(np.sum(y_perm == 0)) != int(np.sum(y_arr == 0)):
        raise ValueError("Class balance was not preserved by permutation.")
    return y_perm


def validate_permuted_splits(
    ctx: Prompt8BContext,
    y_perm: np.ndarray,
    min_train_class: int = 3,
    min_test_class: int = 1,
) -> tuple[bool, str | None]:
    """Ensure every outer train/test fold retains enough samples of each class for 3-fold inner CV."""
    if len(y_perm) != len(ctx.y):
        return False, "label_length_mismatch"
    if int(np.sum(y_perm == 1)) != 35 or int(np.sum(y_perm == 0)) != 35:
        return False, "class_balance_not_35_35"

    for fold in ctx.outer_folds:
        y_tr = y_perm[fold.train_indices]
        y_te = y_perm[fold.test_indices]
        if min(int(np.sum(y_tr == 0)), int(np.sum(y_tr == 1))) < min_train_class:
            return False, f"fold_{fold.fold_index}_insufficient_train_class_count"
        if min(int(np.sum(y_te == 0)), int(np.sum(y_te == 1))) < min_test_class:
            return False, f"fold_{fold.fold_index}_missing_test_class"
    return True, None


def compute_empirical_p_value(
    observed_score: float,
    null_scores: np.ndarray | list[float],
) -> float:
    """Compute exact permutation p = (1 + #{null >= observed}) / (1 + N_valid)."""
    arr = np.asarray(null_scores, dtype=float)
    if len(arr) == 0:
        raise ValueError("Cannot compute empirical p-value with zero valid permutations.")
    n_ge = int(np.sum(arr >= observed_score))
    return float((1 + n_ge) / (1 + len(arr)))


def run_single_nested_permutation(
    ctx: Prompt8BContext,
    y_perm: np.ndarray,
    candidate_models: list[str],
    randomized_n_iter: int = 24,
) -> dict[str, Any]:
    """Re-run full 5x3 nested model selection from scratch on permuted participant labels."""
    X_all = ctx.e4_df[ctx.e4_feature_cols].to_numpy(dtype=float)
    fold_bal_accs: list[float] = []
    fold_aucs: list[float] = []
    selected_families: list[str] = []
    oof_y_t: list[int] = []
    oof_y_p: list[int] = []
    oof_y_s: list[float] = []

    for fold in ctx.outer_folds:
        X_tr, y_tr = X_all[fold.train_indices], y_perm[fold.train_indices]
        X_te, y_te = X_all[fold.test_indices], y_perm[fold.test_indices]
        g_tr = ctx.subject_ids[fold.train_indices]

        candidates: list[tuple[tuple[float, float, float, str], str, Any]] = []
        for model_name in candidate_models:
            est, meta = run_serial_nested_search_fold(
                ctx=ctx,
                model_name=model_name,
                X_tr=X_tr,
                y_tr=y_tr,
                g_tr=g_tr,
                outer_test_participants=fold.test_participants,
                randomized_n_iter=randomized_n_iter,
            )
            sort_key = (
                float(meta["inner_cv_balanced_accuracy"]),
                float(meta["inner_cv_roc_auc"]),
                float(meta["inner_cv_f1"]),
                # Negative rank fallback via inverted ASCII isn't needed; sort ascending for name tie-break
                model_name,
            )
            candidates.append((sort_key, model_name, est))

        # Sort by descending inner scores, ascending model_name on exact ties
        candidates.sort(key=lambda item: (-item[0][0], -item[0][1], -item[0][2], item[0][3]))
        _, win_model, win_est = candidates[0]
        selected_families.append(f"F{fold.fold_index}:{win_model}")

        y_pred = win_est.predict(X_te)
        y_score = extract_scores(win_est, X_te)
        m = compute_binary_classification_metrics(y_te, y_pred, y_score)
        fold_bal_accs.append(float(m["balanced_accuracy"]))
        fold_aucs.append(float(m["roc_auc"]))
        oof_y_t.extend(y_te.tolist())
        oof_y_p.extend(np.asarray(y_pred, dtype=int).tolist())
        oof_y_s.extend(np.asarray(y_score, dtype=float).tolist())

    pooled = compute_binary_classification_metrics(
        np.asarray(oof_y_t), np.asarray(oof_y_p), np.asarray(oof_y_s)
    )
    return {
        "outer_balanced_accuracy_mean": float(np.mean(fold_bal_accs)),
        "outer_balanced_accuracy_std": float(np.std(fold_bal_accs, ddof=1)),
        "outer_roc_auc_mean": float(np.mean(fold_aucs)),
        "pooled_oof_balanced_accuracy": float(pooled["balanced_accuracy"]),
        "pooled_oof_roc_auc": float(pooled["roc_auc"]),
        "selected_families": "; ".join(selected_families),
    }


def run_label_permutation_experiment(
    ctx: Prompt8BContext,
    config: dict[str, Any],
    target_valid: int,
    observed_outer_bal_acc: float,
    observed_pooled_bal_acc: float,
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Run resumable participant-level label permutations up to target_valid permutations."""
    lp_cfg = config["label_permutation"]
    candidates = list(lp_cfg["candidate_models"])
    n_iter = int(lp_cfg["randomized_n_iter"])
    min_tr = int(lp_cfg.get("min_train_class_count", 3))
    min_te = int(lp_cfg.get("min_test_class_count", 1))

    out_csv = ctx.outputs_dir / "label_permutation_results.csv"
    rows: list[dict[str, Any]] = []
    if out_csv.exists():
        existing_df = pd.read_csv(out_csv)
        rows = existing_df.to_dict(orient="records")

    valid_count = sum(1 for r in rows if r.get("status") == "valid")
    attempt_idx = len(rows)

    while valid_count < target_valid:
        perm_seed = ctx.random_seed + 10_000 + attempt_idx
        t0 = time.perf_counter()
        try:
            y_perm = permute_participant_labels(ctx.y, seed=perm_seed)
            is_valid, reason = validate_permuted_splits(ctx, y_perm, min_tr, min_te)
            if not is_valid:
                rows.append(
                    {
                        "attempt_index": attempt_idx,
                        "valid_index": None,
                        "permutation_seed": perm_seed,
                        "status": "failed",
                        "failure_reason": reason,
                        "outer_balanced_accuracy_mean": np.nan,
                        "outer_balanced_accuracy_std": np.nan,
                        "outer_roc_auc_mean": np.nan,
                        "pooled_oof_balanced_accuracy": np.nan,
                        "pooled_oof_roc_auc": np.nan,
                        "selected_families": "",
                        "runtime_sec": round(time.perf_counter() - t0, 3),
                    }
                )
            else:
                res = run_single_nested_permutation(ctx, y_perm, candidates, randomized_n_iter=n_iter)
                valid_count += 1
                rows.append(
                    {
                        "attempt_index": attempt_idx,
                        "valid_index": valid_count,
                        "permutation_seed": perm_seed,
                        "status": "valid",
                        "failure_reason": "",
                        **res,
                        "runtime_sec": round(time.perf_counter() - t0, 3),
                    }
                )
        except Exception as exc:
            rows.append(
                {
                    "attempt_index": attempt_idx,
                    "valid_index": None,
                    "permutation_seed": perm_seed,
                    "status": "failed",
                    "failure_reason": str(exc),
                    "outer_balanced_accuracy_mean": np.nan,
                    "outer_balanced_accuracy_std": np.nan,
                    "outer_roc_auc_mean": np.nan,
                    "pooled_oof_balanced_accuracy": np.nan,
                    "pooled_oof_roc_auc": np.nan,
                    "selected_families": "",
                    "runtime_sec": round(time.perf_counter() - t0, 3),
                }
            )
        attempt_idx += 1
        pd.DataFrame(rows).to_csv(out_csv, index=False)

    df = pd.DataFrame(rows)
    valid_df = df[df["status"] == "valid"].copy()
    failed_df = df[df["status"] == "failed"].copy()

    null_outer = valid_df["outer_balanced_accuracy_mean"].to_numpy(dtype=float)
    null_pooled = valid_df["pooled_oof_balanced_accuracy"].to_numpy(dtype=float)

    summary = {
        "n_valid_permutations": int(len(valid_df)),
        "n_failed_permutations": int(len(failed_df)),
        "observed_outer_bal_acc": float(observed_outer_bal_acc),
        "observed_pooled_bal_acc": float(observed_pooled_bal_acc),
        "empirical_p_outer_bal_acc": compute_empirical_p_value(observed_outer_bal_acc, null_outer),
        "empirical_p_pooled_bal_acc": compute_empirical_p_value(observed_pooled_bal_acc, null_pooled),
        "null_outer_mean": float(np.mean(null_outer)),
        "null_outer_std": float(np.std(null_outer, ddof=1)) if len(null_outer) > 1 else 0.0,
        "null_outer_min": float(np.min(null_outer)),
        "null_outer_max": float(np.max(null_outer)),
        "null_outer_q95": float(np.percentile(null_outer, 95)),
        "n_null_ge_observed_outer": int(np.sum(null_outer >= observed_outer_bal_acc)),
        "mean_runtime_per_perm_sec": round(float(valid_df["runtime_sec"].mean()), 3),
        "total_runtime_sec": round(float(df["runtime_sec"].sum()), 3),
    }
    return df, summary


def plot_permutation_null_distribution(
    perm_df: pd.DataFrame,
    observed_outer_bal_acc: float,
    empirical_p: float,
    output_path: Path,
    fixed_logreg_bal_acc: float | None = None,
) -> Path:
    """Plot empirical null distribution of nested model-selection balanced accuracy."""
    valid_df = perm_df[perm_df["status"] == "valid"]
    vals = valid_df["outer_balanced_accuracy_mean"].to_numpy(dtype=float)

    fig, ax = plt.subplots(figsize=(8.5, 5.2))
    bins = min(20, max(8, len(vals) // 2))
    ax.hist(vals, bins=bins, color="#7f8c8d", edgecolor="white", alpha=0.85, label=f"Null Distribution (N={len(vals)} valid perms)")
    ax.axvline(float(np.mean(vals)), color="#2c3e50", linestyle=":", linewidth=1.8, label=f"Null Mean ({np.mean(vals):.3f})")
    ax.axvline(observed_outer_bal_acc, color="#e74c3c", linestyle="-", linewidth=2.4, label=f"Observed Nested Sel. ({observed_outer_bal_acc:.4f}, p={empirical_p:.4f})")
    if fixed_logreg_bal_acc is not None:
        ax.axvline(fixed_logreg_bal_acc, color="#2980b9", linestyle="--", linewidth=1.8, label=f"Observed Fixed LogReg Ref. ({fixed_logreg_bal_acc:.4f})")
    ax.set_xlabel("Mean Outer-Fold Balanced Accuracy (Full 5x3 Nested Model Selection)")
    ax.set_ylabel("Permutation Count")
    ax.set_title("ETDD70 Primary E4 — Participant-Level Label Permutation Null Distribution")
    ax.legend(loc="upper left", fontsize=8.5)
    ax.grid(axis="y", alpha=0.3)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_path, dpi=200, bbox_inches="tight")
    plt.close(fig)
    return output_path

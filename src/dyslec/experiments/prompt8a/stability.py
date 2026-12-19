"""Experiment B: Cross-fold feature stability, held-out permutation importance & collinearity."""

from __future__ import annotations

from itertools import combinations
from pathlib import Path
from typing import Any

import joblib
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.inspection import permutation_importance
from sklearn.metrics import make_scorer, roc_auc_score

from dyslec.experiments.prompt8b.core import Prompt8BContext


def compute_heldout_permutation_importance(
    ctx: Prompt8BContext,
    pipeline_paths_by_fold: dict[int, Path],
    track_label: str,
    n_repeats: int = 30,
) -> pd.DataFrame:
    """Measure balanced-accuracy & ROC-AUC drops on untouched outer test folds."""
    X_all = ctx.e4_df[ctx.e4_feature_cols].to_numpy(dtype=float)
    scoring = {
        "balanced_accuracy": "balanced_accuracy",
        "roc_auc": make_scorer(roc_auc_score, response_method="predict_proba"),
    }
    rows: list[dict[str, Any]] = []

    for fold in ctx.outer_folds:
        fidx = fold.fold_index
        pipe = joblib.load(pipeline_paths_by_fold[fidx])
        X_te = X_all[fold.test_indices]
        y_te = ctx.y[fold.test_indices]

        res = permutation_importance(
            pipe,
            X_te,
            y_te,
            scoring=scoring,
            n_repeats=n_repeats,
            random_state=ctx.random_seed + fidx,
            n_jobs=1,
        )
        bal_mean = res["balanced_accuracy"].importances_mean
        bal_std = res["balanced_accuracy"].importances_std
        auc_mean = res["roc_auc"].importances_mean
        auc_std = res["roc_auc"].importances_std

        order = np.argsort(-bal_mean, kind="mergesort")
        ranks = np.empty(len(ctx.e4_feature_cols), dtype=int)
        ranks[order] = np.arange(1, len(ctx.e4_feature_cols) + 1)

        for j, fname in enumerate(ctx.e4_feature_cols):
            rows.append(
                {
                    "track": track_label,
                    "outer_fold": fidx,
                    "feature_name": fname,
                    "task_prefix": fname.split("_")[0],
                    "perm_bal_acc_drop_mean": float(bal_mean[j]),
                    "perm_bal_acc_drop_std": float(bal_std[j]),
                    "perm_roc_auc_drop_mean": float(auc_mean[j]),
                    "perm_roc_auc_drop_std": float(auc_std[j]),
                    "perm_bal_acc_rank": int(ranks[j]),
                }
            )
    return pd.DataFrame(rows)


def compute_cross_fold_stability_summary(
    shap_fold_df: pd.DataFrame,
    perm_fold_df: pd.DataFrame,
    top_k_values: list[int],
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Compute cross-fold Spearman correlations, Top-K Jaccard, and SHAP-vs-perm agreement."""
    merged = pd.merge(
        shap_fold_df,
        perm_fold_df,
        on=["track", "outer_fold", "feature_name", "task_prefix"],
        how="inner",
    )

    stability_metrics: list[dict[str, Any]] = []
    feature_summary_rows: list[dict[str, Any]] = []

    for track, tdf in merged.groupby("track"):
        folds = sorted(tdf["outer_fold"].unique())
        shap_vecs = {
            f: tdf[tdf["outer_fold"] == f].sort_values("feature_name")["normalized_shap_share"].to_numpy()
            for f in folds
        }
        perm_vecs = {
            f: tdf[tdf["outer_fold"] == f].sort_values("feature_name")["perm_bal_acc_drop_mean"].to_numpy()
            for f in folds
        }
        shap_rhos = [float(spearmanr(shap_vecs[a], shap_vecs[b]).statistic) for a, b in combinations(folds, 2)]
        perm_rhos = [float(spearmanr(perm_vecs[a], perm_vecs[b]).statistic) for a, b in combinations(folds, 2)]

        # Aggregate feature-level mean/std & agreement
        fagg = (
            tdf.groupby(["feature_name", "task_prefix"], as_index=False)
            .agg(
                shap_share_mean=("normalized_shap_share", "mean"),
                shap_share_std=("normalized_shap_share", "std"),
                shap_rank_mean=("fold_rank", "mean"),
                top10_shap_freq=("fold_rank", lambda s: int((s <= 10).sum())),
                top15_shap_freq=("fold_rank", lambda s: int((s <= 15).sum())),
                perm_bal_drop_mean=("perm_bal_acc_drop_mean", "mean"),
                perm_bal_drop_std=("perm_bal_acc_drop_mean", "std"),
                perm_auc_drop_mean=("perm_roc_auc_drop_mean", "mean"),
                perm_auc_drop_std=("perm_roc_auc_drop_mean", "std"),
                top10_perm_freq=("perm_bal_acc_rank", lambda s: int((s <= 10).sum())),
                retained_folds=("retained_in_fold", "sum"),
            )
            .sort_values("shap_share_mean", ascending=False)
        )
        fagg.insert(0, "track", track)
        feature_summary_rows.append(fagg)

        agree_rho = float(spearmanr(fagg["shap_share_mean"], fagg["perm_bal_drop_mean"]).statistic)
        agree_auc_rho = float(spearmanr(fagg["shap_share_mean"], fagg["perm_auc_drop_mean"]).statistic)

        row: dict[str, Any] = {
            "track": track,
            "shap_pairwise_spearman_mean": float(np.mean(shap_rhos)),
            "shap_pairwise_spearman_std": float(np.std(shap_rhos, ddof=1)),
            "perm_pairwise_spearman_mean": float(np.mean(perm_rhos)),
            "perm_pairwise_spearman_std": float(np.std(perm_rhos, ddof=1)),
            "shap_vs_perm_bal_spearman": agree_rho,
            "shap_vs_perm_auc_spearman": agree_auc_rho,
        }
        for k in top_k_values:
            shap_sets = [
                set(tdf[(tdf["outer_fold"] == f) & (tdf["fold_rank"] <= k)]["feature_name"])
                for f in folds
            ]
            perm_sets = [
                set(tdf[(tdf["outer_fold"] == f) & (tdf["perm_bal_acc_rank"] <= k)]["feature_name"])
                for f in folds
            ]
            row[f"shap_top{k}_jaccard_mean"] = float(
                np.mean([len(a & b) / len(a | b) for a, b in combinations(shap_sets, 2)])
            )
            row[f"perm_top{k}_jaccard_mean"] = float(
                np.mean([len(a & b) / len(a | b) for a, b in combinations(perm_sets, 2)])
            )
        stability_metrics.append(row)

    return pd.DataFrame(stability_metrics), pd.concat(feature_summary_rows, ignore_index=True)


def identify_collinear_clusters(
    ctx: Prompt8BContext,
    threshold: float = 0.90,
) -> pd.DataFrame:
    """Identify training-fold-averaged collinear feature clusters (|r| >= threshold)."""
    X_df = ctx.e4_df[ctx.e4_feature_cols]
    # Average pairwise |r| across the 5 outer training folds (never touching test-only stats)
    corr_sum = np.zeros((len(ctx.e4_feature_cols), len(ctx.e4_feature_cols)), dtype=float)
    for fold in ctx.outer_folds:
        sub = X_df.iloc[fold.train_indices]
        c = sub.corr().abs().fillna(0.0).to_numpy()
        corr_sum += c
    mean_corr = corr_sum / len(ctx.outer_folds)

    n = len(ctx.e4_feature_cols)
    visited = [False] * n
    cluster_rows: list[dict[str, Any]] = []
    cid = 0
    for i in range(n):
        if visited[i]:
            continue
        stack = [i]
        comp: list[int] = []
        visited[i] = True
        while stack:
            u = stack.pop()
            comp.append(u)
            for v in range(n):
                if not visited[v] and mean_corr[u, v] >= threshold:
                    visited[v] = True
                    stack.append(v)
        if len(comp) > 1:
            cid += 1
            names = [ctx.e4_feature_cols[idx] for idx in sorted(comp)]
            cluster_rows.append(
                {
                    "cluster_id": cid,
                    "cluster_size": len(names),
                    "features": "; ".join(names),
                }
            )
    return pd.DataFrame(cluster_rows)


def generate_stability_and_permutation_plots(
    feature_summary_df: pd.DataFrame,
    plots_dir: Path,
    top_k: int = 15,
) -> dict[str, Path]:
    """Generate cross-fold feature stability and held-out permutation importance figures."""
    plots_dir.mkdir(parents=True, exist_ok=True)
    paths: dict[str, Path] = {}

    nms = feature_summary_df[feature_summary_df["track"] == "e4_nested_selection"].copy()

    # 1. Held-out permutation importance (Bal. Acc & ROC-AUC drops)
    top_perm = nms.sort_values("perm_bal_drop_mean", ascending=False).head(top_k).iloc[::-1]
    fig1, ax1 = plt.subplots(figsize=(9.5, 6.2))
    y_pos = np.arange(len(top_perm))
    ax1.barh(
        y_pos,
        top_perm["perm_bal_drop_mean"],
        xerr=top_perm["perm_bal_drop_std"],
        capsize=3,
        color="#16a085",
        alpha=0.88,
        label="Balanced Accuracy Drop",
    )
    ax1.axvline(0.0, color="k", linestyle="--", linewidth=1.0)
    ax1.set_yticks(y_pos)
    ax1.set_yticklabels(top_perm["feature_name"], fontsize=9)
    ax1.set_xlabel("Mean Held-Out Balanced Accuracy Drop (± Fold SD, 30 Repeats/Fold)")
    ax1.set_title(f"ETDD70 Primary E4 Nested Model Selection — Top {top_k} Held-Out Permutation Importance")
    ax1.grid(axis="x", alpha=0.3)
    p1 = plots_dir / "heldout_permutation_importance_e4.png"
    fig1.savefig(p1, dpi=200, bbox_inches="tight")
    plt.close(fig1)
    paths["heldout_perm"] = p1

    # 2. SHAP Stability across folds (Mean ± SD + Top-15 selection frequency)
    top_stab = nms.sort_values("shap_share_mean", ascending=False).head(top_k).iloc[::-1]
    fig2, ax2 = plt.subplots(figsize=(10.2, 6.4))
    y_pos2 = np.arange(len(top_stab))
    ax2.barh(
        y_pos2,
        top_stab["shap_share_mean"],
        xerr=top_stab["shap_share_std"],
        capsize=3,
        color="#8e44ad",
        alpha=0.85,
    )
    ax2.set_yticks(y_pos2)
    ax2.set_yticklabels(
        [f"{fn}  [{int(freq)}/5]" for fn, freq in zip(top_stab["feature_name"], top_stab["top15_shap_freq"])],
        fontsize=9,
    )
    ax2.set_xlabel("Mean Normalized |SHAP| Share ± Fold SD (Label Bracket = Top-15 Frequency / 5 Folds)")
    ax2.set_title(f"ETDD70 Primary E4 — Cross-Fold Feature Importance Stability (Top {top_k})")
    ax2.set_xlim(0.0, float((top_stab["shap_share_mean"] + top_stab["shap_share_std"]).max() + 0.015))
    ax2.grid(axis="x", alpha=0.3)
    p2 = plots_dir / "feature_importance_stability_e4.png"
    fig2.savefig(p2, dpi=200, bbox_inches="tight")
    plt.close(fig2)
    paths["stability"] = p2
    return paths

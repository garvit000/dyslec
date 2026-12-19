"""Experiment A: Fold-specific SHAP explainability with verified feature-name mapping."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import joblib
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import shap

from dyslec.experiments.models import get_retained_feature_names
from dyslec.experiments.prompt8b.core import Prompt8BContext


def _extract_positive_shap_matrix(explainer: Any, X_trans: np.ndarray, clf: Any) -> tuple[np.ndarray, float]:
    """Compute positive-class (dyslexic=1) SHAP values and base value for a fold classifier."""
    raw = explainer.shap_values(X_trans)
    if isinstance(raw, list):
        sv = np.asarray(raw[1], dtype=float)
    else:
        arr = np.asarray(raw, dtype=float)
        sv = arr[:, :, 1] if arr.ndim == 3 else arr

    ev = explainer.expected_value
    if isinstance(ev, (list, np.ndarray)):
        ev_arr = np.asarray(ev, dtype=float).ravel()
        base_val = float(ev_arr[1] if len(ev_arr) > 1 else ev_arr[0])
    else:
        base_val = float(ev)
    return sv, base_val


def compute_fold_shap_for_track(
    ctx: Prompt8BContext,
    pipeline_paths_by_fold: dict[int, Path],
    track_label: str,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Compute held-out SHAP values strictly from outer-train fitted pipelines and background."""
    X_all = ctx.e4_df[ctx.e4_feature_cols].to_numpy(dtype=float)
    feat_to_idx = {name: i for i, name in enumerate(ctx.e4_feature_cols)}

    n_subj = len(ctx.subject_ids)
    n_feat = len(ctx.e4_feature_cols)
    oof_shap_full = np.zeros((n_subj, n_feat), dtype=float)
    oof_X_raw = X_all.copy()

    fold_imp_rows: list[dict[str, Any]] = []
    participant_rows: list[dict[str, Any]] = []
    task_share_rows: list[dict[str, Any]] = []

    for fold in ctx.outer_folds:
        fidx = fold.fold_index
        pipe = joblib.load(pipeline_paths_by_fold[fidx])
        retained_names = get_retained_feature_names(pipe, ctx.e4_feature_cols)

        X_tr = X_all[fold.train_indices]
        X_te = X_all[fold.test_indices]
        y_te = ctx.y[fold.test_indices]
        g_te = ctx.subject_ids[fold.test_indices]

        # Transform strictly through outer-train-fitted preprocessing steps
        pre_pipe = pipe[:-1]
        X_tr_trans = np.asarray(pre_pipe.transform(X_tr), dtype=float)
        X_te_trans = np.asarray(pre_pipe.transform(X_te), dtype=float)
        if X_tr_trans.shape[1] != len(retained_names) or X_te_trans.shape[1] != len(retained_names):
            raise ValueError(
                f"Feature mapping mismatch in {track_label} fold {fidx}: "
                f"transformed={X_te_trans.shape[1]}, names={len(retained_names)}"
            )

        clf = pipe.named_steps["clf"]
        clf_name = type(clf).__name__
        if clf_name == "LogisticRegression":
            explainer = shap.LinearExplainer(clf, X_tr_trans)
            scale_desc = "log_odds"
        else:
            explainer = shap.TreeExplainer(clf)
            scale_desc = "probability_margin"

        sv_te, base_val = _extract_positive_shap_matrix(explainer, X_te_trans, clf)
        if sv_te.shape != (len(fold.test_indices), len(retained_names)):
            raise ValueError(f"Unexpected SHAP matrix shape {sv_te.shape} in {track_label} fold {fidx}.")

        # Map retained SHAP columns back to the exact 99 original E4 feature indices
        retained_global_idx = [feat_to_idx[name] for name in retained_names]
        full_fold_sv = np.zeros((len(fold.test_indices), n_feat), dtype=float)
        for local_j, global_j in enumerate(retained_global_idx):
            full_fold_sv[:, global_j] = sv_te[:, local_j]
        oof_shap_full[fold.test_indices, :] = full_fold_sv

        mean_abs = np.mean(np.abs(full_fold_sv), axis=0)
        mean_signed = np.mean(full_fold_sv, axis=0)
        total_imp = float(np.sum(mean_abs))
        norm_imp = mean_abs / total_imp if total_imp > 0 else np.zeros_like(mean_abs)

        # Rank retained/all features within this fold
        order = np.argsort(-mean_abs, kind="mergesort")
        ranks = np.empty(n_feat, dtype=int)
        ranks[order] = np.arange(1, n_feat + 1)

        retained_set = set(retained_names)
        for j, fname in enumerate(ctx.e4_feature_cols):
            task_prefix = fname.split("_")[0]
            fold_imp_rows.append(
                {
                    "track": track_label,
                    "outer_fold": fidx,
                    "model_class": clf_name,
                    "shap_scale": scale_desc,
                    "feature_name": fname,
                    "task_prefix": task_prefix,
                    "retained_in_fold": fname in retained_set,
                    "mean_abs_shap": float(mean_abs[j]),
                    "mean_signed_shap": float(mean_signed[j]),
                    "normalized_shap_share": float(norm_imp[j]),
                    "fold_rank": int(ranks[j]),
                }
            )

        for task_prefix in ("T1", "T4", "T5"):
            mask = [fname.startswith(f"{task_prefix}_") for fname in ctx.e4_feature_cols]
            task_share_rows.append(
                {
                    "track": track_label,
                    "outer_fold": fidx,
                    "model_class": clf_name,
                    "task_prefix": task_prefix,
                    "task_shap_share": float(np.sum(norm_imp[mask])),
                    "n_retained_task_features": int(sum(1 for fn in retained_names if fn.startswith(f"{task_prefix}_"))),
                }
            )

        y_pred = pipe.predict(X_te)
        y_prob = pipe.predict_proba(X_te)[:, 1]
        for i_local, sid in enumerate(g_te):
            top3_idx = np.argsort(-np.abs(full_fold_sv[i_local]))[:3]
            top3_str = "; ".join(
                f"{ctx.e4_feature_cols[idx]}={full_fold_sv[i_local, idx]:+.4f}" for idx in top3_idx
            )
            participant_rows.append(
                {
                    "track": track_label,
                    "outer_fold": fidx,
                    "subject_id": str(sid),
                    "y_true": int(y_te[i_local]),
                    "y_pred": int(y_pred[i_local]),
                    "y_prob": float(y_prob[i_local]),
                    "model_class": clf_name,
                    "shap_scale": scale_desc,
                    "base_value": base_val,
                    "top3_contributions": top3_str,
                }
            )

    oof_df = pd.DataFrame(oof_shap_full, columns=ctx.e4_feature_cols)
    oof_df.insert(0, "subject_id", ctx.subject_ids)
    oof_df.insert(1, "y_true", ctx.y)
    oof_df.insert(2, "track", track_label)

    return (
        pd.DataFrame(fold_imp_rows),
        pd.DataFrame(participant_rows),
        pd.DataFrame(task_share_rows),
        oof_df,
    )


def generate_shap_plots(
    ctx: Prompt8BContext,
    oof_shap_logreg_df: pd.DataFrame,
    fold_imp_df: pd.DataFrame,
    plots_dir: Path,
    top_k: int = 15,
) -> dict[str, Path]:
    """Generate SHAP beeswarm/summary and normalized importance comparison figures."""
    plots_dir.mkdir(parents=True, exist_ok=True)
    paths: dict[str, Path] = {}

    # 1. Fixed-family E4 Logistic Regression Beeswarm (coherent log-odds scale across all 70 OOF)
    sv_mat = oof_shap_logreg_df[ctx.e4_feature_cols].to_numpy(dtype=float)
    X_raw = ctx.e4_df[ctx.e4_feature_cols].to_numpy(dtype=float)
    # Standardize display colors visually per column using global feature z-score (display-only)
    mean_abs = np.mean(np.abs(sv_mat), axis=0)
    top_idx = np.argsort(-mean_abs)[:top_k][::-1]

    fig1, ax1 = plt.subplots(figsize=(9.5, 6.5))
    rng = np.random.default_rng(ctx.random_seed)
    for row_pos, col_idx in enumerate(top_idx):
        vals = sv_mat[:, col_idx]
        x_col = X_raw[:, col_idx]
        std = float(np.std(x_col))
        z = (x_col - np.mean(x_col)) / std if std > 0 else np.zeros_like(x_col)
        z_clip = np.clip(z, -2.5, 2.5)
        jitter = rng.uniform(-0.22, 0.22, size=len(vals))
        sc = ax1.scatter(vals, np.full_like(vals, row_pos) + jitter, c=z_clip, cmap="coolwarm", s=24, alpha=0.85)
    ax1.axvline(0.0, color="k", linestyle="--", linewidth=1.0)
    ax1.set_yticks(np.arange(len(top_idx)))
    ax1.set_yticklabels([ctx.e4_feature_cols[i] for i in top_idx], fontsize=9)
    ax1.set_xlabel("SHAP Value (Log-Odds Impact on P(Dyslexic=1), Held-Out OOF N=70)")
    ax1.set_title(f"ETDD70 E4 Fixed Logistic Regression — Top {top_k} Held-Out SHAP Beeswarm")
    cbar = fig1.colorbar(sc, ax=ax1)
    cbar.set_label("Standardized Feature Value (Low -> High)")
    ax1.grid(axis="x", alpha=0.3)
    p1 = plots_dir / "shap_beeswarm_e4_logreg.png"
    fig1.savefig(p1, dpi=200, bbox_inches="tight")
    plt.close(fig1)
    paths["shap_beeswarm"] = p1

    # 2. Mean Normalized SHAP Share Comparison: Primary Nested Selection vs Fixed LogReg
    agg = (
        fold_imp_df.groupby(["track", "feature_name"], as_index=False)["normalized_shap_share"]
        .agg(["mean", "std"])
        .reset_index()
    )
    nms_top = (
        agg[agg["track"] == "e4_nested_selection"]
        .sort_values("mean", ascending=False)
        .head(top_k)
        .sort_values("mean", ascending=True)
    )
    lr_map = dict(zip(agg[agg["track"] == "e4_fixed_logreg"]["feature_name"], agg[agg["track"] == "e4_fixed_logreg"]["mean"]))

    fig2, ax2 = plt.subplots(figsize=(9.5, 6.2))
    y_pos = np.arange(len(nms_top))
    h = 0.36
    ax2.barh(y_pos + h / 2, nms_top["mean"], height=h, label="E4 Nested Model Selection (Normalized/Fold)", color="#e67e22", alpha=0.9)
    ax2.barh(y_pos - h / 2, [lr_map.get(f, 0.0) for f in nms_top["feature_name"]], height=h, label="E4 Fixed Logistic Regression", color="#2980b9", alpha=0.9)
    ax2.set_yticks(y_pos)
    ax2.set_yticklabels(nms_top["feature_name"], fontsize=9)
    ax2.set_xlabel("Mean Normalized |SHAP| Share Across 5 Outer Folds")
    ax2.set_title(f"ETDD70 Primary E4 — Top {top_k} Mean Normalized SHAP Importance")
    ax2.legend(loc="lower right")
    ax2.grid(axis="x", alpha=0.3)
    p2 = plots_dir / "shap_summary_e4.png"
    fig2.savefig(p2, dpi=200, bbox_inches="tight")
    plt.close(fig2)
    paths["shap_summary"] = p2
    return paths

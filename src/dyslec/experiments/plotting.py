"""Visualization utilities for ETDD70 nested cross-validation outputs."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.metrics import (
    ConfusionMatrixDisplay,
    average_precision_score,
    confusion_matrix,
    precision_recall_curve,
    roc_auc_score,
    roc_curve,
)


def _format_model_label(name: str) -> str:
    mapping = {
        "dummy": "Dummy (Stratified)",
        "logistic_regression": "Logistic Regression",
        "svm": "SVM (Linear/RBF)",
        "random_forest": "Random Forest",
        "xgboost": "XGBoost",
        "lightgbm": "LightGBM",
        "nested_model_selection": "Nested Model Selection (E4)",
    }
    return mapping.get(name, name)


def plot_e4_confusion_matrices(
    oof_df: pd.DataFrame,
    selection_oof_df: pd.DataFrame,
    output_path: Path,
) -> Path:
    """Plot pooled OOF confusion matrices for all E4 models and E4 nested model selection."""
    e4 = oof_df[oof_df["feature_set_key"] == "E4_combined_3task"].copy()
    models = ["dummy", "logistic_regression", "svm", "random_forest", "xgboost", "lightgbm"]
    panels: list[tuple[str, pd.DataFrame]] = [
        (_format_model_label(m), e4[e4["model_name"] == m]) for m in models
    ]
    if not selection_oof_df.empty:
        panels.append(("Nested Model Selection", selection_oof_df))

    n_panels = len(panels)
    ncols = 4
    nrows = int(np.ceil(n_panels / ncols))
    fig, axes = plt.subplots(nrows, ncols, figsize=(4.2 * ncols, 3.8 * nrows))
    axes_flat = np.atleast_1d(axes).ravel()

    for idx, (label, sub) in enumerate(panels):
        ax = axes_flat[idx]
        cm = confusion_matrix(sub["y_true"], sub["y_pred"], labels=[0, 1])
        disp = ConfusionMatrixDisplay(cm, display_labels=["Non-Dyslexic", "Dyslexic"])
        disp.plot(ax=ax, cmap="Blues", colorbar=False, values_format="d")
        ax.set_title(label, fontsize=10, fontweight="bold")

    for j in range(n_panels, len(axes_flat)):
        axes_flat[j].axis("off")

    fig.suptitle("ETDD70 Primary Feature Set (E4: 99 features) — Pooled OOF Confusion Matrices", fontsize=12, fontweight="bold")
    fig.tight_layout()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_path, dpi=200, bbox_inches="tight")
    plt.close(fig)
    return output_path


def plot_e4_roc_and_pr_curves(
    oof_df: pd.DataFrame,
    selection_oof_df: pd.DataFrame,
    roc_path: Path,
    pr_path: Path,
) -> tuple[Path, Path]:
    """Plot pooled OOF ROC curves and Precision-Recall curves for primary E4."""
    e4 = oof_df[oof_df["feature_set_key"] == "E4_combined_3task"].copy()
    models = ["dummy", "logistic_regression", "svm", "random_forest", "xgboost", "lightgbm"]
    series_list: list[tuple[str, pd.DataFrame, str]] = [
        (_format_model_label(m), e4[e4["model_name"] == m], "--" if m == "dummy" else "-")
        for m in models
    ]
    if not selection_oof_df.empty:
        series_list.append(("Nested Model Selection (E4)", selection_oof_df, "-."))

    # ROC curve
    fig_roc, ax_roc = plt.subplots(figsize=(7.5, 6.0))
    for label, sub, ls in series_list:
        if sub.empty:
            continue
        fpr, tpr, _ = roc_curve(sub["y_true"], sub["y_score"])
        auc_val = roc_auc_score(sub["y_true"], sub["y_score"])
        ax_roc.plot(fpr, tpr, linestyle=ls, linewidth=2.0, label=f"{label} (AUC={auc_val:.3f})")
    ax_roc.plot([0, 1], [0, 1], "k:", linewidth=1.0, label="Chance (0.500)")
    ax_roc.set_xlabel("False Positive Rate (1 - Specificity)")
    ax_roc.set_ylabel("True Positive Rate (Sensitivity)")
    ax_roc.set_title("ETDD70 Primary E4 — Pooled Out-of-Fold ROC Curves (N=70)")
    ax_roc.legend(loc="lower right", fontsize=8.5)
    ax_roc.grid(alpha=0.3)
    roc_path.parent.mkdir(parents=True, exist_ok=True)
    fig_roc.savefig(roc_path, dpi=200, bbox_inches="tight")
    plt.close(fig_roc)

    # PR curve
    fig_pr, ax_pr = plt.subplots(figsize=(7.5, 6.0))
    for label, sub, ls in series_list:
        if sub.empty:
            continue
        prec, rec, _ = precision_recall_curve(sub["y_true"], sub["y_score"])
        ap_val = average_precision_score(sub["y_true"], sub["y_score"])
        ax_pr.plot(rec, prec, linestyle=ls, linewidth=2.0, label=f"{label} (AP={ap_val:.3f})")
    ax_pr.axhline(0.5, color="k", linestyle=":", linewidth=1.0, label="Baseline Prevalence (0.500)")
    ax_pr.set_xlabel("Recall (Sensitivity)")
    ax_pr.set_ylabel("Precision")
    ax_pr.set_title("ETDD70 Primary E4 — Pooled Out-of-Fold Precision-Recall Curves (N=70)")
    ax_pr.legend(loc="lower left", fontsize=8.5)
    ax_pr.grid(alpha=0.3)
    fig_pr.savefig(pr_path, dpi=200, bbox_inches="tight")
    plt.close(fig_pr)
    return roc_path, pr_path


def plot_task_and_overfitting_summaries(
    summary_df: pd.DataFrame,
    overfit_df: pd.DataFrame,
    task_comp_path: Path,
    overfit_path: Path,
) -> tuple[Path, Path]:
    """Plot task comparison (E1-E5) and train/inner/outer balanced accuracy gaps."""
    # Task comparison across non-dummy models
    non_dummy = summary_df[
        (summary_df["model_name"] != "dummy")
        & (summary_df["experiment_type"] == "fixed_model_cv")
    ].copy()
    pivot_bal = non_dummy.pivot(
        index="feature_set_key", columns="model_name", values="outer_balanced_accuracy_mean"
    )
    order = [
        "E1_T1_Syllables",
        "E2_T4_Meaningful_Text",
        "E3_T5_Pseudo_Text",
        "E4_combined_3task",
        "E5_combined_with_contrasts",
    ]
    pivot_bal = pivot_bal.reindex([k for k in order if k in pivot_bal.index])

    fig_t, ax_t = plt.subplots(figsize=(10, 5.5))
    pivot_bal.plot(kind="bar", ax=ax_t, width=0.75)
    ax_t.axhline(0.5, color="k", linestyle="--", linewidth=1.0, label="Chance (0.50)")
    ax_t.set_ylim(0.0, 1.05)
    ax_t.set_ylabel("Mean Outer-Fold Balanced Accuracy")
    ax_t.set_xlabel("Feature Set (E4 Primary, E1/E2/E3/E5 Secondary)")
    ax_t.set_title("ETDD70 Feature-Set & Model Comparison (5x3 Nested CV)")
    ax_t.tick_params(axis="x", rotation=18)
    ax_t.legend(loc="lower right", fontsize=8.5)
    ax_t.grid(axis="y", alpha=0.3)
    task_comp_path.parent.mkdir(parents=True, exist_ok=True)
    fig_t.savefig(task_comp_path, dpi=200, bbox_inches="tight")
    plt.close(fig_t)

    # Overfitting gaps on primary E4
    e4_ov = overfit_df[
        (overfit_df["feature_set_key"] == "E4_combined_3task")
        & (overfit_df["model_name"] != "dummy")
    ].copy()
    x = np.arange(len(e4_ov))
    width = 0.25
    fig_o, ax_o = plt.subplots(figsize=(9.5, 5.0))
    ax_o.bar(x - width, e4_ov["train_balanced_accuracy_mean"], width, label="Outer Train")
    ax_o.bar(x, e4_ov["inner_cv_balanced_accuracy_mean"], width, label="Inner CV (3-fold)")
    ax_o.bar(x + width, e4_ov["outer_balanced_accuracy_mean"], width, label="Outer Test (Untouched)")
    ax_o.axhline(0.5, color="k", linestyle="--", linewidth=1.0)
    ax_o.set_xticks(x)
    ax_o.set_xticklabels([_format_model_label(m) for m in e4_ov["model_name"]], rotation=15)
    ax_o.set_ylim(0.0, 1.08)
    ax_o.set_ylabel("Mean Balanced Accuracy")
    ax_o.set_title("ETDD70 Primary E4 — Train vs Inner-CV vs Outer-Test Overfitting Assessment")
    ax_o.legend(loc="lower right")
    ax_o.grid(axis="y", alpha=0.3)
    fig_o.savefig(overfit_path, dpi=200, bbox_inches="tight")
    plt.close(fig_o)
    return task_comp_path, overfit_path

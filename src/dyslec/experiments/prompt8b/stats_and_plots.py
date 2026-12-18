"""Participant-level bootstrap CIs, paired statistical tests, and Prompt 8B figures."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import binomtest
from sklearn.calibration import calibration_curve
from sklearn.metrics import brier_score_loss

from dyslec.experiments.metrics import compute_binary_classification_metrics


def stratified_participant_bootstrap_cis(
    oof_df: pd.DataFrame,
    label_col: str,
    n_bootstrap: int = 2000,
    seed: int = 42,
) -> pd.DataFrame:
    """Compute 95% stratified bootstrap CIs across N=70 OOF participant predictions."""
    rng = np.random.default_rng(seed)
    rows: list[dict[str, Any]] = []
    metrics_to_ci = [
        "balanced_accuracy",
        "accuracy",
        "sensitivity",
        "specificity",
        "precision",
        "f1",
        "roc_auc",
        "pr_auc",
        "mcc",
        "brier_score",
    ]

    for label, sub in oof_df.groupby(label_col, sort=False):
        s = sub.copy()
        s["subject_id"] = s["subject_id"].astype(str)
        s = s.sort_values("subject_id").reset_index(drop=True)
        y_t = s["y_true"].to_numpy(dtype=int)
        y_p = s["y_pred"].to_numpy(dtype=int)
        y_s = s["y_score"].to_numpy(dtype=float)

        pos_idx = np.where(y_t == 1)[0]
        neg_idx = np.where(y_t == 0)[0]

        point = compute_binary_classification_metrics(y_t, y_p, y_s)
        point["brier_score"] = float(brier_score_loss(y_t, y_s))

        boot_vals: dict[str, list[float]] = {m: [] for m in metrics_to_ci}
        for _ in range(n_bootstrap):
            b_pos = rng.choice(pos_idx, size=len(pos_idx), replace=True)
            b_neg = rng.choice(neg_idx, size=len(neg_idx), replace=True)
            idx = np.concatenate([b_pos, b_neg])
            bm = compute_binary_classification_metrics(y_t[idx], y_p[idx], y_s[idx])
            bm["brier_score"] = float(brier_score_loss(y_t[idx], y_s[idx]))
            for m in metrics_to_ci:
                boot_vals[m].append(float(bm[m]))

        row: dict[str, Any] = {
            "model_identifier": label,
            "n_participants": int(len(s)),
        }
        for m in metrics_to_ci:
            arr = np.asarray(boot_vals[m], dtype=float)
            row[f"{m}_point"] = float(point[m])
            row[f"{m}_ci95_low"] = float(np.nanpercentile(arr, 2.5))
            row[f"{m}_ci95_high"] = float(np.nanpercentile(arr, 97.5))
        rows.append(row)

    return pd.DataFrame(rows)


def holm_bonferroni(p_values: list[float]) -> list[float]:
    """Return Holm-Bonferroni step-down adjusted p-values preserving original order."""
    m = len(p_values)
    order = np.argsort(p_values)
    adjusted = np.zeros(m, dtype=float)
    running_max = 0.0
    for rank, idx in enumerate(order):
        adj = min(1.0, p_values[idx] * (m - rank))
        running_max = max(running_max, adj)
        adjusted[idx] = running_max
    return adjusted.tolist()


def paired_oof_comparisons(
    oof_lookup: dict[str, pd.DataFrame],
    pairs: list[tuple[str, str, str]],
    n_permutations: int = 5000,
    seed: int = 42,
) -> pd.DataFrame:
    """Run exact McNemar and paired permutation tests on identical OOF participants."""
    rng = np.random.default_rng(seed)
    rows: list[dict[str, Any]] = []

    for family_name, key_a, key_b in pairs:
        df_a = oof_lookup[key_a].copy()
        df_b = oof_lookup[key_b].copy()
        df_a["subject_id"] = df_a["subject_id"].astype(str)
        df_b["subject_id"] = df_b["subject_id"].astype(str)
        df_a = df_a.sort_values("subject_id").reset_index(drop=True)
        df_b = df_b.sort_values("subject_id").reset_index(drop=True)
        if not np.array_equal(df_a["subject_id"].to_numpy(), df_b["subject_id"].to_numpy()):
            raise ValueError(f"Subject alignment mismatch between {key_a} and {key_b}.")

        y_t = df_a["y_true"].to_numpy(dtype=int)
        corr_a = (df_a["y_pred"].to_numpy(dtype=int) == y_t).astype(float)
        corr_b = (df_b["y_pred"].to_numpy(dtype=int) == y_t).astype(float)
        diff_acc = corr_a - corr_b

        # Discordant counts for exact McNemar
        n_a_only = int(np.sum((corr_a == 1) & (corr_b == 0)))
        n_b_only = int(np.sum((corr_a == 0) & (corr_b == 1)))
        n_disc = n_a_only + n_b_only
        p_mcnemar = float(binomtest(min(n_a_only, n_b_only), n=n_disc, p=0.5).pvalue) if n_disc > 0 else 1.0

        # Paired sign-flip permutation on Brier score difference (Brier_B - Brier_A, positive favors A)
        brier_a = (df_a["y_score"].to_numpy(dtype=float) - y_t) ** 2
        brier_b = (df_b["y_score"].to_numpy(dtype=float) - y_t) ** 2
        diff_brier = brier_b - brier_a  # > 0 means A has lower Brier loss
        obs_brier_diff = float(np.mean(diff_brier))
        signs = rng.choice([-1.0, 1.0], size=(n_permutations, len(y_t)))
        perm_means = np.mean(signs * diff_brier[None, :], axis=1)
        p_perm_brier = float((np.sum(np.abs(perm_means) >= abs(obs_brier_diff)) + 1) / (n_permutations + 1))

        m_a = compute_binary_classification_metrics(y_t, df_a["y_pred"].to_numpy(), df_a["y_score"].to_numpy())
        m_b = compute_binary_classification_metrics(y_t, df_b["y_pred"].to_numpy(), df_b["y_score"].to_numpy())

        rows.append(
            {
                "comparison_group": family_name,
                "model_a": key_a,
                "model_b": key_b,
                "bal_acc_a": m_a["balanced_accuracy"],
                "bal_acc_b": m_b["balanced_accuracy"],
                "bal_acc_diff_a_minus_b": m_a["balanced_accuracy"] - m_b["balanced_accuracy"],
                "roc_auc_a": m_a["roc_auc"],
                "roc_auc_b": m_b["roc_auc"],
                "roc_auc_diff_a_minus_b": m_a["roc_auc"] - m_b["roc_auc"],
                "acc_diff_mean": float(np.mean(diff_acc)),
                "mcnemar_a_correct_only": n_a_only,
                "mcnemar_b_correct_only": n_b_only,
                "p_mcnemar_exact": p_mcnemar,
                "brier_diff_b_minus_a": obs_brier_diff,
                "p_perm_brier": p_perm_brier,
            }
        )

    out_df = pd.DataFrame(rows)
    out_df["p_mcnemar_holm"] = holm_bonferroni(out_df["p_mcnemar_exact"].tolist())
    out_df["p_perm_brier_holm"] = holm_bonferroni(out_df["p_perm_brier"].tolist())
    return out_df


def generate_prompt8b_plots(
    baseline_df: pd.DataFrame,
    ablation_df: pd.DataFrame,
    reduction_df: pd.DataFrame,
    lc_df: pd.DataFrame,
    cal_curves_df: pd.DataFrame,
    p7a_summary_df: pd.DataFrame,
    plots_dir: Path,
) -> dict[str, Path]:
    """Create the five Prompt 8B publication-quality figures."""
    plots_dir.mkdir(parents=True, exist_ok=True)
    paths: dict[str, Path] = {}

    # 1. Baseline vs E4 advanced comparison
    p7a_e4 = p7a_summary_df[p7a_summary_df["feature_set_key"] == "E4_combined_3task"].copy()
    nms_row = p7a_e4[p7a_e4["experiment_type"] == "primary_nested_model_selection"].iloc[0]
    lr_row = p7a_e4[p7a_e4["model_name"] == "logistic_regression"].iloc[0]
    dummy_row = p7a_e4[p7a_e4["model_name"] == "dummy"].iloc[0]

    base_tuned = baseline_df[baseline_df["model_variant"] == "tuned_lr"].copy()
    comp_items = [
        ("Dummy (E4)", dummy_row["outer_balanced_accuracy_mean"], dummy_row["outer_balanced_accuracy_std"]),
        ("A1: T4 Core (4 feat)", base_tuned[base_tuned["baseline_set"] == "A1_t4_core_4"]["outer_balanced_accuracy_mean"].iloc[0], base_tuned[base_tuned["baseline_set"] == "A1_t4_core_4"]["outer_balanced_accuracy_std"].iloc[0]),
        ("A2: T4 Classic (8 feat)", base_tuned[base_tuned["baseline_set"] == "A2_t4_classic_8"]["outer_balanced_accuracy_mean"].iloc[0], base_tuned[base_tuned["baseline_set"] == "A2_t4_classic_8"]["outer_balanced_accuracy_std"].iloc[0]),
        ("A3: 3-Task Classic (24 feat)", base_tuned[base_tuned["baseline_set"] == "A3_3task_classic_24"]["outer_balanced_accuracy_mean"].iloc[0], base_tuned[base_tuned["baseline_set"] == "A3_3task_classic_24"]["outer_balanced_accuracy_std"].iloc[0]),
        ("E4 Nested Selection (99)", nms_row["outer_balanced_accuracy_mean"], nms_row["outer_balanced_accuracy_std"]),
        ("E4 Fixed LogReg (99)", lr_row["outer_balanced_accuracy_mean"], lr_row["outer_balanced_accuracy_std"]),
    ]
    fig1, ax1 = plt.subplots(figsize=(9.5, 5.0))
    labels1, means1, sds1 = zip(*comp_items)
    colors1 = ["#7f8c8d", "#3498db", "#2980b9", "#1f618d", "#e67e22", "#27ae60"]
    ax1.bar(np.arange(len(labels1)), means1, yerr=sds1, capsize=4, color=colors1, alpha=0.9)
    ax1.axhline(0.5, color="k", linestyle="--", linewidth=1.0)
    ax1.set_xticks(np.arange(len(labels1)))
    ax1.set_xticklabels(labels1, rotation=18, ha="right")
    ax1.set_ylim(0.0, 1.08)
    ax1.set_ylabel("Mean Outer-Fold Balanced Accuracy (± SD)")
    ax1.set_title("ETDD70: Simple Interpretable Baselines vs. E4 Models (5-Fold Outer CV)")
    ax1.grid(axis="y", alpha=0.3)
    p1 = plots_dir / "baseline_vs_advanced_e4.png"
    fig1.savefig(p1, dpi=200, bbox_inches="tight")
    plt.close(fig1)
    paths["baseline_vs_advanced"] = p1

    # 2. Task ablation performance comparison (all 7 combinations)
    combo_order = ["T1", "T4", "T5", "T1+T4", "T1+T5", "T4+T5", "T1+T4+T5"]
    ab_piv = ablation_df[ablation_df["model_name"].isin(["nested_model_selection", "logistic_regression", "svm", "xgboost"])].pivot(
        index="task_combination", columns="model_name", values="outer_balanced_accuracy_mean"
    ).reindex(combo_order)
    fig2, ax2 = plt.subplots(figsize=(10.0, 5.2))
    ab_piv[["nested_model_selection", "logistic_regression", "svm", "xgboost"]].plot(kind="bar", ax=ax2, width=0.78)
    ax2.axhline(0.5, color="k", linestyle="--", linewidth=1.0)
    ax2.set_ylim(0.4, 1.02)
    ax2.set_ylabel("Mean Outer-Fold Balanced Accuracy")
    ax2.set_xlabel("Task Combination")
    ax2.set_title("ETDD70 7-Combination Task Ablation Study (Identical 5x3 Splits)")
    ax2.tick_params(axis="x", rotation=15)
    ax2.legend(loc="lower right", fontsize=8.5)
    ax2.grid(axis="y", alpha=0.3)
    p2 = plots_dir / "task_ablation_comparison.png"
    fig2.savefig(p2, dpi=200, bbox_inches="tight")
    plt.close(fig2)
    paths["task_ablation"] = p2

    # 3. Full vs reduced feature performance (LogReg across K and 3 selectors)
    lr_red = reduction_df[reduction_df["model_name"] == "logistic_regression"].copy()
    fig3, ax3 = plt.subplots(figsize=(8.5, 5.2))
    for meth in ["f_classif", "mutual_info", "l1_logreg"]:
        sub = lr_red[lr_red["selection_method"] == meth].sort_values("k_requested")
        ax3.plot(sub["k_requested"], sub["outer_balanced_accuracy_mean"], marker="o", linewidth=2.0, label=f"Selector: {meth}")
    ax3.axhline(lr_row["outer_balanced_accuracy_mean"], color="#27ae60", linestyle="--", linewidth=1.8, label=f"Full E4 LogReg (99 feat): {lr_row['outer_balanced_accuracy_mean']:.3f}")
    ax3.axhline(nms_row["outer_balanced_accuracy_mean"], color="#e67e22", linestyle=":", linewidth=1.8, label=f"Full E4 Nested Selection: {nms_row['outer_balanced_accuracy_mean']:.3f}")
    ax3.set_xticks([5, 10, 15, 25])
    ax3.set_ylim(0.60, 0.95)
    ax3.set_xlabel("Number of Features Selected Inside Training Fold (K)")
    ax3.set_ylabel("Mean Outer-Fold Balanced Accuracy (Logistic Regression)")
    ax3.set_title("ETDD70 In-Fold Feature Reduction: Reduced K vs. Full E4 Performance")
    ax3.legend(loc="lower right", fontsize=8.5)
    ax3.grid(alpha=0.3)
    p3 = plots_dir / "feature_reduction_comparison.png"
    fig3.savefig(p3, dpi=200, bbox_inches="tight")
    plt.close(fig3)
    paths["feature_reduction"] = p3

    # 4. Learning curves
    fig4, ax4 = plt.subplots(figsize=(8.5, 5.2))
    for m_name, color in [("logistic_regression", "#2980b9"), ("random_forest", "#c0392b")]:
        sub = lc_df[lc_df["model_name"] == m_name].sort_values("n_train_participants")
        ax4.plot(sub["n_train_participants"], sub["train_bal_acc_mean"], linestyle="--", marker="s", color=color, alpha=0.65, label=f"{m_name} (Train)")
        ax4.plot(sub["n_train_participants"], sub["outer_bal_acc_mean"], linestyle="-", marker="o", color=color, linewidth=2.0, label=f"{m_name} (Outer Test)")
        ax4.fill_between(
            sub["n_train_participants"],
            sub["outer_bal_acc_mean"] - sub["outer_bal_acc_std"],
            sub["outer_bal_acc_mean"] + sub["outer_bal_acc_std"],
            color=color,
            alpha=0.12,
        )
    ax4.set_xlabel("Training Subset Size (Participants per Outer Training Fold)")
    ax4.set_ylabel("Mean Balanced Accuracy")
    ax4.set_ylim(0.45, 1.05)
    ax4.set_title("ETDD70 Participant-Level Learning Curves on Primary E4")
    ax4.legend(loc="lower right", fontsize=8.5)
    ax4.grid(alpha=0.3)
    p4 = plots_dir / "learning_curves_e4.png"
    fig4.savefig(p4, dpi=200, bbox_inches="tight")
    plt.close(fig4)
    paths["learning_curves"] = p4

    # 5. Calibration plots (5 quantile bins on N=70 OOF)
    fig5, ax5 = plt.subplots(figsize=(7.2, 6.0))
    ax5.plot([0, 1], [0, 1], "k:", linewidth=1.2, label="Perfect Calibration")
    for label in ["logistic_regression", "svm", "random_forest", "nested_model_selection", "logreg_sigmoid"]:
        sub = cal_curves_df[cal_curves_df["curve_label"] == label]
        if sub.empty:
            continue
        prob_true, prob_pred = calibration_curve(sub["y_true"], sub["y_score"], n_bins=5, strategy="quantile")
        brier = brier_score_loss(sub["y_true"], sub["y_score"])
        ax5.plot(prob_pred, prob_true, marker="o", linewidth=1.8, label=f"{label} (Brier={brier:.3f})")
    ax5.set_xlabel("Mean Predicted Probability (Dyslexic=1)")
    ax5.set_ylabel("Observed Positive Fraction")
    ax5.set_title("ETDD70 Primary E4 — Pooled Out-of-Fold Calibration Curves (N=70)")
    ax5.legend(loc="upper left", fontsize=8.5)
    ax5.grid(alpha=0.3)
    p5 = plots_dir / "calibration_curves_e4.png"
    fig5.savefig(p5, dpi=200, bbox_inches="tight")
    plt.close(fig5)
    paths["calibration_curves"] = p5

    return paths

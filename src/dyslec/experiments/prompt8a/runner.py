"""Orchestrator for Prompt 8A SHAP explainability, stability & permutation testing."""

from __future__ import annotations

import json
import os
import shutil
import time
import warnings
from pathlib import Path
from typing import Any

import pandas as pd

from dyslec.experiments.prompt8a.permutation_test import (
    plot_permutation_null_distribution,
    run_label_permutation_experiment,
)
from dyslec.experiments.prompt8a.shap_eval import (
    compute_fold_shap_for_track,
    generate_shap_plots,
)
from dyslec.experiments.prompt8a.stability import (
    compute_cross_fold_stability_summary,
    compute_heldout_permutation_importance,
    generate_stability_and_permutation_plots,
    identify_collinear_clusters,
)
from dyslec.experiments.prompt8b.core import load_prompt8b_context
from dyslec.experiments.tracker import _get_git_commit
from dyslec.logging_utils import setup_logger


class Prompt8AValidationRunner:
    """Executes Prompt 8A experiments without altering Prompt 7A or 8B artifacts."""

    def __init__(self, config: dict[str, Any]) -> None:
        self.config = config
        self.ctx = load_prompt8b_context(config)
        self.out_dir = Path(config["paths"]["outputs_dir"])
        self.out_dir.mkdir(parents=True, exist_ok=True)
        # Override outputs_dir on ctx for Prompt 8A artifacts
        self.ctx.outputs_dir = self.out_dir
        self.plots_dir = self.out_dir / "plots"
        self.plots_dir.mkdir(parents=True, exist_ok=True)
        self.logger = setup_logger(
            "dyslec.experiments.prompt8a",
            log_file=self.out_dir / "prompt8a.log",
        )

    def _get_pipeline_maps(self) -> tuple[dict[int, Path], dict[int, Path]]:
        p7a_dir = self.ctx.prompt7a_run_dir
        nms_df = pd.read_csv(p7a_dir / "nested_model_selection_results.csv")
        fm_df = pd.read_csv(p7a_dir / "fold_metrics.csv")
        lr_df = fm_df[(fm_df["feature_set_key"] == "E4_combined_3task") & (fm_df["model_name"] == "logistic_regression")]

        nms_map = {int(r["outer_fold"]): Path(r["pipeline_path"]) for _, r in nms_df.iterrows()}
        lr_map = {int(r["outer_fold"]): Path(r["pipeline_path"]) for _, r in lr_df.iterrows()}
        return nms_map, lr_map

    def run_shap_and_stability(self) -> dict[str, Any]:
        """Run Experiment A (SHAP) and Experiment B (Feature Stability & Held-Out Perm Imp)."""
        os.environ.setdefault("OMP_NUM_THREADS", "1")
        os.environ.setdefault("MKL_NUM_THREADS", "1")
        warnings.filterwarnings(
            "ignore",
            message="X does not have valid feature names, but LGBMClassifier was fitted with feature names",
            category=UserWarning,
        )

        t0 = time.perf_counter()
        nms_map, lr_map = self._get_pipeline_maps()

        self.logger.info("Running Experiment A: SHAP Explainability...")
        shap_f_nms, part_nms, task_nms, oof_nms = compute_fold_shap_for_track(
            self.ctx, nms_map, "e4_nested_selection"
        )
        shap_f_lr, part_lr, task_lr, oof_lr = compute_fold_shap_for_track(
            self.ctx, lr_map, "e4_fixed_logreg"
        )

        shap_fold_df = pd.concat([shap_f_nms, shap_f_lr], ignore_index=True)
        part_df = pd.concat([part_nms, part_lr], ignore_index=True)
        task_df = pd.concat([task_nms, task_lr], ignore_index=True)
        oof_shap_df = pd.concat([oof_nms, oof_lr], ignore_index=True)

        shap_fold_df.to_csv(self.out_dir / "shap_importance_by_fold.csv", index=False)
        part_df.to_csv(self.out_dir / "shap_participant_explanations.csv", index=False)
        task_df.to_csv(self.out_dir / "shap_task_shares.csv", index=False)
        oof_shap_df.to_csv(self.out_dir / "shap_values_oof.csv", index=False)

        shap_plots = generate_shap_plots(
            self.ctx,
            oof_lr,
            shap_fold_df,
            self.plots_dir,
            top_k=int(self.config["shap"]["top_k_display"]),
        )

        self.logger.info("Running Experiment B: Held-Out Permutation Importance & Stability...")
        n_rep = int(self.config["stability"]["permutation_repeats"])
        perm_nms = compute_heldout_permutation_importance(
            self.ctx, nms_map, "e4_nested_selection", n_repeats=n_rep
        )
        perm_lr = compute_heldout_permutation_importance(
            self.ctx, lr_map, "e4_fixed_logreg", n_repeats=n_rep
        )
        perm_fold_df = pd.concat([perm_nms, perm_lr], ignore_index=True)
        perm_fold_df.to_csv(self.out_dir / "heldout_permutation_importance_by_fold.csv", index=False)

        stab_summary, feat_summary = compute_cross_fold_stability_summary(
            shap_fold_df,
            perm_fold_df,
            top_k_values=[int(k) for k in self.config["stability"]["top_k_values"]],
        )
        stab_summary.to_csv(self.out_dir / "stability_summary_metrics.csv", index=False)
        feat_summary.to_csv(self.out_dir / "feature_importance_summary.csv", index=False)

        clusters = identify_collinear_clusters(
            self.ctx, threshold=float(self.config["stability"]["collinearity_cluster_threshold"])
        )
        clusters.to_csv(self.out_dir / "collinear_feature_clusters.csv", index=False)

        stab_plots = generate_stability_and_permutation_plots(
            feat_summary, self.plots_dir, top_k=int(self.config["shap"]["top_k_display"])
        )

        elapsed = round(time.perf_counter() - t0, 3)
        return {
            "shap_stability_elapsed_sec": elapsed,
            "shap_plots": {k: str(v) for k, v in shap_plots.items()},
            "stability_plots": {k: str(v) for k, v in stab_plots.items()},
        }

    def run_label_permutations(self, target_valid: int) -> dict[str, Any]:
        """Run Experiment C: Participant-level label permutation test."""
        os.environ.setdefault("OMP_NUM_THREADS", "1")
        os.environ.setdefault("MKL_NUM_THREADS", "1")
        warnings.filterwarnings(
            "ignore",
            message="X does not have valid feature names, but LGBMClassifier was fitted with feature names",
            category=UserWarning,
        )

        res7a = pd.read_csv(self.ctx.prompt7a_run_dir / "experiment_results.csv")
        nms_row = res7a[res7a["experiment_type"] == "primary_nested_model_selection"].iloc[0]
        lr_row = res7a[(res7a["feature_set_key"] == "E4_combined_3task") & (res7a["model_name"] == "logistic_regression")].iloc[0]
        obs_outer = float(nms_row["outer_balanced_accuracy_mean"])
        obs_pooled = float(nms_row["pooled_oof_balanced_accuracy"])
        fixed_lr_outer = float(lr_row["outer_balanced_accuracy_mean"])

        self.logger.info("Running Experiment C: Label Permutation Test (target_valid=%d)...", target_valid)
        perm_df, summary = run_label_permutation_experiment(
            self.ctx,
            self.config,
            target_valid=target_valid,
            observed_outer_bal_acc=obs_outer,
            observed_pooled_bal_acc=obs_pooled,
        )
        null_plot = plot_permutation_null_distribution(
            perm_df,
            observed_outer_bal_acc=obs_outer,
            empirical_p=summary["empirical_p_outer_bal_acc"],
            output_path=self.plots_dir / "label_permutation_null_distribution.png",
            fixed_logreg_bal_acc=fixed_lr_outer,
        )
        summary["null_plot"] = str(null_plot)
        with (self.out_dir / "label_permutation_summary.json").open("w", encoding="utf-8") as fh:
            json.dump(summary, fh, indent=2)
        return summary

    def write_manifest(self, extra: dict[str, Any]) -> dict[str, Any]:
        out_bytes = sum(p.stat().st_size for p in self.out_dir.rglob("*") if p.is_file())
        du = shutil.disk_usage(".")
        manifest = {
            "experiment_id": "etdd70_prompt8a",
            "git_commit_base": _get_git_commit(),
            "random_seed": self.ctx.random_seed,
            "outputs_consumed_mb": round(out_bytes / (1024**2), 3),
            "remaining_free_disk_gb": round(du.free / (1024**3), 2),
            **extra,
        }
        with (self.out_dir / "prompt8a_manifest.json").open("w", encoding="utf-8") as fh:
            json.dump(manifest, fh, indent=2)
        return manifest

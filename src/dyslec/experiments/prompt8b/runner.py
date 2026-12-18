"""End-to-end orchestrator for Prompt 8B ETDD70 evaluations."""

from __future__ import annotations

import json
import os
import shutil
import time
import warnings
from pathlib import Path
from typing import Any

import pandas as pd

from dyslec.experiments.prompt8b.core import load_prompt8b_context
from dyslec.experiments.prompt8b.experiment_c import run_experiment_c_feature_reduction
from dyslec.experiments.prompt8b.experiment_d import run_experiment_d_robustness
from dyslec.experiments.prompt8b.experiments_ab import (
    run_experiment_a_baselines,
    run_experiment_b_task_ablation,
)
from dyslec.experiments.prompt8b.stats_and_plots import (
    generate_prompt8b_plots,
    paired_oof_comparisons,
    stratified_participant_bootstrap_cis,
)
from dyslec.experiments.tracker import _get_git_commit
from dyslec.logging_utils import setup_logger


class Prompt8BEvaluationRunner:
    """Executes Experiments A, B, C, D and statistical testing without modifying Prompt 7A."""

    def __init__(self, config: dict[str, Any]) -> None:
        self.config = config
        self.ctx = load_prompt8b_context(config)
        self.logger = setup_logger(
            "dyslec.experiments.prompt8b",
            log_file=self.ctx.outputs_dir / "prompt8b.log",
        )

    def run(self) -> dict[str, Any]:
        os.environ.setdefault("OMP_NUM_THREADS", "1")
        os.environ.setdefault("MKL_NUM_THREADS", "1")
        warnings.filterwarnings(
            "ignore",
            message="X does not have valid feature names, but LGBMClassifier was fitted with feature names",
            category=UserWarning,
        )

        t0 = time.perf_counter()
        out = self.ctx.outputs_dir
        p7a_dir = self.ctx.prompt7a_run_dir

        # Experiment A: Simple Interpretable Baselines
        if (out / "exp_a_baselines_summary.csv").exists() and (out / "exp_a_baselines_oof.csv").exists():
            self.logger.info("Resuming saved Experiment A outputs.")
            base_sum = pd.read_csv(out / "exp_a_baselines_summary.csv")
            base_oof = pd.read_csv(out / "exp_a_baselines_oof.csv")
        else:
            self.logger.info("Running Experiment A: Simple Interpretable Baselines...")
            base_sum, base_folds, base_oof = run_experiment_a_baselines(self.ctx, self.config)
            base_sum.to_csv(out / "exp_a_baselines_summary.csv", index=False)
            base_folds.to_csv(out / "exp_a_baselines_folds.csv", index=False)
            base_oof.to_csv(out / "exp_a_baselines_oof.csv", index=False)

        # Experiment B: 7-Way Task Ablation
        if (out / "exp_b_task_ablation_summary.csv").exists() and (out / "exp_b_task_ablation_oof.csv").exists():
            self.logger.info("Resuming saved Experiment B outputs.")
            ab_sum = pd.read_csv(out / "exp_b_task_ablation_summary.csv")
            ab_oof = pd.read_csv(out / "exp_b_task_ablation_oof.csv")
        else:
            self.logger.info("Running Experiment B: 7-Combination Task Ablation...")
            ab_sum, ab_folds, ab_oof = run_experiment_b_task_ablation(self.ctx, self.config)
            ab_sum.to_csv(out / "exp_b_task_ablation_summary.csv", index=False)
            ab_folds.to_csv(out / "exp_b_task_ablation_folds.csv", index=False)
            ab_oof.to_csv(out / "exp_b_task_ablation_oof.csv", index=False)

        # Experiment C: Fold-Local Feature Reduction & Stability
        if (out / "exp_c_feature_reduction_summary.csv").exists() and (out / "exp_c_feature_reduction_oof.csv").exists():
            self.logger.info("Resuming saved Experiment C outputs.")
            red_sum = pd.read_csv(out / "exp_c_feature_reduction_summary.csv")
            red_oof = pd.read_csv(out / "exp_c_feature_reduction_oof.csv")
        else:
            self.logger.info("Running Experiment C: Fold-Local Feature Reduction...")
            red_sum, red_folds, red_oof, red_stab = run_experiment_c_feature_reduction(self.ctx, self.config)
            red_sum.to_csv(out / "exp_c_feature_reduction_summary.csv", index=False)
            red_folds.to_csv(out / "exp_c_feature_reduction_folds.csv", index=False)
            red_oof.to_csv(out / "exp_c_feature_reduction_oof.csv", index=False)
            red_stab.to_csv(out / "exp_c_feature_stability.csv", index=False)

        # Experiment D: Robustness, Learning Curves & Calibration
        if (out / "exp_d_calibration_summary.csv").exists() and (out / "exp_d_learning_curves.csv").exists():
            self.logger.info("Resuming saved Experiment D outputs.")
            rob_sens = pd.read_csv(out / "exp_d_preprocessing_sensitivity.csv")
            rob_lc = pd.read_csv(out / "exp_d_learning_curves.csv")
            rob_cal = pd.read_csv(out / "exp_d_calibration_summary.csv")
            cal_curves = pd.read_csv(out / "exp_d_calibration_oof_curves.csv")
        else:
            self.logger.info("Running Experiment D: Robustness, Learning Curves & Calibration...")
            rob_sens, rob_lc, rob_cal, cal_curves = run_experiment_d_robustness(self.ctx, self.config)
            rob_sens.to_csv(out / "exp_d_preprocessing_sensitivity.csv", index=False)
            rob_lc.to_csv(out / "exp_d_learning_curves.csv", index=False)
            rob_cal.to_csv(out / "exp_d_calibration_summary.csv", index=False)
            cal_curves.to_csv(out / "exp_d_calibration_oof_curves.csv", index=False)

        # Statistical Evaluation: Bootstrap CIs + Paired OOF Comparisons
        self.logger.info("Running Statistical Evaluation (Bootstrap CIs & Paired Tests)...")
        p7a_oof = pd.read_csv(p7a_dir / "oof_predictions.csv")
        p7a_sel_oof = pd.read_csv(p7a_dir / "nested_model_selection_oof.csv")
        p7a_sum = pd.read_csv(p7a_dir / "experiment_results.csv")

        oof_lookup: dict[str, pd.DataFrame] = {
            "E4_nested_selection": p7a_sel_oof,
            "E4_dummy": p7a_oof[(p7a_oof["feature_set_key"] == "E4_combined_3task") & (p7a_oof["model_name"] == "dummy")],
            "E4_logreg": p7a_oof[(p7a_oof["feature_set_key"] == "E4_combined_3task") & (p7a_oof["model_name"] == "logistic_regression")],
            "E4_svm": p7a_oof[(p7a_oof["feature_set_key"] == "E4_combined_3task") & (p7a_oof["model_name"] == "svm")],
            "E4_rf": p7a_oof[(p7a_oof["feature_set_key"] == "E4_combined_3task") & (p7a_oof["model_name"] == "random_forest")],
            "E4_xgb": p7a_oof[(p7a_oof["feature_set_key"] == "E4_combined_3task") & (p7a_oof["model_name"] == "xgboost")],
            "E4_lgbm": p7a_oof[(p7a_oof["feature_set_key"] == "E4_combined_3task") & (p7a_oof["model_name"] == "lightgbm")],
            "E5_logreg": p7a_oof[(p7a_oof["feature_set_key"] == "E5_combined_with_contrasts") & (p7a_oof["model_name"] == "logistic_regression")],
            "E2_T4_xgb": p7a_oof[(p7a_oof["feature_set_key"] == "E2_T4_Meaningful_Text") & (p7a_oof["model_name"] == "xgboost")],
            "E2_T4_logreg": p7a_oof[(p7a_oof["feature_set_key"] == "E2_T4_Meaningful_Text") & (p7a_oof["model_name"] == "logistic_regression")],
            "E1_T1_logreg": p7a_oof[(p7a_oof["feature_set_key"] == "E1_T1_Syllables") & (p7a_oof["model_name"] == "logistic_regression")],
            "E3_T5_logreg": p7a_oof[(p7a_oof["feature_set_key"] == "E3_T5_Pseudo_Text") & (p7a_oof["model_name"] == "logistic_regression")],
            "A1_t4_core_4_tuned": base_oof[base_oof["experiment_label"] == "A1_t4_core_4__tuned_lr"],
            "A2_t4_classic_8_tuned": base_oof[base_oof["experiment_label"] == "A2_t4_classic_8__tuned_lr"],
            "A3_3task_classic_24_tuned": base_oof[base_oof["experiment_label"] == "A3_3task_classic_24__tuned_lr"],
            "T1_T4_nested_sel": ab_oof[ab_oof["experiment_label"] == "T1+T4__nested_model_selection"],
            "T4_T5_nested_sel": ab_oof[ab_oof["experiment_label"] == "T4+T5__nested_model_selection"],
            "T1_T5_nested_sel": ab_oof[ab_oof["experiment_label"] == "T1+T5__nested_model_selection"],
            "T4_nested_sel": ab_oof[ab_oof["experiment_label"] == "T4__nested_model_selection"],
            "C_l1_k10_logreg": red_oof[red_oof["experiment_label"] == "l1_logreg__k10__logistic_regression"],
            "C_l1_k15_logreg": red_oof[red_oof["experiment_label"] == "l1_logreg__k15__logistic_regression"],
            "C_fclassif_k15_logreg": red_oof[red_oof["experiment_label"] == "f_classif__k15__logistic_regression"],
        }

        ci_input = pd.concat(
            [df.assign(stat_model=k)[["stat_model", "subject_id", "y_true", "y_pred", "y_score"]] for k, df in oof_lookup.items()],
            ignore_index=True,
        )
        stat_cfg = self.config["statistics"]
        ci_df = stratified_participant_bootstrap_cis(
            ci_input,
            label_col="stat_model",
            n_bootstrap=int(stat_cfg["n_bootstrap"]),
            seed=self.ctx.random_seed,
        )
        ci_df.to_csv(out / "stat_bootstrap_cis.csv", index=False)

        pairs = [
            ("primary_vs_dummy", "E4_nested_selection", "E4_dummy"),
            ("primary_fixed_lr_vs_dummy", "E4_logreg", "E4_dummy"),
            ("primary_lr_vs_nested_sel", "E4_logreg", "E4_nested_selection"),
            ("primary_lr_vs_baseline_a1", "E4_logreg", "A1_t4_core_4_tuned"),
            ("primary_lr_vs_baseline_a2", "E4_logreg", "A2_t4_classic_8_tuned"),
            ("primary_lr_vs_baseline_a3", "E4_logreg", "A3_3task_classic_24_tuned"),
            ("nested_sel_vs_baseline_a2", "E4_nested_selection", "A2_t4_classic_8_tuned"),
            ("e4_lr_vs_rf", "E4_logreg", "E4_rf"),
            ("e4_lr_vs_xgb", "E4_logreg", "E4_xgb"),
            ("e4_lr_vs_lgbm", "E4_logreg", "E4_lgbm"),
            ("e4_lr_vs_svm", "E4_logreg", "E4_svm"),
            ("e4_lr_vs_e1_t1_lr", "E4_logreg", "E1_T1_logreg"),
            ("e4_lr_vs_e2_t4_lr", "E4_logreg", "E2_T4_logreg"),
            ("e4_lr_vs_e3_t5_lr", "E4_logreg", "E3_T5_logreg"),
            ("e5_lr_vs_e4_lr", "E5_logreg", "E4_logreg"),
            ("e4_lr_vs_k15_l1_lr", "E4_logreg", "C_l1_k15_logreg"),
            ("e4_lr_vs_k10_l1_lr", "E4_logreg", "C_l1_k10_logreg"),
        ]
        paired_df = paired_oof_comparisons(
            oof_lookup,
            pairs=pairs,
            n_permutations=int(stat_cfg["n_permutations"]),
            seed=self.ctx.random_seed,
        )
        paired_df.to_csv(out / "stat_paired_comparisons.csv", index=False)

        # Figures
        plot_paths = generate_prompt8b_plots(
            baseline_df=base_sum,
            ablation_df=ab_sum,
            reduction_df=red_sum,
            lc_df=rob_lc,
            cal_curves_df=cal_curves,
            p7a_summary_df=p7a_sum,
            plots_dir=out / "plots",
        )

        elapsed_sec = round(time.perf_counter() - t0, 3)
        out_bytes = sum(p.stat().st_size for p in out.rglob("*") if p.is_file())
        du = shutil.disk_usage(".")
        manifest = {
            "experiment_id": "etdd70_prompt8b",
            "git_commit_base": _get_git_commit(),
            "random_seed": self.ctx.random_seed,
            "prompt8a_status": "not_executed_pending",
            "elapsed_sec": elapsed_sec,
            "outputs_consumed_mb": round(out_bytes / (1024**2), 3),
            "remaining_free_disk_gb": round(du.free / (1024**3), 2),
            "n_baseline_variants": int(len(base_sum)),
            "n_task_ablation_rows": int(len(ab_sum)),
            "n_feature_reduction_rows": int(len(red_sum)),
            "n_sensitivity_rows": int(len(rob_sens)),
            "n_learning_curve_rows": int(len(rob_lc)),
            "n_calibration_rows": int(len(rob_cal)),
            "plots": {k: str(v) for k, v in plot_paths.items()},
        }
        with (out / "prompt8b_manifest.json").open("w", encoding="utf-8") as fh:
            json.dump(manifest, fh, indent=2)
        self.logger.info("Prompt 8B evaluation completed in %.2fs", elapsed_sec)
        return manifest

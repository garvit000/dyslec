"""ETDD70 nested CV training, hyperparameter optimisation, and model-selection runner."""

from __future__ import annotations

import json
import os
import platform
import shutil
import time
import warnings
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import joblib
import matplotlib
import numpy as np
import pandas as pd
import pyarrow
import scipy
import sklearn
import xgboost
import lightgbm

from dyslec.datasets import check_forbidden_features
from dyslec.experiments.metrics import (
    compute_binary_classification_metrics,
    get_inner_scoring_dict,
)
from dyslec.experiments.models import (
    build_model_spec,
    create_inner_search,
    get_retained_feature_names,
    get_score_definition,
)
from dyslec.experiments.plotting import (
    plot_e4_confusion_matrices,
    plot_e4_roc_and_pr_curves,
    plot_task_and_overfitting_summaries,
)
from dyslec.experiments.splits import ParticipantSplitManager, SplitFold
from dyslec.experiments.tracker import ExperimentTracker, _get_git_commit
from dyslec.logging_utils import setup_logger


@dataclass
class VerifiedCohort:
    """Verified ETDD70 labels and aligned feature matrices."""

    subject_ids: np.ndarray
    y: np.ndarray
    labels_df: pd.DataFrame
    feature_tables: dict[str, pd.DataFrame]
    feature_columns: dict[str, list[str]]
    qc_pupil_columns: list[str]


def collect_dependency_versions() -> dict[str, str]:
    """Record exact runtime Python and library versions for reproducibility."""
    return {
        "python": platform.python_version(),
        "platform": platform.platform(),
        "numpy": np.__version__,
        "pandas": pd.__version__,
        "scipy": scipy.__version__,
        "scikit_learn": sklearn.__version__,
        "xgboost": xgboost.__version__,
        "lightgbm": lightgbm.__version__,
        "matplotlib": matplotlib.__version__,
        "joblib": joblib.__version__,
        "pyarrow": pyarrow.__version__,
    }


def verify_etdd70_cohort(config: dict[str, Any]) -> VerifiedCohort:
    """Verify cohort counts, labels, participant alignment, and leakage-free feature tables."""
    cohort_cfg = config["cohort_assertions"]
    labels_path = Path(config["paths"]["labels_file"])
    qc_path = Path(config["paths"]["qc_pupil_file"])
    features_dir = Path(config["paths"]["features_dir"])

    labels_df = pd.read_parquet(labels_path).sort_values("subject_id").reset_index(drop=True)
    labels_df["subject_id"] = labels_df["subject_id"].astype(str)

    n_unique = int(labels_df["subject_id"].nunique())
    expected_n = int(cohort_cfg["expected_participants"])
    if len(labels_df) != expected_n or n_unique != expected_n:
        raise ValueError(f"Expected {expected_n} unique participants, got rows={len(labels_df)}, unique={n_unique}.")

    n_pos = int((labels_df["mapped_label"] == 1).sum())
    n_neg = int((labels_df["mapped_label"] == 0).sum())
    if n_pos != cohort_cfg["expected_positive_count"] or n_neg != cohort_cfg["expected_negative_count"]:
        raise ValueError(f"Unexpected class counts: pos={n_pos}, neg={n_neg}.")

    if not set(labels_df.loc[labels_df["mapped_label"] == 1, "original_label"]) == {"dyslexic"}:
        raise ValueError("Positive class mapped_label=1 must correspond strictly to 'dyslexic'.")
    if not set(labels_df.loc[labels_df["mapped_label"] == 0, "original_label"]) == {"non-dyslexic"}:
        raise ValueError("Negative class mapped_label=0 must correspond strictly to 'non-dyslexic'.")

    qc_df = pd.read_parquet(qc_path)
    qc_cols = [c for c in qc_df.columns if c != "subject_id"]

    subject_ids = labels_df["subject_id"].to_numpy()
    y = labels_df["mapped_label"].to_numpy(dtype=int)
    forbidden = list(cohort_cfg["forbidden_columns"])

    feature_tables: dict[str, pd.DataFrame] = {}
    feature_columns: dict[str, list[str]] = {}
    for fs_cfg in config["feature_sets"]:
        key = fs_cfg["key"]
        df = pd.read_parquet(features_dir / fs_cfg["file"]).sort_values("subject_id").reset_index(drop=True)
        df["subject_id"] = df["subject_id"].astype(str)
        if not np.array_equal(df["subject_id"].to_numpy(), subject_ids):
            raise ValueError(f"Subject ID alignment mismatch in feature table '{key}'.")

        pred_cols = [c for c in df.columns if c != "subject_id"]
        if len(pred_cols) != int(fs_cfg["expected_features"]):
            raise ValueError(
                f"Feature count mismatch in '{key}': expected {fs_cfg['expected_features']}, got {len(pred_cols)}."
            )

        hits = check_forbidden_features(pred_cols, forbidden)
        if hits:
            raise ValueError(f"Forbidden columns detected in '{key}': {hits}")

        qc_overlap = sorted(set(pred_cols) & set(qc_cols))
        if qc_overlap:
            raise ValueError(f"QC/pupil columns leaked into '{key}': {qc_overlap}")

        if df[pred_cols].isna().any().any():
            raise ValueError(f"Unexpected NaN values in '{key}'.")
        if np.isinf(df[pred_cols].to_numpy(dtype=float)).any():
            raise ValueError(f"Unexpected infinite values in '{key}'.")

        feature_tables[key] = df
        feature_columns[key] = pred_cols

    return VerifiedCohort(
        subject_ids=subject_ids,
        y=y,
        labels_df=labels_df,
        feature_tables=feature_tables,
        feature_columns=feature_columns,
        qc_pupil_columns=qc_cols,
    )


def verify_outer_splits_integrity(outer_folds: list[SplitFold], subject_ids: np.ndarray) -> None:
    """Assert strict participant isolation and complete non-overlapping outer test coverage."""
    seen_test: list[str] = []
    for fold in outer_folds:
        ParticipantSplitManager.verify_no_participant_overlap(
            fold.train_participants, fold.test_participants
        )
        seen_test.extend(fold.test_participants)
    if len(seen_test) != len(subject_ids) or set(seen_test) != set(map(str, subject_ids)):
        raise ValueError("Outer test folds do not partition all unique participants exactly once.")


def _extract_positive_scores(estimator: Any, X: np.ndarray) -> np.ndarray:
    if hasattr(estimator, "predict_proba"):
        proba = estimator.predict_proba(X)
        return np.asarray(proba[:, 1], dtype=float)
    if hasattr(estimator, "decision_function"):
        return np.asarray(estimator.decision_function(X), dtype=float)
    return np.asarray(estimator.predict(X), dtype=float)


def _format_params_json(params: dict[str, Any]) -> str:
    clean = {
        k: (None if v is None else (int(v) if isinstance(v, (np.integer,)) else float(v) if isinstance(v, (np.floating,)) else v))
        for k, v in params.items()
    }
    return json.dumps(clean, sort_keys=True)


class ETDD70TrainingRunner:
    """Executes Prompt 7A nested-CV experiments with checkpointing and leakage assertions."""

    def __init__(self, config: dict[str, Any], run_id: str | None = None) -> None:
        self.config = config
        self.seed = int(config.get("random_seed", 42))
        self.run_id = run_id or "etdd70_prompt7a_main"
        self.outputs_dir = Path(config["paths"]["outputs_dir"])
        self.tracker = ExperimentTracker(
            outputs_dir=self.outputs_dir,
            experiment_id=config["experiment_id"],
            dataset_id=config["dataset_id"],
            random_seed=self.seed,
            run_id=self.run_id,
        )
        self.run_dir = self.tracker.run_dir
        self.ckpt_dir = self.run_dir / "checkpoints"
        self.pipelines_dir = self.run_dir / "pipelines"
        self.plots_dir = self.run_dir / "plots"
        self.ckpt_dir.mkdir(parents=True, exist_ok=True)
        self.pipelines_dir.mkdir(parents=True, exist_ok=True)
        self.plots_dir.mkdir(parents=True, exist_ok=True)
        self.logger = setup_logger(
            "dyslec.experiments.etdd70",
            log_file=self.run_dir / "etdd70_training.log",
        )

    def _run_single_configuration(
        self,
        fs_cfg: dict[str, Any],
        model_name: str,
        cohort: VerifiedCohort,
        outer_folds: list[SplitFold],
    ) -> dict[str, Any]:
        """Run 5x3 nested CV for one (feature_set, model) pair with fold-level checkpointing."""
        fs_key = fs_cfg["key"]
        ckpt_path = self.ckpt_dir / f"{fs_key}__{model_name}.json"
        if self.config.get("resume", True) and ckpt_path.exists():
            with ckpt_path.open("r", encoding="utf-8") as fh:
                cached = json.load(fh)
            if cached.get("status") == "completed":
                self.logger.info("Resuming completed checkpoint: %s | %s", fs_key, model_name)
                return cached

        df = cohort.feature_tables[fs_key]
        feat_cols = cohort.feature_columns[fs_key]
        X_all = df[feat_cols].to_numpy(dtype=float)
        y_all = cohort.y
        groups_all = cohort.subject_ids

        cv_cfg = self.config["cross_validation"]
        split_mgr = ParticipantSplitManager(
            outer_folds=int(cv_cfg["outer_folds"]),
            inner_folds=int(cv_cfg["inner_folds"]),
            random_seed=int(cv_cfg["random_seed"]),
        )
        scoring = get_inner_scoring_dict()
        refit_metric = self.config["optimisation"]["primary_metric"]
        n_iter = int(self.config["optimisation"]["randomized_n_iter"])
        n_jobs = int(self.config.get("n_jobs_search", 2))
        score_def = get_score_definition(model_name)

        fold_rows: list[dict[str, Any]] = []
        search_rows: list[dict[str, Any]] = []
        oof_rows: list[dict[str, Any]] = []

        t_config_start = time.perf_counter()
        try:
            for fold in outer_folds:
                tr_idx, te_idx = fold.train_indices, fold.test_indices
                X_tr, y_tr, g_tr = X_all[tr_idx], y_all[tr_idx], groups_all[tr_idx]
                X_te, y_te, g_te = X_all[te_idx], y_all[te_idx], groups_all[te_idx]

                # Automated leakage assertions
                ParticipantSplitManager.verify_no_participant_overlap(g_tr, g_te)
                inner_folds = split_mgr.create_inner_splits(X_tr, y_tr, g_tr)
                inner_cv_indices: list[tuple[np.ndarray, np.ndarray]] = []
                for infold in inner_folds:
                    ParticipantSplitManager.verify_no_participant_overlap(
                        infold.train_participants, infold.test_participants
                    )
                    ParticipantSplitManager.verify_no_participant_overlap(
                        infold.train_participants, fold.test_participants
                    )
                    ParticipantSplitManager.verify_no_participant_overlap(
                        infold.test_participants, fold.test_participants
                    )
                    inner_cv_indices.append((infold.train_indices, infold.test_indices))

                t_search_start = time.perf_counter()
                search = create_inner_search(
                    model_name=model_name,
                    inner_cv_splits=inner_cv_indices,
                    scoring=scoring,
                    refit_metric=refit_metric,
                    random_seed=self.seed,
                    randomized_n_iter=n_iter,
                    n_jobs=n_jobs,
                )
                search.fit(X_tr, y_tr)
                search_sec = time.perf_counter() - t_search_start

                best_pipe = search.best_estimator_
                best_idx = int(search.best_index_)
                cv_res = search.cv_results_

                # Record all candidate search evaluations for this outer fold
                n_cand = len(cv_res["params"])
                for c_idx in range(n_cand):
                    search_rows.append(
                        {
                            "feature_set_key": fs_key,
                            "feature_set_role": fs_cfg["role"],
                            "model_name": model_name,
                            "outer_fold": fold.fold_index,
                            "candidate_index": c_idx,
                            "is_selected": c_idx == best_idx,
                            "params_json": _format_params_json(cv_res["params"][c_idx]),
                            "inner_mean_balanced_accuracy": float(cv_res["mean_test_balanced_accuracy"][c_idx]),
                            "inner_std_balanced_accuracy": float(cv_res["std_test_balanced_accuracy"][c_idx]),
                            "inner_mean_f1": float(cv_res["mean_test_f1"][c_idx]),
                            "inner_mean_roc_auc": float(cv_res["mean_test_roc_auc"][c_idx]),
                            "inner_mean_sensitivity": float(cv_res["mean_test_sensitivity"][c_idx]),
                            "inner_mean_specificity": float(cv_res["mean_test_specificity"][c_idx]),
                            "inner_train_mean_balanced_accuracy": float(cv_res["mean_train_balanced_accuracy"][c_idx]),
                        }
                    )

                # Evaluate best fitted pipeline on outer training and untouched outer test fold
                y_tr_pred = best_pipe.predict(X_tr)
                y_tr_score = _extract_positive_scores(best_pipe, X_tr)
                tr_metrics = compute_binary_classification_metrics(y_tr, y_tr_pred, y_tr_score)

                y_te_pred = best_pipe.predict(X_te)
                y_te_score = _extract_positive_scores(best_pipe, X_te)
                te_metrics = compute_binary_classification_metrics(y_te, y_te_pred, y_te_score)

                retained_names = get_retained_feature_names(best_pipe, feat_cols)
                pipe_path = self.pipelines_dir / fs_key / model_name / f"fold_{fold.fold_index}.joblib"
                pipe_path.parent.mkdir(parents=True, exist_ok=True)
                joblib.dump(best_pipe, pipe_path)

                fold_rows.append(
                    {
                        "experiment_type": "fixed_model_cv",
                        "feature_set_key": fs_key,
                        "feature_set_name": fs_cfg["name"],
                        "feature_set_role": fs_cfg["role"],
                        "model_name": model_name,
                        "outer_fold": fold.fold_index,
                        "n_train": int(len(tr_idx)),
                        "n_test": int(len(te_idx)),
                        "n_features_input": len(feat_cols),
                        "n_features_retained": len(retained_names),
                        "best_params_json": _format_params_json(search.best_params_),
                        "inner_cv_balanced_accuracy": float(cv_res["mean_test_balanced_accuracy"][best_idx]),
                        "inner_cv_roc_auc": float(cv_res["mean_test_roc_auc"][best_idx]),
                        "inner_cv_f1": float(cv_res["mean_test_f1"][best_idx]),
                        "train_balanced_accuracy": tr_metrics["balanced_accuracy"],
                        "train_roc_auc": tr_metrics["roc_auc"],
                        "search_runtime_sec": round(search_sec, 4),
                        "pipeline_path": str(pipe_path),
                        **{f"outer_{k}": v for k, v in te_metrics.items()},
                    }
                )

                for i in range(len(te_idx)):
                    oof_rows.append(
                        {
                            "feature_set_key": fs_key,
                            "feature_set_role": fs_cfg["role"],
                            "model_name": model_name,
                            "outer_fold": fold.fold_index,
                            "subject_id": str(g_te[i]),
                            "y_true": int(y_te[i]),
                            "y_pred": int(y_te_pred[i]),
                            "y_score": float(y_te_score[i]),
                            "score_definition": score_def,
                        }
                    )

            total_sec = round(time.perf_counter() - t_config_start, 4)
            payload = {
                "status": "completed",
                "feature_set_key": fs_key,
                "model_name": model_name,
                "total_runtime_sec": total_sec,
                "fold_rows": fold_rows,
                "search_rows": search_rows,
                "oof_rows": oof_rows,
            }
        except Exception as exc:
            total_sec = round(time.perf_counter() - t_config_start, 4)
            payload = {
                "status": "failed",
                "feature_set_key": fs_key,
                "model_name": model_name,
                "total_runtime_sec": total_sec,
                "error": str(exc),
                "fold_rows": fold_rows,
                "search_rows": search_rows,
                "oof_rows": oof_rows,
            }
        with ckpt_path.open("w", encoding="utf-8") as fh:
            json.dump(payload, fh, indent=2)
        return payload

    @staticmethod
    def _summarize_configuration(
        fold_df: pd.DataFrame,
        oof_df: pd.DataFrame,
        total_runtime_sec: float,
        experiment_type: str = "fixed_model_cv",
    ) -> dict[str, Any]:
        """Aggregate fold means, SDs, pooled OOF metrics, and overfitting gaps."""
        pooled = compute_binary_classification_metrics(
            oof_df["y_true"].to_numpy(),
            oof_df["y_pred"].to_numpy(),
            oof_df["y_score"].to_numpy(),
        )
        first = fold_df.iloc[0]
        train_bal_mean = float(fold_df["train_balanced_accuracy"].mean())
        inner_bal_mean = float(fold_df["inner_cv_balanced_accuracy"].mean())
        outer_bal_mean = float(fold_df["outer_balanced_accuracy"].mean())

        return {
            "experiment_type": experiment_type,
            "feature_set_key": first["feature_set_key"],
            "feature_set_name": first["feature_set_name"],
            "feature_set_role": first["feature_set_role"],
            "model_name": first["model_name"],
            "n_outer_folds": int(len(fold_df)),
            "n_oof_participants": int(len(oof_df)),
            "n_features_input": int(first["n_features_input"]),
            "n_features_retained_mean": round(float(fold_df["n_features_retained"].mean()), 2),
            "n_features_retained_min": int(fold_df["n_features_retained"].min()),
            "n_features_retained_max": int(fold_df["n_features_retained"].max()),
            "unique_hyperparam_configs": int(fold_df["best_params_json"].nunique()),
            "train_balanced_accuracy_mean": train_bal_mean,
            "inner_cv_balanced_accuracy_mean": inner_bal_mean,
            "outer_balanced_accuracy_mean": outer_bal_mean,
            "outer_balanced_accuracy_std": float(fold_df["outer_balanced_accuracy"].std(ddof=1)),
            "outer_accuracy_mean": float(fold_df["outer_accuracy"].mean()),
            "outer_accuracy_std": float(fold_df["outer_accuracy"].std(ddof=1)),
            "outer_precision_mean": float(fold_df["outer_precision"].mean()),
            "outer_precision_std": float(fold_df["outer_precision"].std(ddof=1)),
            "outer_recall_mean": float(fold_df["outer_recall"].mean()),
            "outer_sensitivity_mean": float(fold_df["outer_sensitivity"].mean()),
            "outer_sensitivity_std": float(fold_df["outer_sensitivity"].std(ddof=1)),
            "outer_specificity_mean": float(fold_df["outer_specificity"].mean()),
            "outer_specificity_std": float(fold_df["outer_specificity"].std(ddof=1)),
            "outer_f1_mean": float(fold_df["outer_f1"].mean()),
            "outer_f1_std": float(fold_df["outer_f1"].std(ddof=1)),
            "outer_roc_auc_mean": float(fold_df["outer_roc_auc"].mean()),
            "outer_roc_auc_std": float(fold_df["outer_roc_auc"].std(ddof=1)),
            "outer_pr_auc_mean": float(fold_df["outer_pr_auc"].mean()),
            "outer_pr_auc_std": float(fold_df["outer_pr_auc"].std(ddof=1)),
            "outer_mcc_mean": float(fold_df["outer_mcc"].mean()),
            "outer_mcc_std": float(fold_df["outer_mcc"].std(ddof=1)),
            **{f"pooled_oof_{k}": v for k, v in pooled.items()},
            "train_minus_inner_bal_acc_gap": train_bal_mean - inner_bal_mean,
            "train_minus_outer_bal_acc_gap": train_bal_mean - outer_bal_mean,
            "inner_minus_outer_bal_acc_gap": inner_bal_mean - outer_bal_mean,
            "search_runtime_sec_total": round(float(fold_df["search_runtime_sec"].sum()), 4),
            "total_runtime_sec": round(total_runtime_sec, 4),
        }

    def _run_e4_nested_model_selection(
        self,
        e4_fold_df: pd.DataFrame,
        e4_oof_df: pd.DataFrame,
        candidate_models: list[str],
    ) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, Any]]:
        """Select best model family + params strictly via inner CV in each E4 outer fold."""
        sub_folds = e4_fold_df[e4_fold_df["model_name"].isin(candidate_models)].copy()
        selected_fold_rows: list[dict[str, Any]] = []
        selected_oof_rows: list[dict[str, Any]] = []

        for fold_idx in sorted(sub_folds["outer_fold"].unique()):
            cand = sub_folds[sub_folds["outer_fold"] == fold_idx].sort_values(
                by=["inner_cv_balanced_accuracy", "inner_cv_roc_auc", "inner_cv_f1", "model_name"],
                ascending=[False, False, False, True],
            )
            winner = cand.iloc[0]
            win_model = str(winner["model_name"])
            row_dict = winner.to_dict()
            row_dict["experiment_type"] = "primary_nested_model_selection"
            row_dict["selected_model_family"] = win_model
            row_dict["model_name"] = "nested_model_selection"
            selected_fold_rows.append(row_dict)

            oof_slice = e4_oof_df[
                (e4_oof_df["outer_fold"] == fold_idx) & (e4_oof_df["model_name"] == win_model)
            ].copy()
            oof_slice["selected_model_family"] = win_model
            oof_slice["model_name"] = "nested_model_selection"
            selected_oof_rows.extend(oof_slice.to_dict(orient="records"))

        sel_fold_df = pd.DataFrame(selected_fold_rows)
        sel_oof_df = pd.DataFrame(selected_oof_rows)
        summary = self._summarize_configuration(
            fold_df=sel_fold_df,
            oof_df=sel_oof_df,
            total_runtime_sec=float(sel_fold_df["search_runtime_sec"].sum()),
            experiment_type="primary_nested_model_selection",
        )
        summary["selected_families_per_fold"] = "; ".join(
            f"F{int(r['outer_fold'])}:{r['selected_model_family']}"
            for _, r in sel_fold_df.sort_values("outer_fold").iterrows()
        )
        return sel_fold_df, sel_oof_df, summary

    def run(self) -> dict[str, Any]:
        """Execute all configured ETDD70 nested-CV experiments and export artifacts."""
        os.environ.setdefault("OMP_NUM_THREADS", "1")
        os.environ.setdefault("MKL_NUM_THREADS", "1")
        warnings.filterwarnings(
            "ignore",
            message="X does not have valid feature names, but LGBMClassifier was fitted with feature names",
            category=UserWarning,
        )

        t_run_start = time.perf_counter()
        self.tracker.save_config_snapshot(self.config)
        cohort = verify_etdd70_cohort(self.config)

        cv_cfg = self.config["cross_validation"]
        split_mgr = ParticipantSplitManager(
            outer_folds=int(cv_cfg["outer_folds"]),
            inner_folds=int(cv_cfg["inner_folds"]),
            random_seed=int(cv_cfg["random_seed"]),
        )
        primary_fs = next(fs for fs in self.config["feature_sets"] if fs["role"] == "primary")
        X_ref = cohort.feature_tables[primary_fs["key"]][cohort.feature_columns[primary_fs["key"]]].to_numpy(dtype=float)
        outer_folds = split_mgr.create_outer_splits(X_ref, cohort.y, cohort.subject_ids)
        verify_outer_splits_integrity(outer_folds, cohort.subject_ids)

        split_manifest_path = split_mgr.save_split_manifest(
            outer_folds, self.run_dir / "split_manifest.json", dataset_id=self.config["dataset_id"]
        )
        self.tracker.record_artifact("split_manifest", split_manifest_path)

        all_fold_rows: list[dict[str, Any]] = []
        all_search_rows: list[dict[str, Any]] = []
        all_oof_rows: list[dict[str, Any]] = []
        summary_rows: list[dict[str, Any]] = []
        runtime_rows: list[dict[str, Any]] = []
        n_completed = 0
        n_failed = 0
        benchmark_checked = False

        feature_sets = self.config["feature_sets"]
        models = self.config["models"]
        total_configs = len(feature_sets) * len(models)

        for fs_cfg in feature_sets:
            for model_name in models:
                res = self._run_single_configuration(fs_cfg, model_name, cohort, outer_folds)
                runtime_rows.append(
                    {
                        "feature_set_key": fs_cfg["key"],
                        "feature_set_role": fs_cfg["role"],
                        "model_name": model_name,
                        "status": res["status"],
                        "total_runtime_sec": res["total_runtime_sec"],
                    }
                )
                if res["status"] != "completed":
                    n_failed += 1
                    self.logger.error("Failed config %s | %s: %s", fs_cfg["key"], model_name, res.get("error"))
                    continue

                n_completed += 1
                f_df = pd.DataFrame(res["fold_rows"])
                o_df = pd.DataFrame(res["oof_rows"])
                all_fold_rows.extend(res["fold_rows"])
                all_search_rows.extend(res["search_rows"])
                all_oof_rows.extend(res["oof_rows"])
                summary_rows.append(
                    self._summarize_configuration(f_df, o_df, res["total_runtime_sec"])
                )

                # Runtime benchmark after first non-dummy model
                if not benchmark_checked and model_name != "dummy":
                    benchmark_checked = True
                    est_total_min = (res["total_runtime_sec"] * total_configs) / 60.0
                    self.logger.info(
                        "Runtime benchmark (%s | %s): %.2fs -> conservative upper bound for %d configs ~ %.2f min",
                        fs_cfg["key"],
                        model_name,
                        res["total_runtime_sec"],
                        total_configs,
                        est_total_min,
                    )
                    if est_total_min > float(self.config.get("max_estimated_runtime_minutes", 30.0)):
                        raise RuntimeError(
                            f"Estimated runtime {est_total_min:.1f} min exceeds local safety limit; consider Colab."
                        )

        fold_df = pd.DataFrame(all_fold_rows)
        search_df = pd.DataFrame(all_search_rows)
        oof_df = pd.DataFrame(all_oof_rows)
        summary_df = pd.DataFrame(summary_rows)

        # Primary nested model-selection procedure on prespecified E4
        ms_cfg = self.config["model_selection"]
        sel_fold_df = pd.DataFrame()
        sel_oof_df = pd.DataFrame()
        if ms_cfg.get("enabled", True):
            e4_key = ms_cfg["primary_feature_set_key"]
            e4_folds_df = fold_df[fold_df["feature_set_key"] == e4_key]
            e4_oof_df = oof_df[oof_df["feature_set_key"] == e4_key]
            sel_fold_df, sel_oof_df, sel_summary = self._run_e4_nested_model_selection(
                e4_folds_df, e4_oof_df, list(ms_cfg["candidate_models"])
            )
            summary_df = pd.concat([summary_df, pd.DataFrame([sel_summary])], ignore_index=True)

        # Export CSV artifacts
        fold_df.to_csv(self.run_dir / "fold_metrics.csv", index=False)
        search_df.to_csv(self.run_dir / "hyperparameter_search_results.csv", index=False)
        oof_df.to_csv(self.run_dir / "oof_predictions.csv", index=False)
        summary_df.to_csv(self.run_dir / "experiment_results.csv", index=False)
        pd.DataFrame(runtime_rows).to_csv(self.run_dir / "runtime_summary.csv", index=False)

        e4_comp = summary_df[summary_df["feature_set_key"] == "E4_combined_3task"].sort_values(
            "outer_balanced_accuracy_mean", ascending=False
        )
        e4_comp.to_csv(self.run_dir / "model_comparison_e4.csv", index=False)

        task_comp = summary_df[summary_df["experiment_type"] == "fixed_model_cv"].sort_values(
            ["feature_set_key", "outer_balanced_accuracy_mean"], ascending=[True, False]
        )
        task_comp.to_csv(self.run_dir / "task_comparison.csv", index=False)

        overfit_cols = [
            "experiment_type",
            "feature_set_key",
            "feature_set_role",
            "model_name",
            "n_features_input",
            "n_features_retained_mean",
            "n_features_retained_min",
            "n_features_retained_max",
            "unique_hyperparam_configs",
            "train_balanced_accuracy_mean",
            "inner_cv_balanced_accuracy_mean",
            "outer_balanced_accuracy_mean",
            "train_minus_inner_bal_acc_gap",
            "train_minus_outer_bal_acc_gap",
            "inner_minus_outer_bal_acc_gap",
        ]
        overfit_df = summary_df[overfit_cols].copy()
        overfit_df.to_csv(self.run_dir / "overfitting_assessment.csv", index=False)

        if not sel_fold_df.empty:
            sel_fold_df.to_csv(self.run_dir / "nested_model_selection_results.csv", index=False)
            sel_oof_df.to_csv(self.run_dir / "nested_model_selection_oof.csv", index=False)

        # Generate plots
        plot_e4_confusion_matrices(oof_df, sel_oof_df, self.plots_dir / "confusion_matrices_e4.png")
        plot_e4_roc_and_pr_curves(
            oof_df,
            sel_oof_df,
            self.plots_dir / "roc_curves_e4.png",
            self.plots_dir / "pr_curves_e4.png",
        )
        plot_task_and_overfitting_summaries(
            summary_df,
            overfit_df,
            self.plots_dir / "task_comparison.png",
            self.plots_dir / "overfitting_gaps_e4.png",
        )

        elapsed_total = round(time.perf_counter() - t_run_start, 3)
        du = shutil.disk_usage(".")
        manifest = {
            "experiment_id": self.config["experiment_id"],
            "run_id": self.run_id,
            "git_commit": _get_git_commit(),
            "random_seed": self.seed,
            "n_participants": int(len(cohort.subject_ids)),
            "class_counts": {"dyslexic": int((cohort.y == 1).sum()), "non_dyslexic": int((cohort.y == 0).sum())},
            "qc_pupil_features_excluded": cohort.qc_pupil_columns,
            "n_configurations_attempted": total_configs,
            "n_configurations_completed": n_completed,
            "n_configurations_failed": n_failed,
            "total_elapsed_sec": elapsed_total,
            "remaining_free_disk_gb": round(du.free / (1024**3), 2),
            "dependency_versions": collect_dependency_versions(),
        }
        repro_path = self.run_dir / "reproducibility_manifest.json"
        with repro_path.open("w", encoding="utf-8") as fh:
            json.dump(manifest, fh, indent=2)

        for name, p in [
            ("experiment_results", self.run_dir / "experiment_results.csv"),
            ("fold_metrics", self.run_dir / "fold_metrics.csv"),
            ("hyperparameter_search_results", self.run_dir / "hyperparameter_search_results.csv"),
            ("oof_predictions", self.run_dir / "oof_predictions.csv"),
            ("overfitting_assessment", self.run_dir / "overfitting_assessment.csv"),
            ("reproducibility_manifest", repro_path),
        ]:
            self.tracker.record_artifact(name, p)
        self.tracker.mark_completed()
        self.logger.info("Prompt 7A execution completed in %.2fs", elapsed_total)
        return manifest

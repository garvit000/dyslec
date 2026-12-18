"""Experiment D: Preprocessing sensitivity, learning curves, and probability calibration."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd
from sklearn.calibration import CalibratedClassifierCV
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_selection import VarianceThreshold
from sklearn.impute import KNNImputer, SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss
from sklearn.model_selection import GridSearchCV, StratifiedShuffleSplit
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import MinMaxScaler, RobustScaler, StandardScaler
from sklearn.svm import SVC

from dyslec.experiments.metrics import compute_binary_classification_metrics, get_inner_scoring_dict
from dyslec.experiments.models import CorrelationThresholdFilter
from dyslec.experiments.prompt8b.core import (
    Prompt8BContext,
    build_inner_cv_indices,
    evaluate_outer_cv_estimator,
    extract_scores,
)


def compute_ece(y_true: np.ndarray, y_prob: np.ndarray, n_bins: int = 5) -> float:
    """Compute Expected Calibration Error using uniform probability bins."""
    bins = np.linspace(0.0, 1.0, n_bins + 1)
    ece = 0.0
    n = len(y_true)
    for b in range(n_bins):
        lo, hi = bins[b], bins[b + 1]
        if b == n_bins - 1:
            mask = (y_prob >= lo) & (y_prob <= hi)
        else:
            mask = (y_prob >= lo) & (y_prob < hi)
        if not np.any(mask):
            continue
        acc_b = float(np.mean(y_true[mask]))
        conf_b = float(np.mean(y_prob[mask]))
        ece += (np.sum(mask) / n) * abs(acc_b - conf_b)
    return float(ece)


def _make_scaler(name: str):
    if name == "standard":
        return StandardScaler()
    if name == "robust":
        return RobustScaler()
    if name == "minmax":
        return MinMaxScaler()
    if name == "none":
        return "passthrough"
    raise ValueError(f"Unknown scaler: {name}")


def _make_imputer(name: str):
    if name == "median":
        return SimpleImputer(strategy="median")
    if name == "mean":
        return SimpleImputer(strategy="mean")
    if name == "knn":
        return KNNImputer(n_neighbors=5)
    raise ValueError(f"Unknown imputer: {name}")


def _run_ofat_logreg_or_svm(
    ctx: Prompt8BContext,
    X_all: np.ndarray,
    model_name: str,
    factor_name: str,
    factor_value: str,
    use_var_filter: bool = True,
    corr_threshold: float | None = 0.98,
    imputer_name: str = "median",
    scaler_name: str = "standard",
) -> dict[str, Any]:
    scoring = get_inner_scoring_dict()
    label = f"{factor_name}={factor_value}__{model_name}"

    def _fit(X_tr, y_tr, g_tr, te_parts, fold_idx):
        inner_cv = build_inner_cv_indices(ctx, X_tr, y_tr, g_tr, te_parts)
        steps: list[tuple[str, Any]] = [("imputer", _make_imputer(imputer_name))]
        if use_var_filter:
            steps.append(("var", VarianceThreshold(threshold=0.0)))
        steps.append(("corr", CorrelationThresholdFilter(threshold=corr_threshold)))
        steps.append(("scaler", _make_scaler(scaler_name)))
        if model_name == "logistic_regression":
            steps.append(("clf", LogisticRegression(solver="liblinear", max_iter=2000, random_state=ctx.random_seed)))
            grid = {"clf__C": [0.01, 0.05, 0.1, 0.5, 1.0, 5.0], "clf__penalty": ["l1", "l2"]}
        else:
            steps.append(("clf", SVC(probability=True, random_state=ctx.random_seed)))
            grid = [
                {"clf__kernel": ["linear"], "clf__C": [0.01, 0.05, 0.1, 0.5, 1.0, 5.0]},
                {"clf__kernel": ["rbf"], "clf__C": [0.1, 1.0, 5.0], "clf__gamma": ["scale", 0.01]},
            ]
        gs = GridSearchCV(Pipeline(steps), param_grid=grid, cv=inner_cv, scoring=scoring, refit="balanced_accuracy", n_jobs=1)
        gs.fit(X_tr, y_tr)
        return gs.best_estimator_, {
            "factor_name": factor_name,
            "factor_value": str(factor_value),
            "model_name": model_name,
            "inner_cv_balanced_accuracy": float(gs.cv_results_["mean_test_balanced_accuracy"][gs.best_index_]),
        }

    _, _, summary = evaluate_outer_cv_estimator(ctx, X_all, label, _fit)
    summary.update({"factor_name": factor_name, "factor_value": str(factor_value), "model_name": model_name})
    return summary


def run_experiment_d_robustness(
    ctx: Prompt8BContext,
    config: dict[str, Any],
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Run OFAT sensitivity checks, learning curves, and probability calibration analysis."""
    rob_cfg = config["robustness"]
    X_e4 = ctx.e4_df[ctx.e4_feature_cols].to_numpy(dtype=float)

    sensitivity_rows: list[dict[str, Any]] = []

    # 1. Correlation threshold sensitivity (OFAT; scaler=standard, imputer=median, var=True)
    for thr in rob_cfg["corr_thresholds"]:
        val_str = "none" if thr is None else f"{thr:.2f}"
        for m in ("logistic_regression", "svm"):
            sensitivity_rows.append(
                _run_ofat_logreg_or_svm(ctx, X_e4, m, "correlation_threshold", val_str, corr_threshold=thr)
            )

    # 2. VarianceThreshold sensitivity (enabled vs disabled, keeping corr=0.98)
    for use_var in (True, False):
        for m in ("logistic_regression", "svm"):
            sensitivity_rows.append(
                _run_ofat_logreg_or_svm(
                    ctx, X_e4, m, "variance_filter", "enabled" if use_var else "disabled", use_var_filter=use_var
                )
            )

    # 3. Scaling sensitivity
    for sc in rob_cfg["scalers"]:
        for m in ("logistic_regression", "svm"):
            sensitivity_rows.append(
                _run_ofat_logreg_or_svm(ctx, X_e4, m, "scaler", sc, scaler_name=sc)
            )

    # 4. Imputation sensitivity on actual E4 (0 NaNs) + 5% MCAR stress test
    for imp in rob_cfg["imputers"]:
        sensitivity_rows.append(
            _run_ofat_logreg_or_svm(ctx, X_e4, "logistic_regression", "imputer_actual_e4", imp, imputer_name=imp)
        )
    rng = np.random.default_rng(ctx.random_seed)
    X_mcar = X_e4.copy()
    mask_nan = rng.random(X_mcar.shape) < float(rob_cfg["mcar_stress_fraction"])
    X_mcar[mask_nan] = np.nan
    for imp in rob_cfg["imputers"]:
        sensitivity_rows.append(
            _run_ofat_logreg_or_svm(ctx, X_mcar, "logistic_regression", "imputer_5pct_mcar_stress", imp, imputer_name=imp)
        )

    # 5. Learning curves on participant-level training subsets inside each outer fold
    lc_rows: list[dict[str, Any]] = []
    for n_sub in rob_cfg["learning_curve_train_sizes"]:
        for model_name in ("logistic_regression", "random_forest"):
            tr_bals, te_bals, te_aucs = [], [], []
            for fold in ctx.outer_folds:
                X_tr_full, y_tr_full = X_e4[fold.train_indices], ctx.y[fold.train_indices]
                X_te, y_te = X_e4[fold.test_indices], ctx.y[fold.test_indices]
                if n_sub >= len(y_tr_full):
                    X_sub, y_sub = X_tr_full, y_tr_full
                else:
                    sss = StratifiedShuffleSplit(n_splits=1, train_size=int(n_sub), random_state=ctx.random_seed + fold.fold_index)
                    sub_idx, _ = next(sss.split(X_tr_full, y_tr_full))
                    X_sub, y_sub = X_tr_full[sub_idx], y_tr_full[sub_idx]

                if model_name == "logistic_regression":
                    pipe = Pipeline([
                        ("imputer", SimpleImputer(strategy="median")),
                        ("var", VarianceThreshold(threshold=0.0)),
                        ("corr", CorrelationThresholdFilter(threshold=0.98)),
                        ("scaler", StandardScaler()),
                        ("clf", LogisticRegression(C=0.1, penalty="l2", solver="liblinear", max_iter=2000, random_state=ctx.random_seed)),
                    ])
                else:
                    pipe = Pipeline([
                        ("imputer", SimpleImputer(strategy="median")),
                        ("var", VarianceThreshold(threshold=0.0)),
                        ("corr", CorrelationThresholdFilter(threshold=0.98)),
                        ("clf", RandomForestClassifier(n_estimators=100, max_depth=3, min_samples_leaf=4, random_state=ctx.random_seed, n_jobs=1)),
                    ])
                pipe.fit(X_sub, y_sub)
                tr_m = compute_binary_classification_metrics(y_sub, pipe.predict(X_sub), extract_scores(pipe, X_sub))
                te_m = compute_binary_classification_metrics(y_te, pipe.predict(X_te), extract_scores(pipe, X_te))
                tr_bals.append(tr_m["balanced_accuracy"])
                te_bals.append(te_m["balanced_accuracy"])
                te_aucs.append(te_m["roc_auc"])

            lc_rows.append(
                {
                    "model_name": model_name,
                    "n_train_participants": int(n_sub),
                    "train_bal_acc_mean": float(np.mean(tr_bals)),
                    "train_bal_acc_std": float(np.std(tr_bals, ddof=1)),
                    "outer_bal_acc_mean": float(np.mean(te_bals)),
                    "outer_bal_acc_std": float(np.std(te_bals, ddof=1)),
                    "outer_roc_auc_mean": float(np.mean(te_aucs)),
                    "outer_roc_auc_std": float(np.std(te_aucs, ddof=1)),
                }
            )

    # 6. Probability calibration on existing Prompt 7A E4 OOF + in-fold calibrated LogisticRegression
    p7a_oof = pd.read_csv(ctx.prompt7a_run_dir / "oof_predictions.csv")
    p7a_sel_oof = pd.read_csv(ctx.prompt7a_run_dir / "nested_model_selection_oof.csv")
    cal_rows: list[dict[str, Any]] = []
    cal_oof_curves: list[pd.DataFrame] = []

    e4_oof = p7a_oof[p7a_oof["feature_set_key"] == "E4_combined_3task"].copy()
    for m_name in ("logistic_regression", "svm", "random_forest", "xgboost", "lightgbm"):
        sub = e4_oof[e4_oof["model_name"] == m_name].sort_values("subject_id")
        y_t = sub["y_true"].to_numpy()
        y_p = sub["y_score"].to_numpy()
        cal_rows.append(
            {
                "source": "prompt7a_e4_uncalibrated",
                "model_name": m_name,
                "calibration_method": "none",
                "brier_score": float(brier_score_loss(y_t, y_p)),
                "ece_5bin": compute_ece(y_t, y_p, n_bins=5),
                "pooled_roc_auc": compute_binary_classification_metrics(y_t, sub["y_pred"].to_numpy(), y_p)["roc_auc"],
                "pooled_balanced_accuracy": compute_binary_classification_metrics(y_t, sub["y_pred"].to_numpy(), y_p)["balanced_accuracy"],
            }
        )
        cal_oof_curves.append(sub.assign(curve_label=m_name)[["subject_id", "y_true", "y_score", "curve_label"]])

    y_sel_t = p7a_sel_oof.sort_values("subject_id")["y_true"].to_numpy()
    y_sel_p = p7a_sel_oof.sort_values("subject_id")["y_score"].to_numpy()
    y_sel_pred = p7a_sel_oof.sort_values("subject_id")["y_pred"].to_numpy()
    cal_rows.append(
        {
            "source": "prompt7a_e4_uncalibrated",
            "model_name": "nested_model_selection",
            "calibration_method": "none",
            "brier_score": float(brier_score_loss(y_sel_t, y_sel_p)),
            "ece_5bin": compute_ece(y_sel_t, y_sel_p, n_bins=5),
            "pooled_roc_auc": compute_binary_classification_metrics(y_sel_t, y_sel_pred, y_sel_p)["roc_auc"],
            "pooled_balanced_accuracy": compute_binary_classification_metrics(y_sel_t, y_sel_pred, y_sel_p)["balanced_accuracy"],
        }
    )
    cal_oof_curves.append(
        p7a_sel_oof.assign(curve_label="nested_model_selection")[["subject_id", "y_true", "y_score", "curve_label"]]
    )

    # In-fold post-hoc calibration (sigmoid & isotonic) on E4 LogisticRegression (C=0.1, l2)
    for cal_method in ("sigmoid", "isotonic"):
        def _fit_cal(X_tr, y_tr, g_tr, te_parts, fold_idx, _cm=cal_method):
            base_pipe = Pipeline([
                ("imputer", SimpleImputer(strategy="median")),
                ("var", VarianceThreshold(threshold=0.0)),
                ("corr", CorrelationThresholdFilter(threshold=0.98)),
                ("scaler", StandardScaler()),
                ("clf", LogisticRegression(C=0.1, penalty="l2", solver="liblinear", max_iter=2000, random_state=ctx.random_seed)),
            ])
            cal = CalibratedClassifierCV(estimator=base_pipe, method=_cm, cv=3)
            cal.fit(X_tr, y_tr)
            return cal, {"calibration_method": _cm}

        _, cal_oof, cal_sum = evaluate_outer_cv_estimator(ctx, X_e4, f"logreg_cal_{cal_method}", _fit_cal)
        co_df = pd.DataFrame(cal_oof).sort_values("subject_id")
        cal_rows.append(
            {
                "source": "prompt8b_in_fold_calibrated",
                "model_name": f"logistic_regression_{cal_method}",
                "calibration_method": cal_method,
                "brier_score": float(brier_score_loss(co_df["y_true"], co_df["y_score"])),
                "ece_5bin": compute_ece(co_df["y_true"].to_numpy(), co_df["y_score"].to_numpy(), n_bins=5),
                "pooled_roc_auc": cal_sum["pooled_oof_roc_auc"],
                "pooled_balanced_accuracy": cal_sum["pooled_oof_balanced_accuracy"],
            }
        )
        cal_oof_curves.append(
            co_df.assign(curve_label=f"logreg_{cal_method}")[["subject_id", "y_true", "y_score", "curve_label"]]
        )

    # 7. Hyperparameter sensitivity summary directly from Prompt 7A inner-CV search logs
    hs = pd.read_csv(ctx.prompt7a_run_dir / "hyperparameter_search_results.csv")
    hs_e4 = hs[hs["feature_set_key"] == "E4_combined_3task"].copy()
    hp_summary = (
        hs_e4.groupby(["model_name", "params_json"], as_index=False)
        .agg(
            mean_inner_bal_acc=("inner_mean_balanced_accuracy", "mean"),
            std_inner_bal_acc=("inner_mean_balanced_accuracy", "std"),
            mean_inner_roc_auc=("inner_mean_roc_auc", "mean"),
            n_outer_folds_evaluated=("outer_fold", "count"),
            n_times_selected=("is_selected", "sum"),
        )
        .sort_values(["model_name", "mean_inner_bal_acc"], ascending=[True, False])
    )
    hp_summary.to_csv(ctx.outputs_dir / "e4_hyperparameter_sensitivity.csv", index=False)

    return (
        pd.DataFrame(sensitivity_rows),
        pd.DataFrame(lc_rows),
        pd.DataFrame(cal_rows),
        pd.concat(cal_oof_curves, ignore_index=True),
    )

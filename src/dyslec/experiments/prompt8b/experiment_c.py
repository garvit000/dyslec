"""Experiment C: Fold-local feature reduction and cross-fold stability analysis."""

from __future__ import annotations

from itertools import combinations
from typing import Any

import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_selection import VarianceThreshold, f_classif, mutual_info_classif
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GridSearchCV, RandomizedSearchCV
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

from dyslec.experiments.metrics import get_inner_scoring_dict
from dyslec.experiments.models import CorrelationThresholdFilter
from dyslec.experiments.prompt8b.core import (
    Prompt8BContext,
    build_inner_cv_indices,
    evaluate_outer_cv_estimator,
)


class InFoldTopKSelector(BaseEstimator, TransformerMixin):
    """Select top-K features strictly from training fold data without modifying values."""

    def __init__(self, method: str = "f_classif", k: int = 10, random_state: int = 42) -> None:
        self.method = method
        self.k = k
        self.random_state = random_state

    def fit(self, X: np.ndarray, y: np.ndarray) -> InFoldTopKSelector:
        arr = np.asarray(X, dtype=float)
        n_features = arr.shape[1]
        k_eff = min(int(self.k), n_features)

        if self.method == "f_classif":
            scores, _ = f_classif(arr, y)
            scores = np.nan_to_num(scores, nan=0.0)
        elif self.method == "mutual_info":
            scores = mutual_info_classif(arr, y, random_state=self.random_state)
            scores = np.nan_to_num(scores, nan=0.0)
        elif self.method == "l1_logreg":
            scaled = StandardScaler().fit_transform(arr)
            lr = LogisticRegression(
                penalty="l1",
                solver="liblinear",
                C=0.5,
                max_iter=2000,
                random_state=self.random_state,
            )
            lr.fit(scaled, y)
            scores = np.abs(lr.coef_[0])
        else:
            raise ValueError(f"Unknown feature selection method: {self.method}")

        top_idx = np.argsort(-scores, kind="mergesort")[:k_eff]
        mask = np.zeros(n_features, dtype=bool)
        mask[top_idx] = True
        self.support_mask_ = mask
        self.scores_ = scores
        return self

    def transform(self, X: np.ndarray) -> np.ndarray:
        return np.asarray(X, dtype=float)[:, self.support_mask_]

    def get_support(self) -> np.ndarray:
        return self.support_mask_


def compute_fold_stability_metrics(
    selected_sets: list[set[str]],
    total_features: int,
) -> dict[str, float]:
    """Compute mean pairwise Jaccard similarity and Kuncheva stability index."""
    if len(selected_sets) < 2:
        return {"mean_jaccard": 1.0, "kuncheva_index": 1.0}
    jaccards: list[float] = []
    kunchevas: list[float] = []
    for s1, s2 in combinations(selected_sets, 2):
        union_n = len(s1 | s2)
        inter_n = len(s1 & s2)
        jaccards.append(inter_n / union_n if union_n > 0 else 0.0)
        k1, k2 = len(s1), len(s2)
        if k1 == k2 and 0 < k1 < total_features:
            denom = k1 - (k1 * k1) / float(total_features)
            kunchevas.append((inter_n - (k1 * k1) / float(total_features)) / denom if denom != 0 else 0.0)
    return {
        "mean_jaccard": float(np.mean(jaccards)),
        "kuncheva_index": float(np.mean(kunchevas)) if kunchevas else float("nan"),
    }


def _build_reduced_search(
    model_name: str,
    method: str,
    k: int,
    inner_cv: list[tuple[np.ndarray, np.ndarray]],
    scoring: dict[str, Any],
    seed: int,
    n_iter: int,
):
    steps: list[tuple[str, Any]] = [
        ("imputer", SimpleImputer(strategy="median")),
        ("var", VarianceThreshold(threshold=0.0)),
        ("corr", CorrelationThresholdFilter(threshold=0.98)),
        ("sel", InFoldTopKSelector(method=method, k=k, random_state=seed)),
    ]
    if model_name in {"logistic_regression", "svm"}:
        steps.append(("scaler", StandardScaler()))

    if model_name == "logistic_regression":
        pipe = Pipeline(steps + [("clf", LogisticRegression(solver="liblinear", max_iter=2000, random_state=seed))])
        return GridSearchCV(
            pipe,
            param_grid={"clf__C": [0.01, 0.05, 0.1, 0.5, 1.0, 5.0], "clf__penalty": ["l1", "l2"]},
            cv=inner_cv,
            scoring=scoring,
            refit="balanced_accuracy",
            n_jobs=1,
        )
    if model_name == "svm":
        pipe = Pipeline(steps + [("clf", SVC(probability=True, random_state=seed))])
        return GridSearchCV(
            pipe,
            param_grid=[
                {"clf__kernel": ["linear"], "clf__C": [0.01, 0.05, 0.1, 0.5, 1.0, 5.0]},
                {"clf__kernel": ["rbf"], "clf__C": [0.1, 1.0, 5.0], "clf__gamma": ["scale", 0.01]},
            ],
            cv=inner_cv,
            scoring=scoring,
            refit="balanced_accuracy",
            n_jobs=1,
        )
    if model_name == "random_forest":
        pipe = Pipeline(steps + [("clf", RandomForestClassifier(random_state=seed, n_jobs=1))])
        return RandomizedSearchCV(
            pipe,
            param_distributions={
                "clf__n_estimators": [50, 100, 200],
                "clf__max_depth": [2, 3, 5, None],
                "clf__min_samples_leaf": [2, 4, 6],
                "clf__max_features": ["sqrt", 0.5],
            },
            n_iter=n_iter,
            random_state=seed,
            cv=inner_cv,
            scoring=scoring,
            refit="balanced_accuracy",
            n_jobs=1,
        )
    raise ValueError(f"Unsupported downstream model: {model_name}")


def _extract_selected_names(fitted_pipe: Pipeline, input_names: list[str]) -> list[str]:
    names = np.asarray(input_names, dtype=object)
    names = names[fitted_pipe.named_steps["var"].get_support()]
    names = names[fitted_pipe.named_steps["corr"].get_support()]
    names = names[fitted_pipe.named_steps["sel"].get_support()]
    return [str(n) for n in names]


def run_experiment_c_feature_reduction(
    ctx: Prompt8BContext,
    config: dict[str, Any],
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Run strictly in-fold feature reduction across K=[5,10,15,25], 3 selectors, 3 models."""
    fr_cfg = config["feature_reduction"]
    k_values = [int(k) for k in fr_cfg["k_values"]]
    methods = list(fr_cfg["selection_methods"])
    models = list(fr_cfg["downstream_models"])
    n_iter = int(fr_cfg["randomized_n_iter"])
    scoring = get_inner_scoring_dict()

    X_e4 = ctx.e4_df[ctx.e4_feature_cols].to_numpy(dtype=float)

    summary_rows: list[dict[str, Any]] = []
    fold_rows: list[dict[str, Any]] = []
    oof_rows: list[dict[str, Any]] = []
    stability_rows: list[dict[str, Any]] = []

    # Cache selected sets per (method, k) from the deterministic outer training folds
    recorded_stability: set[tuple[str, int]] = set()

    for method in methods:
        for k in k_values:
            for model_name in models:
                selected_sets_for_folds: list[set[str]] = []
                label = f"{method}__k{k}__{model_name}"

                def _fit_red(X_tr, y_tr, g_tr, te_parts, fold_idx, _m=model_name, _meth=method, _k=k):
                    inner_cv = build_inner_cv_indices(ctx, X_tr, y_tr, g_tr, te_parts)
                    search = _build_reduced_search(
                        _m, _meth, _k, inner_cv, scoring, ctx.random_seed, n_iter
                    )
                    search.fit(X_tr, y_tr)
                    best_pipe = search.best_estimator_
                    sel_names = _extract_selected_names(best_pipe, ctx.e4_feature_cols)
                    selected_sets_for_folds.append(set(sel_names))
                    return best_pipe, {
                        "selection_method": _meth,
                        "k_requested": _k,
                        "n_features_selected": len(sel_names),
                        "model_name": _m,
                        "inner_cv_balanced_accuracy": float(
                            search.cv_results_["mean_test_balanced_accuracy"][search.best_index_]
                        ),
                        "selected_features": ";".join(sel_names),
                    }

                f_rows, o_rows, summary = evaluate_outer_cv_estimator(ctx, X_e4, label, _fit_red)
                stab = compute_fold_stability_metrics(selected_sets_for_folds, len(ctx.e4_feature_cols))
                summary.update(
                    {
                        "selection_method": method,
                        "k_requested": k,
                        "model_name": model_name,
                        "mean_jaccard": stab["mean_jaccard"],
                        "kuncheva_index": stab["kuncheva_index"],
                    }
                )
                summary_rows.append(summary)
                fold_rows.extend(f_rows)
                oof_rows.extend(o_rows)

                if (method, k) not in recorded_stability:
                    recorded_stability.add((method, k))
                    freq: dict[str, int] = {}
                    for s in selected_sets_for_folds:
                        for fname in s:
                            freq[fname] = freq.get(fname, 0) + 1
                    for fname, cnt in sorted(freq.items(), key=lambda kv: (-kv[1], kv[0])):
                        stability_rows.append(
                            {
                                "selection_method": method,
                                "k_requested": k,
                                "feature_name": fname,
                                "folds_selected_out_of_5": cnt,
                                "selection_frequency": cnt / 5.0,
                                "mean_jaccard": stab["mean_jaccard"],
                                "kuncheva_index": stab["kuncheva_index"],
                            }
                        )

    return (
        pd.DataFrame(summary_rows),
        pd.DataFrame(fold_rows),
        pd.DataFrame(oof_rows),
        pd.DataFrame(stability_rows),
    )

"""Leakage-safe sklearn pipelines and conservative search spaces for ETDD70."""

from __future__ import annotations

from typing import Any

import numpy as np
from lightgbm import LGBMClassifier
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_selection import VarianceThreshold
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GridSearchCV, RandomizedSearchCV
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
from xgboost import XGBClassifier

SCALE_SENSITIVE_MODELS = {"logistic_regression", "svm"}
ALL_MODEL_NAMES = (
    "dummy",
    "logistic_regression",
    "svm",
    "random_forest",
    "xgboost",
    "lightgbm",
)


class CorrelationThresholdFilter(BaseEstimator, TransformerMixin):
    """Drop redundant features with |r| >= threshold, fitted strictly on training data."""

    def __init__(self, threshold: float | None = None) -> None:
        self.threshold = threshold

    def fit(self, X: np.ndarray, y: np.ndarray | None = None) -> CorrelationThresholdFilter:
        arr = np.asarray(X, dtype=float)
        n_features = arr.shape[1]
        if self.threshold is None or n_features <= 1:
            self.keep_mask_ = np.ones(n_features, dtype=bool)
            return self

        # Guard against zero-variance columns producing NaNs in corrcoef
        stds = np.std(arr, axis=0)
        corr = np.zeros((n_features, n_features), dtype=float)
        valid_idx = np.where(stds > 0)[0]
        if len(valid_idx) > 1:
            sub_corr = np.abs(np.corrcoef(arr[:, valid_idx], rowvar=False))
            sub_corr = np.nan_to_num(sub_corr, nan=0.0)
            corr[np.ix_(valid_idx, valid_idx)] = sub_corr

        keep = np.ones(n_features, dtype=bool)
        for i in range(n_features):
            if not keep[i]:
                continue
            for j in range(i + 1, n_features):
                if keep[j] and corr[i, j] >= self.threshold:
                    keep[j] = False
        self.keep_mask_ = keep
        return self

    def transform(self, X: np.ndarray) -> np.ndarray:
        arr = np.asarray(X, dtype=float)
        return arr[:, self.keep_mask_]

    def get_support(self) -> np.ndarray:
        return self.keep_mask_


def get_retained_feature_names(
    fitted_pipeline: Pipeline,
    input_feature_names: list[str],
) -> list[str]:
    """Return exact feature names retained after in-fold VarianceThreshold and correlation filtering."""
    names = np.asarray(input_feature_names, dtype=object)
    if "var" in fitted_pipeline.named_steps:
        names = names[fitted_pipeline.named_steps["var"].get_support()]
    if "corr" in fitted_pipeline.named_steps:
        names = names[fitted_pipeline.named_steps["corr"].get_support()]
    return [str(n) for n in names]


def get_score_definition(model_name: str) -> str:
    """Return precise definition of continuous prediction scores per model family."""
    if model_name == "svm":
        return "Platt-scaled P(dyslexic=1) fitted via 5-fold internal calibration inside outer training fold"
    return "Model predict_proba[:, 1] for positive class dyslexic=1"


def build_model_spec(
    model_name: str,
    random_seed: int = 42,
    randomized_n_iter: int = 24,
) -> dict[str, Any]:
    """Build leakage-safe sklearn Pipeline, search strategy, and conservative hyperparameter space."""
    if model_name not in ALL_MODEL_NAMES:
        raise ValueError(f"Unsupported model '{model_name}'. Expected one of {ALL_MODEL_NAMES}.")

    base_steps: list[tuple[str, Any]] = [
        ("imputer", SimpleImputer(strategy="median")),
        ("var", VarianceThreshold(threshold=0.0)),
    ]

    if model_name == "dummy":
        pipe = Pipeline(
            base_steps + [("clf", DummyClassifier(strategy="stratified", random_state=random_seed))]
        )
        return {
            "pipeline": pipe,
            "search_type": "grid",
            "param_space": {"clf__strategy": ["stratified"]},
            "n_candidates": 1,
        }

    base_steps.append(("corr", CorrelationThresholdFilter()))
    if model_name in SCALE_SENSITIVE_MODELS:
        base_steps.append(("scaler", StandardScaler()))

    if model_name == "logistic_regression":
        pipe = Pipeline(
            base_steps
            + [
                (
                    "clf",
                    LogisticRegression(
                        solver="liblinear",
                        max_iter=2000,
                        random_state=random_seed,
                    ),
                )
            ]
        )
        grid = {
            "corr__threshold": [None, 0.98],
            "clf__penalty": ["l1", "l2"],
            "clf__C": [0.01, 0.05, 0.1, 0.5, 1.0, 5.0],
        }
        return {"pipeline": pipe, "search_type": "grid", "param_space": grid, "n_candidates": 24}

    if model_name == "svm":
        pipe = Pipeline(
            base_steps + [("clf", SVC(probability=True, random_state=random_seed))]
        )
        grid = [
            {
                "corr__threshold": [None, 0.98],
                "clf__kernel": ["linear"],
                "clf__C": [0.01, 0.05, 0.1, 0.5, 1.0, 5.0],
            },
            {
                "corr__threshold": [None, 0.98],
                "clf__kernel": ["rbf"],
                "clf__C": [0.1, 1.0, 5.0],
                "clf__gamma": ["scale", 0.01],
            },
        ]
        return {"pipeline": pipe, "search_type": "grid", "param_space": grid, "n_candidates": 24}

    if model_name == "random_forest":
        pipe = Pipeline(
            base_steps
            + [("clf", RandomForestClassifier(random_state=random_seed, n_jobs=1))]
        )
        dist = {
            "corr__threshold": [None, 0.98],
            "clf__n_estimators": [50, 100, 200],
            "clf__max_depth": [2, 3, 5, None],
            "clf__min_samples_leaf": [2, 4, 6],
            "clf__max_features": ["sqrt", 0.3, 0.5],
        }
        return {
            "pipeline": pipe,
            "search_type": "randomized",
            "param_space": dist,
            "n_candidates": randomized_n_iter,
        }

    if model_name == "xgboost":
        pipe = Pipeline(
            base_steps
            + [
                (
                    "clf",
                    XGBClassifier(
                        random_state=random_seed,
                        eval_metric="logloss",
                        n_jobs=1,
                        verbosity=0,
                    ),
                )
            ]
        )
        dist = {
            "corr__threshold": [None, 0.98],
            "clf__n_estimators": [30, 60, 100],
            "clf__max_depth": [2, 3, 4],
            "clf__learning_rate": [0.03, 0.05, 0.1],
            "clf__min_child_weight": [2, 4, 6],
            "clf__subsample": [0.8, 1.0],
            "clf__colsample_bytree": [0.7, 1.0],
            "clf__reg_alpha": [0.0, 0.5, 1.0],
            "clf__reg_lambda": [1.0, 5.0],
        }
        return {
            "pipeline": pipe,
            "search_type": "randomized",
            "param_space": dist,
            "n_candidates": randomized_n_iter,
        }

    # lightgbm
    pipe = Pipeline(
        base_steps
        + [("clf", LGBMClassifier(random_state=random_seed, n_jobs=1, verbose=-1))]
    )
    dist = {
        "corr__threshold": [None, 0.98],
        "clf__num_leaves": [3, 5, 7, 15],
        "clf__max_depth": [2, 3, 4],
        "clf__min_child_samples": [5, 8, 12],
        "clf__learning_rate": [0.03, 0.05, 0.1],
        "clf__n_estimators": [30, 60, 100],
        "clf__reg_alpha": [0.0, 0.5, 1.0],
        "clf__reg_lambda": [1.0, 5.0],
    }
    return {
        "pipeline": pipe,
        "search_type": "randomized",
        "param_space": dist,
        "n_candidates": randomized_n_iter,
    }


def create_inner_search(
    model_name: str,
    inner_cv_splits: list[tuple[np.ndarray, np.ndarray]],
    scoring: dict[str, Any],
    refit_metric: str = "balanced_accuracy",
    random_seed: int = 42,
    randomized_n_iter: int = 24,
    n_jobs: int = 2,
) -> GridSearchCV | RandomizedSearchCV:
    """Instantiate a deterministic inner-CV hyperparameter search object."""
    spec = build_model_spec(
        model_name=model_name,
        random_seed=random_seed,
        randomized_n_iter=randomized_n_iter,
    )
    common_kwargs = {
        "estimator": spec["pipeline"],
        "cv": inner_cv_splits,
        "scoring": scoring,
        "refit": refit_metric,
        "return_train_score": True,
        "n_jobs": 1 if model_name == "dummy" else n_jobs,
        "error_score": np.nan,
    }
    if spec["search_type"] == "grid":
        return GridSearchCV(param_grid=spec["param_space"], **common_kwargs)
    return RandomizedSearchCV(
        param_distributions=spec["param_space"],
        n_iter=spec["n_candidates"],
        random_state=random_seed,
        **common_kwargs,
    )

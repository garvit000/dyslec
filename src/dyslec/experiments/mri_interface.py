"""Future MRI machine-learning interface with strict synthetic-data isolation and fold-local guards."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np
import pandas as pd
from sklearn.feature_selection import SelectKBest, f_classif
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

from dyslec.experiments.metrics import get_inner_scoring_dict
from dyslec.experiments.models import SCALE_SENSITIVE_MODELS, CorrelationThresholdFilter, build_model_spec
from dyslec.experiments.splits import ParticipantSplitManager
from dyslec.features.mri_schemas import (
    MRIModality,
    SYNTHETIC_PROVENANCE_TAG,
    get_metadata_columns,
    validate_mri_feature_table,
)
from dyslec.features.mri_structural import ETIVResidualizer


class SyntheticDataGuardError(ValueError):
    """Raised when research ML interfaces receive SYNTHETIC_TEST_ONLY data without test opt-in."""


@dataclass
class PreparedMRICohort:
    """Leakage-free feature matrix, labels, grouping IDs, and fold-local configuration."""

    modality: MRIModality
    X: np.ndarray
    y: np.ndarray
    groups: np.ndarray
    feature_names: list[str]
    etiv_col_index: int | None
    data_provenance: str


class MRIMLExperimentInterface:
    """Connects validated MRI feature tables to participant-grouped, leakage-safe ML pipelines."""

    def __init__(
        self,
        random_seed: int = 42,
        outer_folds: int = 5,
        inner_folds: int = 3,
        allow_synthetic_test_only: bool = False,
    ) -> None:
        self.random_seed = random_seed
        self.split_manager = ParticipantSplitManager(
            outer_folds=outer_folds,
            inner_folds=inner_folds,
            random_seed=random_seed,
        )
        self.allow_synthetic_test_only = allow_synthetic_test_only

    def prepare_cohort(
        self,
        feature_df: pd.DataFrame,
        label_df: pd.DataFrame,
        modality: MRIModality,
        eligible_only: bool = True,
    ) -> PreparedMRICohort:
        """Validate schema, enforce synthetic guard, align with separate labels, and drop metadata."""
        if "data_provenance" in feature_df.columns:
            provs = set(feature_df["data_provenance"].dropna().astype(str).tolist())
            if SYNTHETIC_PROVENANCE_TAG in provs and not self.allow_synthetic_test_only:
                raise SyntheticDataGuardError(
                    "Research ML training interface rejected SYNTHETIC_TEST_ONLY MRI data. "
                    "Use allow_synthetic_test_only=True strictly inside software unit tests."
                )

        val_res = validate_mri_feature_table(
            feature_df,
            modality=modality,
            label_df=label_df,
            allow_synthetic=self.allow_synthetic_test_only,
        )
        if not val_res.is_valid:
            raise ValueError(f"MRI cohort validation failed: {val_res.errors}")

        meta_cols = set(get_metadata_columns(modality))
        feature_names = sorted(c for c in feature_df.columns if c not in meta_cols)

        df = feature_df.copy()
        if eligible_only:
            elig_col = (
                "eligible_smri"
                if modality == "smri"
                else ("eligible_task_fmri" if modality == "task_fmri" else "eligible_combined_mri")
            )
            df = df[df[elig_col].astype(bool)].copy()

        merged = pd.merge(
            df[["subject_id", *feature_names]],
            label_df[["subject_id", "target_label"]],
            on="subject_id",
            how="inner",
        ).sort_values("subject_id").reset_index(drop=True)

        if merged.empty:
            raise ValueError("No eligible aligned participants remain for MRI ML interface.")

        X = merged[feature_names].to_numpy(dtype=float)
        y = merged["target_label"].to_numpy(dtype=int)
        groups = merged["subject_id"].astype(str).to_numpy()
        etiv_idx = feature_names.index("smri_etiv_mm3") if "smri_etiv_mm3" in feature_names else None

        return PreparedMRICohort(
            modality=modality,
            X=X,
            y=y,
            groups=groups,
            feature_names=feature_names,
            etiv_col_index=etiv_idx,
            data_provenance=val_res.provenances_present[0],
        )

    def build_fold_local_pipeline(
        self,
        model_name: str = "logistic_regression",
        etiv_col_index: int | None = None,
        select_k: int | None = 10,
        corr_threshold: float | None = 0.95,
    ) -> Pipeline:
        """Assemble leakage-safe pipeline (imputation, eTIV residualizer, filter, scaler, KBest, model)."""
        steps: list[tuple[str, Any]] = [
            ("imputer", SimpleImputer(strategy="median")),
        ]
        if etiv_col_index is not None:
            steps.append(("etiv", ETIVResidualizer(etiv_col_index=etiv_col_index, drop_etiv_after_adjust=True)))
        steps.append(("corr", CorrelationThresholdFilter(threshold=corr_threshold)))
        if model_name in SCALE_SENSITIVE_MODELS:
            steps.append(("scaler", StandardScaler()))
        if select_k is not None:
            steps.append(("select", SelectKBest(score_func=f_classif, k=select_k)))

        if model_name == "logistic_regression":
            steps.append(("clf", LogisticRegression(solver="liblinear", C=0.1, max_iter=2000, random_state=self.random_seed)))
        elif model_name == "svm":
            steps.append(("clf", SVC(kernel="linear", C=0.1, probability=True, random_state=self.random_seed)))
        else:
            spec = build_model_spec(model_name=model_name, random_seed=self.random_seed)
            steps.append(("clf", spec["pipeline"].named_steps["clf"]))
        return Pipeline(steps)

    def generate_cv_splits(self, cohort: PreparedMRICohort) -> dict[str, Any]:
        """Create deterministic outer/inner participant-grouped splits for future MRI execution."""
        if cohort.data_provenance == SYNTHETIC_PROVENANCE_TAG and not self.allow_synthetic_test_only:
            raise SyntheticDataGuardError("Cannot run CV splits on synthetic MRI fixtures in research mode.")
        outer = self.split_manager.create_outer_splits(cohort.X, cohort.y, cohort.groups)
        inner_per_outer = [
            self.split_manager.create_inner_splits(
                cohort.X[f.train_indices], cohort.y[f.train_indices], cohort.groups[f.train_indices]
            )
            for f in outer
        ]
        return {
            "primary_metric": "balanced_accuracy",
            "scoring_metrics": list(get_inner_scoring_dict().keys()),
            "outer_folds": outer,
            "inner_folds_by_outer": inner_per_outer,
        }

"""Strict participant-level feature table and label schemas for ds003126 MRI modalities."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal

import numpy as np
import pandas as pd

from dyslec.datasets.validator import check_forbidden_features

MRIModality = Literal["smri", "task_fmri", "combined"]

SYNTHETIC_PROVENANCE_TAG = "SYNTHETIC_TEST_ONLY"
REAL_PROVENANCE_TAG = "REAL_DS003126_FMRIPREP"

SMRI_METADATA_COLUMNS: tuple[str, ...] = (
    "subject_id",
    "data_provenance",
    "eligible_smri",
    "missing_feature_count",
    "qc_status",
)
FMRI_METADATA_COLUMNS: tuple[str, ...] = (
    "subject_id",
    "data_provenance",
    "eligible_task_fmri",
    "n_valid_runs",
    "mean_fd_mm",
    "missing_feature_count",
    "qc_status",
)
COMBINED_METADATA_COLUMNS: tuple[str, ...] = (
    "subject_id",
    "data_provenance",
    "eligible_smri",
    "eligible_task_fmri",
    "eligible_combined_mri",
    "n_valid_runs",
    "mean_fd_mm",
    "missing_feature_count",
    "qc_status",
)

FORBIDDEN_TARGET_OR_LEAKAGE_COLUMNS: tuple[str, ...] = (
    "group",
    "original_label",
    "label",
    "target",
    "target_label",
    "diagnosis",
    "dx",
    "dyslexic",
)

FEATURE_UNITS_BY_PREFIX: dict[str, str] = {
    "smri_ct_": "mm",
    "smri_area_": "mm2",
    "smri_subcort_": "mm3",
    "smri_gmprob_": "gm_probability",
    "smri_etiv_mm3": "mm3",
    "fmri_": "contrast_beta_or_z",
}


@dataclass
class MRISchemaValidationResult:
    """Structured outcome of validating an MRI feature table or combined cohort table."""

    is_valid: bool
    modality: MRIModality
    n_participants: int
    n_features: int
    provenances_present: list[str] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


def get_metadata_columns(modality: MRIModality) -> tuple[str, ...]:
    """Return canonical metadata columns required for a given MRI feature schema."""
    if modality == "smri":
        return SMRI_METADATA_COLUMNS
    if modality == "task_fmri":
        return FMRI_METADATA_COLUMNS
    if modality == "combined":
        return COMBINED_METADATA_COLUMNS
    raise ValueError(f"Unsupported MRI modality '{modality}'.")


def validate_label_table(label_df: pd.DataFrame) -> list[str]:
    """Validate separate diagnostic label table (subject_id, original_label, target_label)."""
    errors: list[str] = []
    req = {"subject_id", "original_label", "target_label"}
    missing = sorted(req - set(label_df.columns))
    if missing:
        errors.append(f"Label table missing required columns: {missing}")
        return errors
    if label_df["subject_id"].duplicated().any():
        errors.append("Label table contains duplicate participant IDs.")
    if label_df["target_label"].isna().any():
        errors.append("Label table contains null target labels.")
    return errors


def validate_mri_feature_table(
    df: pd.DataFrame,
    modality: MRIModality,
    expected_feature_cols: list[str] | None = None,
    label_df: pd.DataFrame | None = None,
    allow_synthetic: bool = False,
) -> MRISchemaValidationResult:
    """Validate MRI feature table schema, provenance isolation, uniqueness, and leakage safety."""
    errors: list[str] = []
    warnings: list[str] = []
    req_meta = list(get_metadata_columns(modality))

    if df.empty:
        errors.append(f"{modality} feature table is empty.")
        return MRISchemaValidationResult(False, modality, 0, 0, errors=errors)

    missing_meta = [col for col in req_meta if col not in df.columns]
    if missing_meta:
        errors.append(f"Missing required {modality} metadata columns: {missing_meta}")
        return MRISchemaValidationResult(False, modality, len(df), 0, errors=errors)

    provenances = sorted(df["data_provenance"].dropna().astype(str).unique().tolist())
    if not provenances:
        errors.append("Missing data_provenance values.")
    if len(provenances) > 1:
        errors.append(f"Mixed data provenances are forbidden in one table: {provenances}")
    if SYNTHETIC_PROVENANCE_TAG in provenances and not allow_synthetic:
        errors.append(
            "SYNTHETIC_TEST_ONLY data rejected by default. Pass allow_synthetic=True only inside explicit software tests."
        )

    if df["subject_id"].isna().any() or (df["subject_id"].astype(str).str.startswith("sub-") == False).any():
        errors.append("All subject_id entries must be non-null and start with 'sub-'.")
    if df["subject_id"].duplicated().any():
        dups = df.loc[df["subject_id"].duplicated(), "subject_id"].tolist()
        errors.append(f"Duplicate participant rows detected: {dups}")

    leak_cols = check_forbidden_features(df.columns, FORBIDDEN_TARGET_OR_LEAKAGE_COLUMNS)
    if leak_cols:
        errors.append(f"Target/diagnostic columns must be stored separately, not inside feature table: {leak_cols}")

    feature_cols = [c for c in df.columns if c not in req_meta]
    if not feature_cols:
        errors.append("No predictive MRI feature columns found.")

    if expected_feature_cols is not None:
        if feature_cols != list(expected_feature_cols):
            errors.append(
                "Feature column set or ordering does not match expected reproducible schema."
            )

    valid_prefixes = tuple(FEATURE_UNITS_BY_PREFIX.keys())
    bad_names = [c for c in feature_cols if not c.startswith(valid_prefixes)]
    if bad_names:
        errors.append(f"Feature columns violate documented MRI naming prefixes {valid_prefixes}: {bad_names[:5]}")

    if feature_cols:
        num_df = df[feature_cols].apply(pd.to_numeric, errors="coerce")
        inf_mask = np.isinf(num_df.to_numpy(dtype=float))
        if np.any(inf_mask):
            errors.append("Feature table contains +/-Inf values.")

        actual_missing = num_df.isna().sum(axis=1).astype(int)
        reported_missing = pd.to_numeric(df["missing_feature_count"], errors="coerce").fillna(-1).astype(int)
        if not actual_missing.equals(reported_missing):
            warnings.append("missing_feature_count does not match exact per-row NaN count in predictive columns.")

    if label_df is not None:
        lbl_errs = validate_label_table(label_df)
        errors.extend(lbl_errs)
        if not lbl_errs:
            unmatched = sorted(set(df["subject_id"]) - set(label_df["subject_id"]))
            if unmatched:
                errors.append(f"Participants missing from separate label table: {unmatched[:5]}")

    return MRISchemaValidationResult(
        is_valid=len(errors) == 0,
        modality=modality,
        n_participants=len(df),
        n_features=len(feature_cols),
        provenances_present=provenances,
        errors=errors,
        warnings=warnings,
    )


def combine_smri_and_fmri_tables(
    smri_df: pd.DataFrame,
    fmri_df: pd.DataFrame,
    allow_synthetic: bool = False,
) -> pd.DataFrame:
    """Join sMRI and task-fMRI feature tables strictly on genuinely overlapping eligible subjects."""
    res_s = validate_mri_feature_table(smri_df, "smri", allow_synthetic=allow_synthetic)
    res_f = validate_mri_feature_table(fmri_df, "task_fmri", allow_synthetic=allow_synthetic)
    if not res_s.is_valid:
        raise ValueError(f"Invalid sMRI table: {res_s.errors}")
    if not res_f.is_valid:
        raise ValueError(f"Invalid task-fMRI table: {res_f.errors}")
    if res_s.provenances_present != res_f.provenances_present:
        raise ValueError(
            f"Cannot merge tables with mismatched provenance: {res_s.provenances_present} vs {res_f.provenances_present}"
        )

    s_elig = smri_df[smri_df["eligible_smri"].astype(bool)].copy()
    f_elig = fmri_df[fmri_df["eligible_task_fmri"].astype(bool)].copy()

    s_feat_cols = sorted(c for c in smri_df.columns if c not in SMRI_METADATA_COLUMNS)
    f_feat_cols = sorted(c for c in fmri_df.columns if c not in FMRI_METADATA_COLUMNS)

    merged = pd.merge(
        s_elig[["subject_id", "data_provenance", "eligible_smri", "qc_status", *s_feat_cols]],
        f_elig[["subject_id", "eligible_task_fmri", "n_valid_runs", "mean_fd_mm", "qc_status", *f_feat_cols]],
        on="subject_id",
        how="inner",
        suffixes=("_smri", "_fmri"),
    ).sort_values("subject_id").reset_index(drop=True)

    merged["eligible_combined_mri"] = merged["eligible_smri"].astype(bool) & merged["eligible_task_fmri"].astype(bool)
    merged["qc_status"] = np.where(
        (merged["qc_status_smri"] == "pass") & (merged["qc_status_fmri"] == "pass"),
        "pass",
        "warning_or_fail",
    )
    all_feat_cols = [*s_feat_cols, *f_feat_cols]
    merged["missing_feature_count"] = merged[all_feat_cols].isna().sum(axis=1).astype(int)

    ordered_cols = [*COMBINED_METADATA_COLUMNS, *all_feat_cols]
    out_df = merged[ordered_cols].copy()
    res_c = validate_mri_feature_table(out_df, "combined", expected_feature_cols=all_feat_cols, allow_synthetic=allow_synthetic)
    if not res_c.is_valid:
        raise ValueError(f"Combined MRI schema check failed: {res_c.errors}")
    return out_df

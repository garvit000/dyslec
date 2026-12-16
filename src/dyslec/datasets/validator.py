"""Dataset integrity, participant-label, and leakage-prevention validation."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Iterable

import pandas as pd


@dataclass
class DatasetValidationResult:
    """Outcome of validating a participant-level or trial-level dataset table."""

    is_valid: bool
    n_rows: int
    n_participants: int
    class_counts: dict[str, int] = field(default_factory=dict)
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


def validate_participant_table(
    df: pd.DataFrame,
    participant_col: str,
    target_col: str,
    required_columns: Iterable[str] = (),
    require_unique_participants: bool = False,
) -> DatasetValidationResult:
    """Validate participant IDs, target labels, and basic data quality."""
    errors: list[str] = []
    warnings: list[str] = []

    needed = {participant_col, target_col, *required_columns}
    missing = sorted(col for col in needed if col not in df.columns)
    if missing:
        errors.append(f"Missing required columns: {missing}")
        return DatasetValidationResult(
            is_valid=False,
            n_rows=len(df),
            n_participants=0,
            errors=errors,
            warnings=warnings,
        )

    if df[participant_col].isna().any():
        n_null_ids = int(df[participant_col].isna().sum())
        errors.append(f"Found {n_null_ids} null values in participant column '{participant_col}'.")

    if df[target_col].isna().any():
        n_null_y = int(df[target_col].isna().sum())
        errors.append(f"Found {n_null_y} null values in target column '{target_col}'.")

    n_participants = int(df[participant_col].nunique(dropna=True))
    if require_unique_participants and n_participants != len(df):
        errors.append(
            f"Expected unique participants, but found {len(df)} rows for {n_participants} participants."
        )
    elif n_participants < len(df):
        warnings.append(
            f"Repeated measures detected: {len(df)} rows across {n_participants} participants. "
            "Participant-grouped splitting is mandatory."
        )

    # Check label consistency per participant
    if not df[participant_col].isna().any() and not df[target_col].isna().any():
        label_nunique = df.groupby(participant_col)[target_col].nunique()
        inconsistent = label_nunique[label_nunique > 1]
        if not inconsistent.empty:
            errors.append(
                f"Inconsistent target labels within participants: {list(inconsistent.index)}"
            )

    participant_labels = (
        df.dropna(subset=[participant_col, target_col])
        .drop_duplicates(subset=[participant_col])[target_col]
        .astype(str)
        .value_counts()
        .to_dict()
    )

    return DatasetValidationResult(
        is_valid=len(errors) == 0,
        n_rows=len(df),
        n_participants=n_participants,
        class_counts={str(k): int(v) for k, v in participant_labels.items()},
        errors=errors,
        warnings=warnings,
    )


def check_forbidden_features(
    feature_columns: Iterable[str],
    forbidden_columns: Iterable[str],
) -> list[str]:
    """Return any forbidden identifier or target-derived columns found in feature_columns."""
    forbidden_set = {col.lower() for col in forbidden_columns}
    return [col for col in feature_columns if col.lower() in forbidden_set]


def check_bids_structure(bids_dir: str | Path) -> DatasetValidationResult:
    """Validate basic BIDS directory layout (dataset_description.json, participants.tsv, sub-*)."""
    from pathlib import Path

    root = Path(bids_dir)
    errors: list[str] = []
    warnings: list[str] = []
    if not root.exists():
        return DatasetValidationResult(
            is_valid=False,
            n_rows=0,
            n_participants=0,
            errors=[f"BIDS directory does not exist: {root}"],
        )

    for required_file in ("dataset_description.json", "participants.tsv"):
        if not (root / required_file).exists():
            errors.append(f"Missing BIDS file: {required_file}")

    subject_dirs = sorted(p for p in root.iterdir() if p.is_dir() and p.name.startswith("sub-"))
    if not subject_dirs:
        errors.append("No 'sub-*' participant directories found.")

    if not (root / "derivatives").exists():
        warnings.append("No 'derivatives/' directory found at BIDS root.")

    return DatasetValidationResult(
        is_valid=len(errors) == 0,
        n_rows=len(subject_dirs),
        n_participants=len(subject_dirs),
        errors=errors,
        warnings=warnings,
    )


def check_modality_availability(
    manifest_df: pd.DataFrame,
    required_modalities: Iterable[str],
) -> pd.DataFrame:
    """Return per-participant availability matrix for required modalities."""
    req = list(required_modalities)
    if manifest_df.empty:
        return pd.DataFrame(columns=["subject_id", *req, "all_required_available"])

    avail = manifest_df[manifest_df["availability_status"] == "available"]
    pivot = (
        avail.assign(_present=True)
        .pivot_table(
            index="subject_id",
            columns="modality",
            values="_present",
            aggfunc="any",
            fill_value=False,
        )
        .reset_index()
    )
    for mod in req:
        if mod not in pivot.columns:
            pivot[mod] = False
    pivot["all_required_available"] = pivot[req].all(axis=1)
    return pivot[["subject_id", *req, "all_required_available"]]


TARAN_EXPECTED_NETWORKS = (
    "AUDITORY",
    "CO",
    "DAN",
    "FP",
    "SSM_hand",
    "VAN",
    "VISUAL",
)


def check_taran_connectivity_structure(taran_dir: str | Path) -> DatasetValidationResult:
    """Validate expected network connectivity files and behavioral data in Taran et al. (2024)."""
    from pathlib import Path

    root = Path(taran_dir)
    errors: list[str] = []
    warnings: list[str] = []
    if not root.exists():
        return DatasetValidationResult(
            is_valid=False,
            n_rows=0,
            n_participants=0,
            errors=[f"Taran dataset directory does not exist: {root}"],
        )

    found_files = 0
    for net in TARAN_EXPECTED_NETWORKS:
        for grp in ("control", "dyslexia"):
            fname = f"{net}_features_{grp}.txt"
            if not (root / fname).exists():
                errors.append(f"Missing within-network connectivity file: {fname}")
            else:
                found_files += 1

    for zname in ("DAN_CO_auditory_btw_ntw.zip", "visual_van_ssm_fp_btw_ntw.zip"):
        if not (root / zname).exists():
            warnings.append(f"Missing between-network archive: {zname}")
        else:
            found_files += 1

    if not (root / "behavioral_data_Sep24.sav").exists():
        warnings.append("Missing behavioral metadata file: behavioral_data_Sep24.sav")

    return DatasetValidationResult(
        is_valid=len(errors) == 0,
        n_rows=found_files,
        n_participants=0,
        errors=errors,
        warnings=warnings,
    )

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

"""Consistent participant manifest schema and modality availability helpers."""

from __future__ import annotations

from pathlib import Path
from typing import Literal

import pandas as pd
from pydantic import BaseModel, Field

MANIFEST_COLUMNS = [
    "dataset_id",
    "dataset_version",
    "subject_id",
    "original_label",
    "mapped_label",
    "age",
    "sex",
    "task_id",
    "modality",
    "recording_path",
    "availability_status",
    "quality_control_status",
    "inclusion_status",
    "exclusion_reason",
]


class ParticipantManifestRecord(BaseModel):
    """Single participant/recording entry in a dataset manifest."""

    dataset_id: str
    dataset_version: str
    subject_id: str
    original_label: str
    mapped_label: int | str
    age: float | None = None
    sex: str | None = None
    task_id: str | None = None
    modality: str
    recording_path: str | None = None
    availability_status: Literal["available", "missing", "pending_download"] = "pending_download"
    quality_control_status: Literal["pass", "fail", "pending"] = "pending"
    inclusion_status: Literal["included", "excluded", "pending", "exploratory_spd"] = "pending"
    exclusion_reason: str | None = Field(default=None)


def build_manifest_dataframe(records: list[ParticipantManifestRecord]) -> pd.DataFrame:
    """Convert validated ParticipantManifestRecord items into an ordered DataFrame."""
    if not records:
        return pd.DataFrame(columns=MANIFEST_COLUMNS)
    df = pd.DataFrame([r.model_dump() for r in records])
    return df[MANIFEST_COLUMNS]


def summarize_modality_availability(df: pd.DataFrame) -> pd.DataFrame:
    """Summarize participant counts by dataset, modality, and availability status."""
    if df.empty:
        return pd.DataFrame(
            columns=["dataset_id", "modality", "availability_status", "n_participants", "n_records"]
        )
    grouped = (
        df.groupby(["dataset_id", "modality", "availability_status"], dropna=False)
        .agg(n_participants=("subject_id", "nunique"), n_records=("subject_id", "count"))
        .reset_index()
    )
    return grouped


def save_manifest_csv(df: pd.DataFrame, output_path: str | Path) -> Path:
    """Persist a participant manifest DataFrame to CSV."""
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False)
    return path

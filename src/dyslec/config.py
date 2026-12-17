"""Configuration schemas and YAML loaders for Dyslec."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Literal

import yaml
from pydantic import BaseModel, Field, model_validator


class PathsConfig(BaseModel):
    raw_data_dir: str = "data/raw"
    processed_data_dir: str = "data/processed"
    outputs_dir: str = "outputs"


class LoggingConfig(BaseModel):
    level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"
    save_to_file: bool = True


class CrossValidationConfig(BaseModel):
    strategy: str = "nested_stratified_group_kfold"
    outer_folds: int = Field(default=5, ge=2)
    inner_folds: int = Field(default=3, ge=2)
    group_column: str = "subject_id"
    save_split_manifests: bool = True
    save_oof_predictions: bool = True


class EvaluationConfig(BaseModel):
    primary_metric: str = "roc_auc"
    secondary_metrics: list[str] = Field(default_factory=list)
    compute_confidence_intervals: bool = True
    compute_calibration: bool = True


class AugmentationConfig(BaseModel):
    enabled: bool = False
    method: str | None = None
    in_fold_only: bool = True

    @model_validator(mode="after")
    def _enforce_in_fold_augmentation(self) -> AugmentationConfig:
        if self.enabled and not self.in_fold_only:
            raise ValueError("Data augmentation must always have in_fold_only=True.")
        return self


class OptimisationConfig(BaseModel):
    search_method: Literal["randomized", "grid", "optuna"] = "randomized"
    max_trials_per_model: int = Field(default=25, ge=1, le=200)


class BaseConfig(BaseModel):
    project_name: str = "dyslec"
    random_seed: int = 42
    paths: PathsConfig = Field(default_factory=PathsConfig)
    logging: LoggingConfig = Field(default_factory=LoggingConfig)
    cross_validation: CrossValidationConfig = Field(default_factory=CrossValidationConfig)
    evaluation: EvaluationConfig = Field(default_factory=EvaluationConfig)
    augmentation: AugmentationConfig = Field(default_factory=AugmentationConfig)
    optimisation: OptimisationConfig = Field(default_factory=OptimisationConfig)


class DatasetConfig(BaseModel):
    dataset_id: str
    display_name: str
    cohort_type: Literal["child", "adult", "mixed"]
    modality: str
    source_url: str
    verification_status: Literal[
        "provisional_unverified",
        "verified",
        "blocked_pending_author_clarification",
    ] = "provisional_unverified"
    license: str = "pending_verification"
    version: str = "pending_verification"
    local_raw_dir: str
    local_processed_dir: str
    participant_id_column: str = "subject_id"
    target_column: str = "label"
    positive_class_label: str
    estimated_disk_gb: float = Field(default=0.0, ge=0.0)
    provisional_notes: str = ""


class ExperimentConfig(BaseModel):
    experiment_id: str
    description: str
    models: list[str] = Field(default_factory=list)
    primary_metric: str = "roc_auc"
    record_all_runs: bool = True
    augmentation: AugmentationConfig = Field(default_factory=AugmentationConfig)
    optimisation: OptimisationConfig = Field(default_factory=OptimisationConfig)
    extra: dict[str, Any] = Field(default_factory=dict)


class ExecutionEnvironmentConfig(BaseModel):
    environment_id: str
    platform: str
    raw_data_dir: str
    processed_data_dir: str
    manifests_dir: str
    outputs_dir: str
    temp_work_dir: str
    min_free_disk_gb: float = Field(default=15.0, ge=1.0)
    max_cpus: int = Field(default=4, ge=1)
    max_ram_gb: float = Field(default=12.0, ge=1.0)
    allow_cloud_upload: bool = False
    notes: str = ""


def _read_yaml(path: str | Path) -> dict[str, Any]:
    file_path = Path(path)
    if not file_path.exists():
        raise FileNotFoundError(f"Configuration file not found: {file_path}")
    with file_path.open("r", encoding="utf-8") as fh:
        data = yaml.safe_load(fh) or {}
    if not isinstance(data, dict):
        raise ValueError(f"Expected YAML mapping in {file_path}")
    return data


def load_base_config(path: str | Path = "configs/base.yaml") -> BaseConfig:
    """Load and validate the global base configuration."""
    return BaseConfig(**_read_yaml(path))


def load_dataset_config(path: str | Path) -> DatasetConfig:
    """Load and validate a dataset configuration file."""
    return DatasetConfig(**_read_yaml(path))


def load_experiment_config(path: str | Path) -> ExperimentConfig:
    """Load and validate an experiment configuration file."""
    raw = _read_yaml(path)
    known_keys = set(ExperimentConfig.model_fields.keys()) - {"extra"}
    extra = {k: v for k, v in raw.items() if k not in known_keys}
    core = {k: v for k, v in raw.items() if k in known_keys}
    core["extra"] = extra
    return ExperimentConfig(**core)


def load_environment_config(path: str | Path) -> ExecutionEnvironmentConfig:
    """Load and validate an execution environment configuration file."""
    return ExecutionEnvironmentConfig(**_read_yaml(path))


def load_yaml_dict(path: str | Path) -> dict[str, Any]:
    """Load an arbitrary YAML dictionary cleanly."""
    return _read_yaml(path)

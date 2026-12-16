"""Unit tests for Dyslec configuration schemas and YAML files."""

from pathlib import Path

import pytest

from dyslec.config import (
    AugmentationConfig,
    load_base_config,
    load_dataset_config,
    load_experiment_config,
)


def test_base_config_defaults_and_rules():
    cfg = load_base_config("configs/base.yaml")
    assert cfg.cross_validation.outer_folds == 5
    assert cfg.cross_validation.inner_folds == 3
    assert cfg.evaluation.primary_metric == "roc_auc"
    assert cfg.augmentation.enabled is False
    assert cfg.augmentation.in_fold_only is True
    assert cfg.optimisation.max_trials_per_model == 25


def test_augmentation_rejects_out_of_fold():
    with pytest.raises(ValueError, match="in_fold_only=True"):
        AugmentationConfig(enabled=True, method="smote", in_fold_only=False)


def test_all_dataset_configs_load_as_provisional():
    dataset_files = sorted(Path("configs/datasets").glob("*.yaml"))
    assert len(dataset_files) == 4
    expected_urls = {
        "etdd70": "https://zenodo.org/records/17513247",
        "ds003126": "https://openneuro.org/datasets/ds003126/versions/1.4.0",
        "figshare_risk": "https://doi.org/10.6084/m9.figshare.c.3521379",
        "ds005577": "https://openneuro.org/datasets/ds005577",
    }
    expected_status = {
        "etdd70": "verified",
        "ds003126": "verified",
        "figshare_risk": "provisional_unverified",
        "ds005577": "verified",
    }
    for path in dataset_files:
        ds = load_dataset_config(path)
        assert ds.verification_status == expected_status[ds.dataset_id]
        assert ds.source_url == expected_urls[ds.dataset_id]


def test_all_experiment_configs_load():
    exp_files = sorted(Path("configs/experiments").glob("*.yaml"))
    assert len(exp_files) == 4
    for path in exp_files:
        exp = load_experiment_config(path)
        assert exp.primary_metric == "roc_auc"
        assert exp.record_all_runs is True

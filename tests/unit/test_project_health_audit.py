"""Project-wide import, schema, config, and ETDD70 metric-reconciliation tests (Prompt 8C)."""

from __future__ import annotations

import importlib
import pkgutil
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from sklearn.metrics import roc_auc_score

import dyslec
from dyslec.config import (
    load_base_config,
    load_dataset_config,
    load_environment_config,
    load_experiment_config,
    load_yaml_dict,
)


def test_all_dyslec_submodules_import_cleanly():
    modules = sorted(m.name for m in pkgutil.walk_packages(dyslec.__path__, prefix="dyslec."))
    assert len(modules) >= 20
    for mod_name in modules:
        imported = importlib.import_module(mod_name)
        assert imported is not None


def test_all_environment_and_training_configs_valid():
    base = load_base_config("configs/base.yaml")
    assert base.random_seed == 42

    for p in sorted(Path("configs/datasets").glob("*.yaml")):
        ds = load_dataset_config(p)
        assert ds.dataset_id in {"ds003126", "etdd70", "taran_2024"}

    for p in sorted(Path("configs/environments").glob("*.yaml")):
        env = load_environment_config(p)
        assert env.allow_cloud_upload is False

    for p in sorted(Path("configs/experiments").glob("*.yaml")):
        exp = load_experiment_config(p)
        assert exp.record_all_runs is True

    for p in sorted(Path("configs/training").glob("*.yaml")):
        cfg = load_yaml_dict(p)
        assert cfg["dataset_id"] == "etdd70"
        assert cfg["random_seed"] == 42


def test_fold_mean_vs_pooled_roc_auc_reconciliation():
    # Demonstrates exact mathematical reason fold-mean and pooled ROC-AUC differ
    # when fold probability scales vary (e.g., Fold 4 L1 C=0.1 vs Folds 0-3).
    y_true = np.array([0, 0, 1, 1, 0, 0, 1, 1])
    # Fold 0 scores [0.05, 0.10, 0.90, 0.95] -> AUC = 1.0
    # Fold 1 scores [0.20, 0.45, 0.48, 0.65] -> AUC = 1.0 (compressed)
    # Wait: make Fold 0 control have 0.49 vs Fold 1 case 0.48 -> pooled < 1.0
    y_score = np.array([0.05, 0.49, 0.90, 0.95, 0.20, 0.30, 0.48, 0.65])
    auc_f0 = roc_auc_score(y_true[:4], y_score[:4])
    auc_f1 = roc_auc_score(y_true[4:], y_score[4:])
    fold_mean = 0.5 * (auc_f0 + auc_f1)
    pooled_auc = roc_auc_score(y_true, y_score)
    assert auc_f0 == pytest.approx(1.0)
    assert auc_f1 == pytest.approx(1.0)
    assert fold_mean == pytest.approx(1.0)
    assert pooled_auc < fold_mean


def test_existing_etdd70_artifacts_reconcile_when_present():
    p7a_dir = Path("outputs/experiments/etdd70_prompt7a/etdd70/etdd70_prompt7a_main")
    if not p7a_dir.exists():
        pytest.skip("Local Prompt 7A outputs directory not present.")

    res = pd.read_csv(p7a_dir / "experiment_results.csv")
    fm = pd.read_csv(p7a_dir / "fold_metrics.csv")
    oof = pd.read_csv(p7a_dir / "oof_predictions.csv")

    row = res[(res["feature_set_key"] == "E4_combined_3task") & (res["model_name"] == "logistic_regression")].iloc[0]
    e4_lr_f = fm[(fm["feature_set_key"] == "E4_combined_3task") & (fm["model_name"] == "logistic_regression")]
    e4_lr_o = oof[(oof["feature_set_key"] == "E4_combined_3task") & (oof["model_name"] == "logistic_regression")]

    assert len(e4_lr_f) == 5
    assert len(e4_lr_o) == 70
    assert e4_lr_o["subject_id"].nunique() == 70
    assert float(e4_lr_f["outer_roc_auc"].mean()) == pytest.approx(float(row["outer_roc_auc_mean"]), abs=1e-9)
    assert float(roc_auc_score(e4_lr_o["y_true"], e4_lr_o["y_score"])) == pytest.approx(float(row["pooled_oof_roc_auc"]), abs=1e-9)

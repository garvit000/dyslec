"""Lightweight environment verification helper for Google Colab / portable execution."""

from __future__ import annotations

import argparse
from pathlib import Path

from dyslec.config import load_base_config, load_environment_config
from dyslec.datasets import DatasetRegistry


def verify_colab_environment(
    env_config_path: str | Path = "configs/environments/colab.yaml",
    base_config_path: str | Path = "configs/base.yaml",
) -> dict:
    """Validate Colab configuration, data-upload guard, and registered datasets."""
    env_cfg = load_environment_config(env_config_path)
    base_cfg = load_base_config(base_config_path)
    registry = DatasetRegistry("configs/datasets")
    return {
        "environment_id": env_cfg.environment_id,
        "platform": env_cfg.platform,
        "allow_cloud_upload": env_cfg.allow_cloud_upload,
        "random_seed": base_cfg.random_seed,
        "outer_folds": base_cfg.cross_validation.outer_folds,
        "inner_folds": base_cfg.cross_validation.inner_folds,
        "registered_datasets": registry.list_ids(),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--env", default="configs/environments/colab.yaml")
    args = parser.parse_args()
    summary = verify_colab_environment(args.env)
    print(summary)


if __name__ == "__main__":
    main()

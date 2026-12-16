"""Dataset registry for tracking provisional and verified dataset metadata."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from dyslec.config import DatasetConfig, load_dataset_config


class DatasetRegistry:
    """Registry that loads dataset YAML manifests and tracks verification status."""

    def __init__(self, configs_dir: str | Path = "configs/datasets") -> None:
        self.configs_dir = Path(configs_dir)
        self._datasets: dict[str, DatasetConfig] = {}
        self.refresh()

    def refresh(self) -> None:
        """Reload all dataset YAML files from the configured directory."""
        self._datasets.clear()
        if not self.configs_dir.exists():
            return
        for yaml_path in sorted(self.configs_dir.glob("*.yaml")):
            cfg = load_dataset_config(yaml_path)
            self._datasets[cfg.dataset_id] = cfg

    def list_ids(self) -> list[str]:
        return sorted(self._datasets.keys())

    def get(self, dataset_id: str) -> DatasetConfig:
        if dataset_id not in self._datasets:
            raise KeyError(
                f"Unknown dataset_id '{dataset_id}'. Available: {self.list_ids()}"
            )
        return self._datasets[dataset_id]

    def summary_table(self) -> pd.DataFrame:
        """Return a summary DataFrame of registered datasets and verification status."""
        rows = [
            {
                "dataset_id": cfg.dataset_id,
                "cohort_type": cfg.cohort_type,
                "modality": cfg.modality,
                "verification_status": cfg.verification_status,
                "version": cfg.version,
                "license": cfg.license,
                "estimated_disk_gb": cfg.estimated_disk_gb,
                "source_url": cfg.source_url,
            }
            for cfg in self._datasets.values()
        ]
        return pd.DataFrame(rows)

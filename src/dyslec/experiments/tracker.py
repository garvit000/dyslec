"""Experiment run tracking and manifest validation."""

from __future__ import annotations

import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import yaml

REQUIRED_MANIFEST_KEYS = {
    "run_id",
    "experiment_id",
    "dataset_id",
    "status",
    "random_seed",
    "created_at_utc",
}


def _get_git_commit() -> str | None:
    try:
        res = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"],
            capture_output=True,
            text=True,
            check=True,
        )
        return res.stdout.strip()
    except Exception:
        return None


def validate_manifest(manifest_path: str | Path) -> dict[str, Any]:
    """Validate that an experiment manifest JSON contains all required fields."""
    path = Path(manifest_path)
    if not path.exists():
        raise FileNotFoundError(f"Manifest not found: {path}")
    with path.open("r", encoding="utf-8") as fh:
        data = json.load(fh)
    missing = sorted(REQUIRED_MANIFEST_KEYS - set(data.keys()))
    if missing:
        raise ValueError(f"Manifest {path} is missing required keys: {missing}")
    if data["status"] not in {"running", "completed", "failed"}:
        raise ValueError(f"Invalid manifest status: {data['status']}")
    return data


class ExperimentTracker:
    """Tracks experiment configurations, run statuses, and output artifacts."""

    def __init__(
        self,
        outputs_dir: str | Path,
        experiment_id: str,
        dataset_id: str,
        random_seed: int = 42,
        run_id: str | None = None,
    ) -> None:
        timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        self.run_id = run_id or f"{timestamp}_{experiment_id}_{dataset_id}"
        self.run_dir = Path(outputs_dir) / experiment_id / dataset_id / self.run_id
        self.run_dir.mkdir(parents=True, exist_ok=True)
        self.manifest_path = self.run_dir / "manifest.json"
        self._manifest: dict[str, Any] = {
            "run_id": self.run_id,
            "experiment_id": experiment_id,
            "dataset_id": dataset_id,
            "status": "running",
            "random_seed": random_seed,
            "git_commit": _get_git_commit(),
            "created_at_utc": datetime.now(timezone.utc).isoformat(),
            "finished_at_utc": None,
            "error": None,
            "artifacts": {},
        }
        self._write_manifest()

    def _write_manifest(self) -> None:
        with self.manifest_path.open("w", encoding="utf-8") as fh:
            json.dump(self._manifest, fh, indent=2)

    def save_config_snapshot(self, config_payload: dict[str, Any]) -> Path:
        """Save the exact resolved configuration dictionary for this run."""
        snapshot_path = self.run_dir / "config_snapshot.yaml"
        with snapshot_path.open("w", encoding="utf-8") as fh:
            yaml.safe_dump(config_payload, fh, sort_keys=False)
        self._manifest["artifacts"]["config_snapshot"] = str(snapshot_path)
        self._write_manifest()
        return snapshot_path

    def record_artifact(self, name: str, path: str | Path) -> None:
        """Register an output artifact path in the run manifest."""
        self._manifest["artifacts"][name] = str(path)
        self._write_manifest()

    def mark_completed(self) -> None:
        """Mark the experiment run as completed."""
        self._manifest["status"] = "completed"
        self._manifest["finished_at_utc"] = datetime.now(timezone.utc).isoformat()
        self._write_manifest()

    def mark_failed(self, error_message: str) -> None:
        """Record an unsuccessful experiment run without discarding its manifest."""
        self._manifest["status"] = "failed"
        self._manifest["error"] = error_message
        self._manifest["finished_at_utc"] = datetime.now(timezone.utc).isoformat()
        self._write_manifest()

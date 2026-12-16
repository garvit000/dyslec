"""Dataset download planning, checksum verification, and lightweight metadata fetching."""

from __future__ import annotations

import hashlib
from dataclasses import dataclass
from pathlib import Path

from dyslec.config import DatasetConfig


@dataclass
class DownloadPlan:
    """Structured acquisition plan for a registered dataset."""

    dataset_id: str
    source_url: str
    target_dir: Path
    recommended_command: str
    estimated_disk_gb: float
    verification_status: str


def verify_file_checksum(file_path: str | Path, expected_hash: str, algorithm: str = "md5") -> bool:
    """Verify a local file's cryptographic checksum (md5 or sha256)."""
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"File not found for checksum verification: {path}")
    h = hashlib.new(algorithm)
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest().lower() == expected_hash.strip().lower()


def build_download_plan(cfg: DatasetConfig) -> DownloadPlan:
    """Generate an official, non-destructive download command plan for a dataset."""
    target = Path(cfg.local_raw_dir)
    if cfg.dataset_id == "etdd70":
        cmd = f"zenodo_get 17513247 -o {target}"
    elif cfg.dataset_id == "figshare_risk":
        cmd = f"curl -L https://ndownloader.figshare.com/files/6861996 -o {target}/Recording_Data.zip"
    elif cfg.dataset_id == "ds003126":
        cmd = f"openneuro-py download --dataset ds003126 --tag {cfg.version} --target-dir {target}"
    elif cfg.dataset_id == "taran_2024":
        cmd = f"git clone {cfg.source_url} {target} && git -C {target} checkout 5e189f714d1409ce5c8a9f9c5f570b31adf58a9d"
    else:
        cmd = f"# Manual download from {cfg.source_url} into {target}"

    return DownloadPlan(
        dataset_id=cfg.dataset_id,
        source_url=cfg.source_url,
        target_dir=target,
        recommended_command=cmd,
        estimated_disk_gb=cfg.estimated_disk_gb,
        verification_status=cfg.verification_status,
    )

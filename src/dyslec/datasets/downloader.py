"""Dataset download planning, resumable downloads, checksum verification, and provenance."""

from __future__ import annotations

import hashlib
import time
import urllib.request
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


def compute_file_checksum(file_path: str | Path, algorithm: str = "sha256") -> str:
    """Compute cryptographic checksum (md5 or sha256) for a local file."""
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"File not found for checksum computation: {path}")
    h = hashlib.new(algorithm)
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest().lower()


def verify_file_checksum(file_path: str | Path, expected_hash: str, algorithm: str = "md5") -> bool:
    """Verify a local file's cryptographic checksum (md5 or sha256)."""
    return compute_file_checksum(file_path, algorithm=algorithm) == expected_hash.strip().lower()


def download_file_resumable(
    url: str,
    dest_path: str | Path,
    expected_size: int | None = None,
    expected_md5: str | None = None,
    max_retries: int = 4,
    chunk_size: int = 1024 * 1024,
) -> Path:
    """Download a file with HTTP Range resume, .part staging, retry, and optional checksum check."""
    dest = Path(dest_path)
    dest.parent.mkdir(parents=True, exist_ok=True)
    part = dest.with_suffix(dest.suffix + ".part")

    if dest.exists():
        size_ok = expected_size is None or dest.stat().st_size == expected_size
        hash_ok = expected_md5 is None or verify_file_checksum(dest, expected_md5, algorithm="md5")
        if size_ok and hash_ok:
            return dest
        dest.unlink()

    for attempt in range(1, max_retries + 1):
        try:
            if part.exists() and expected_size is not None:
                part_size = part.stat().st_size
                if part_size == expected_size:
                    if expected_md5 is None or verify_file_checksum(part, expected_md5, algorithm="md5"):
                        part.replace(dest)
                        return dest
                    part.unlink(missing_ok=True)
                elif part_size > expected_size:
                    part.unlink(missing_ok=True)

            existing = part.stat().st_size if part.exists() else 0
            headers = {"User-Agent": "dyslec-downloader/0.3"}
            if existing > 0:
                headers["Range"] = f"bytes={existing}-"

            req = urllib.request.Request(url, headers=headers)
            try:
                resp_ctx = urllib.request.urlopen(req, timeout=60)
            except urllib.error.HTTPError as http_err:
                if http_err.code == 416:
                    part.unlink(missing_ok=True)
                    raise
                raise
            with resp_ctx as resp:
                status = getattr(resp, "status", 200)
                mode = "ab" if (existing > 0 and status == 206) else "wb"
                if mode == "wb" and part.exists():
                    existing = 0
                with part.open(mode) as out_fh:
                    while True:
                        buf = resp.read(chunk_size)
                        if not buf:
                            break
                        out_fh.write(buf)

            if expected_size is not None and part.stat().st_size != expected_size:
                raise IOError(
                    f"Size mismatch for {dest.name}: got {part.stat().st_size}, expected {expected_size}"
                )
            if expected_md5 is not None and not verify_file_checksum(part, expected_md5, algorithm="md5"):
                part.unlink(missing_ok=True)
                raise IOError(f"MD5 mismatch for {dest.name}")

            part.replace(dest)
            return dest
        except Exception:
            if attempt == max_retries:
                raise
            time.sleep(min(2**attempt, 10))

    return dest


def build_download_plan(cfg: DatasetConfig) -> DownloadPlan:
    """Generate an official, non-destructive download command plan for a dataset."""
    target = Path(cfg.local_raw_dir)
    if cfg.dataset_id == "etdd70":
        cmd = f"zenodo_get 17513247 -o {target}"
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

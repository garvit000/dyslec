"""Safe storage monitoring, reserve enforcement, and guarded temporary cleanup."""

from __future__ import annotations

import json
import shutil
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path


@dataclass
class CleanupRecord:
    """Audit record for a single temporary directory cleanup action."""

    timestamp_utc: str
    target_path: str
    dry_run: bool
    validation_passed: bool
    deleted_files: int
    reclaimed_bytes: int
    status: str


class StorageSafetyError(RuntimeError):
    """Raised when a storage reserve or protected-path guard is violated."""


class StorageManager:
    """Monitors free disk space and performs strictly guarded temporary cleanup."""

    def __init__(
        self,
        protected_paths: list[str | Path],
        allowed_temp_dirs: list[str | Path],
        audit_log_path: str | Path = "outputs/storage_cleanup_audit.jsonl",
        min_free_reserve_gb: float = 15.0,
    ) -> None:
        self.protected_paths = [Path(p).resolve() for p in protected_paths]
        self.allowed_temp_dirs = [Path(p).resolve() for p in allowed_temp_dirs]
        self.audit_log_path = Path(audit_log_path)
        self.min_free_reserve_gb = min_free_reserve_gb

    def get_free_disk_gb(self, path: str | Path = ".") -> float:
        """Return available disk space in GiB for the volume containing path."""
        target = Path(path).resolve()
        while not target.exists() and target != target.parent:
            target = target.parent
        usage = shutil.disk_usage(target)
        return usage.free / (1024**3)

    def ensure_disk_reserve(self, path: str | Path = ".", required_gb: float | None = None) -> float:
        """Verify free disk space meets the configured reserve before starting work."""
        reserve = self.min_free_reserve_gb if required_gb is None else required_gb
        free_gb = self.get_free_disk_gb(path)
        if free_gb < reserve:
            raise StorageSafetyError(
                f"Available disk space {free_gb:.2f} GB is below minimum safe reserve {reserve:.2f} GB."
            )
        return free_gb

    def _is_protected(self, target: Path) -> bool:
        resolved = target.resolve()
        for prot in self.protected_paths:
            if resolved == prot or prot in resolved.parents or resolved in prot.parents:
                return True
        return False

    def _is_in_allowed_temp(self, target: Path) -> bool:
        resolved = target.resolve()
        for temp_root in self.allowed_temp_dirs:
            if resolved == temp_root or temp_root in resolved.parents:
                return True
        return False

    def _append_audit_log(self, rec: CleanupRecord) -> None:
        self.audit_log_path.parent.mkdir(parents=True, exist_ok=True)
        with self.audit_log_path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(rec.__dict__) + "\n")

    def clean_temp_dir(
        self,
        temp_dir: str | Path,
        validation_passed: bool,
        dry_run: bool = True,
        preserve_logs: bool = True,
    ) -> CleanupRecord:
        """Safely clean an explicitly allowed temporary directory after validation."""
        target = Path(temp_dir).resolve()
        now = datetime.now(timezone.utc).isoformat()

        if self._is_protected(target):
            raise StorageSafetyError(f"Refusing to clean protected path: {target}")
        if not self._is_in_allowed_temp(target):
            raise StorageSafetyError(
                f"Refusing to clean path outside allowed temp directories: {target}"
            )
        if not validation_passed:
            rec = CleanupRecord(
                timestamp_utc=now,
                target_path=str(target),
                dry_run=dry_run,
                validation_passed=False,
                deleted_files=0,
                reclaimed_bytes=0,
                status="skipped_validation_not_passed",
            )
            self._append_audit_log(rec)
            return rec

        if not target.exists():
            rec = CleanupRecord(
                timestamp_utc=now,
                target_path=str(target),
                dry_run=dry_run,
                validation_passed=True,
                deleted_files=0,
                reclaimed_bytes=0,
                status="noop_missing_dir",
            )
            self._append_audit_log(rec)
            return rec

        files = [p for p in target.rglob("*") if p.is_file()]
        if preserve_logs:
            files = [p for p in files if p.suffix.lower() not in {".log", ".jsonl"}]

        reclaimed = sum(p.stat().st_size for p in files)
        count = len(files)

        if not dry_run:
            for fpath in files:
                fpath.unlink()
            for dpath in sorted((p for p in target.rglob("*") if p.is_dir()), reverse=True):
                if not any(dpath.iterdir()):
                    dpath.rmdir()

        rec = CleanupRecord(
            timestamp_utc=now,
            target_path=str(target),
            dry_run=dry_run,
            validation_passed=True,
            deleted_files=count,
            reclaimed_bytes=reclaimed,
            status="dry_run" if dry_run else "cleaned",
        )
        self._append_audit_log(rec)
        return rec

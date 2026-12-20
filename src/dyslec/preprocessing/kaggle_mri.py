"""Kaggle-first zero-budget MRI runtime diagnostics, storage guards, and resumable batch recovery."""

from __future__ import annotations

import json
import os
import platform
import shutil
import urllib.request
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

from dyslec.preprocessing.colab_mri import (
    _detect_total_ram_gb,
    _disk_stats_gb,
    _installed_package_versions,
    check_container_runtime_feasibility,
)
from dyslec.preprocessing.fmriprep_runner import verify_fmriprep_subject_outputs


def build_kaggle_workspace_paths(
    working_root: str | Path = "/kaggle/working/dyslec",
    tmp_root: str | Path = "/kaggle/tmp/dyslec",
    repo_root: str | Path = ".",
) -> dict[str, Path]:
    """Separate persistent Kaggle outputs (/kaggle/working, 20 GB limit) from ephemeral scratch (/kaggle/tmp)."""
    work_out = Path(working_root)
    tmp = Path(tmp_root)
    return {
        "repo_root": Path(repo_root),
        "working_root": work_out,
        "tmp_root": tmp,
        "raw_bids_dir": tmp / "raw" / "ds003126",
        "temp_work_dir": tmp / "work",
        "templateflow_dir": tmp / "templateflow",
        "derivatives_dir": work_out / "processed" / "ds003126" / "fmriprep",
        "manifests_dir": work_out / "manifests",
        "qc_dir": work_out / "qc",
        "logs_dir": work_out / "logs",
        "features_dir": work_out / "features",
        "batch_state_path": work_out / "manifests" / "batch_recovery_state.json",
    }


def _probe_url(url: str, timeout: int = 8) -> bool:
    try:
        req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "dyslec-kaggle-diag/1.0"})
        with urllib.request.urlopen(req, timeout=timeout):
            return True
    except Exception:
        return False


def run_kaggle_runtime_diagnostics(
    working_dir: str | Path = "/kaggle/working",
    tmp_dir: str | Path = "/kaggle/tmp",
    repo_root: str | Path = ".",
    check_network: bool = False,
) -> dict[str, Any]:
    """Inspect active Kaggle or local runtime resources, network endpoints, packages, and containers."""
    in_kaggle = "KAGGLE_KERNEL_RUN_TYPE" in os.environ or Path("/kaggle").exists()
    active_working = Path(working_dir) if Path(working_dir).exists() else Path(repo_root)
    active_tmp = Path(tmp_dir) if Path(tmp_dir).exists() else Path(repo_root)

    working_stats = _disk_stats_gb(active_working)
    tmp_stats = _disk_stats_gb(active_tmp)

    pkgs = _installed_package_versions(
        ("nibabel", "nilearn", "pybids", "dipy", "nipype", "datalad", "pandas", "numpy", "scipy", "scikit-learn")
    )
    container_gate = check_container_runtime_feasibility("24.1.1", scratch_dir=active_tmp)
    fmriprep_cli = shutil.which("fmriprep")

    net_status = None
    if check_network:
        net_status = {
            "openneuro_reachable": _probe_url("https://openneuro.org"),
            "github_reachable": _probe_url("https://github.com"),
        }

    return {
        "in_kaggle_runtime": in_kaggle,
        "kaggle_kernel_run_type": os.environ.get("KAGGLE_KERNEL_RUN_TYPE"),
        "os_platform": platform.platform(),
        "python_version": platform.python_version(),
        "cpu_count": os.cpu_count(),
        "ram_total_gb": _detect_total_ram_gb(),
        "working_path_inspected": str(active_working),
        "working_free_disk_gb": working_stats[0] if working_stats else None,
        "working_total_disk_gb": working_stats[1] if working_stats else None,
        "tmp_path_inspected": str(active_tmp),
        "tmp_free_disk_gb": tmp_stats[0] if tmp_stats else None,
        "tmp_total_disk_gb": tmp_stats[1] if tmp_stats else None,
        "fmriprep_cli_path": fmriprep_cli,
        "container_gate": container_gate,
        "network_checks": net_status,
        "packages": pkgs,
        "note": "No Google Drive required; raw data belongs in /kaggle/tmp and validated outputs <=20 GB in /kaggle/working.",
    }


def assess_kaggle_storage_budget(
    tmp_free_gb: float,
    working_free_gb: float,
    n_subjects_in_batch: int = 1,
    include_raw_download: bool = True,
    require_container_image: bool = True,
    fs_no_reconall: bool = False,
    kaggle_working_output_cap_gb: float = 20.0,
) -> dict[str, Any]:
    """Check ephemeral /kaggle/tmp scratch and persistent /kaggle/working (<=20 GB output cap)."""
    raw_gb = 4.0 if include_raw_download else 0.0
    tf_gb = 2.5
    container_gb = 15.0 if require_container_image else 0.0
    # Processing sequentially cleans work/ between subjects -> peak scratch bounded by 1-2 active subjects
    scratch_gb = 20.0 if not fs_no_reconall else 10.0
    tmp_required = raw_gb + tf_gb + container_gb + scratch_gb

    per_subj_deriv_gb = 0.35 if not fs_no_reconall else 0.18
    estimated_deriv_gb = round(max(0.5, n_subjects_in_batch * per_subj_deriv_gb), 2)
    logs_and_features_gb = 0.5
    working_required = estimated_deriv_gb + logs_and_features_gb

    tmp_ok = tmp_free_gb >= tmp_required
    working_ok = working_free_gb >= working_required and working_required <= kaggle_working_output_cap_gb

    reasons: list[str] = []
    if not tmp_ok:
        reasons.append(f"Ephemeral /kaggle/tmp free ({tmp_free_gb:.2f} GB) < required ({tmp_required:.2f} GB).")
    if working_required > kaggle_working_output_cap_gb:
        reasons.append(
            f"Projected persistent outputs ({working_required:.2f} GB) exceed Kaggle {kaggle_working_output_cap_gb:.1f} GB /kaggle/working cap; split into chunked batches."
        )
    elif working_free_gb < working_required:
        reasons.append(f"Persistent /kaggle/working free ({working_free_gb:.2f} GB) < required ({working_required:.2f} GB).")

    return {
        "tmp_free_gb": round(tmp_free_gb, 2),
        "tmp_required_gb": round(tmp_required, 2),
        "working_free_gb": round(working_free_gb, 2),
        "working_required_gb": round(working_required, 2),
        "kaggle_output_cap_gb": kaggle_working_output_cap_gb,
        "tmp_sufficient": tmp_ok,
        "working_sufficient": working_ok,
        "overall_sufficient": bool(tmp_ok and working_ok),
        "blocking_reasons": reasons,
    }


def verify_openneuro_confirmation_gate(
    confirm_download: bool,
    free_tmp_gb: float,
    required_gb: float = 5.0,
) -> None:
    """Block unapproved or under-provisioned OpenNeuro ds003126 downloads."""
    if not confirm_download:
        raise PermissionError(
            "OpenNeuro ds003126 download refused because CONFIRM_OPENNEURO_DOWNLOAD is False."
        )
    if free_tmp_gb < required_gb:
        raise OSError(
            f"Insufficient /kaggle/tmp space ({free_tmp_gb:.2f} GB < {required_gb:.2f} GB) for ds003126 acquisition."
        )


@dataclass
class BatchSubjectRecord:
    """Checkpoint record tracking participant & run-level state across interrupted sessions."""

    subject_id: str
    status: str = "pending"  # pending | running | completed | failed | ineligible_excluded
    runs_valid: list[str] = field(default_factory=list)
    runs_excluded: list[str] = field(default_factory=list)
    attempts: int = 0
    started_utc: str | None = None
    finished_utc: str | None = None
    error: str | None = None


class ResumableCohortBatchManager:
    """Deterministic checkpoint, integrity re-verification, and batch slicing manager."""

    def __init__(self, state_path: str | Path, derivatives_dir: str | Path) -> None:
        self.state_path = Path(state_path)
        self.derivatives_dir = Path(derivatives_dir)
        self.records: dict[str, BatchSubjectRecord] = {}
        self.load()

    def load(self) -> None:
        if not self.state_path.exists():
            return
        raw = json.loads(self.state_path.read_text(encoding="utf-8"))
        self.records = {sid: BatchSubjectRecord(**payload) for sid, payload in raw.items()}

    def save(self) -> Path:
        self.state_path.parent.mkdir(parents=True, exist_ok=True)
        payload = {sid: asdict(rec) for sid, rec in sorted(self.records.items())}
        self.state_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        return self.state_path

    def initialize_subjects(self, subject_runs: dict[str, dict[str, list[str]]]) -> None:
        """Register eligible cohort subjects without overwriting already-completed valid states."""
        for sid in sorted(subject_runs):
            if sid in self.records and self.records[sid].status == "completed":
                continue
            info = subject_runs[sid]
            valid = list(info.get("runs_valid", []))
            excl = list(info.get("runs_excluded", []))
            if sid not in self.records:
                self.records[sid] = BatchSubjectRecord(
                    subject_id=sid,
                    status="pending",
                    runs_valid=valid,
                    runs_excluded=excl,
                )
        self.save()

    def verify_completed_integrity(self) -> list[str]:
        """Re-check completed subjects on disk; downgrade corrupted/missing entries back to pending."""
        downgraded: list[str] = []
        for sid, rec in self.records.items():
            if rec.status == "completed" and not verify_fmriprep_subject_outputs(self.derivatives_dir, sid):
                rec.status = "pending"
                rec.error = "Integrity check on resume detected missing/incomplete derivative outputs."
                downgraded.append(sid)
        if downgraded:
            self.save()
        return downgraded

    def select_next_batch(self, batch_size: int = 5, retry_failed: bool = False) -> list[str]:
        """Return next deterministic slice of pending (and optionally failed) subjects."""
        self.verify_completed_integrity()
        eligible_statuses = {"pending", "failed"} if retry_failed else {"pending"}
        candidates = [
            sid
            for sid in sorted(self.records)
            if self.records[sid].status in eligible_statuses
        ]
        return candidates[:batch_size]

    def process_subject(
        self,
        subject_id: str,
        worker_fn: Callable[[str], bool],
    ) -> str:
        """Execute worker_fn safely; never overwrites verified completed subject."""
        self.verify_completed_integrity()
        rec = self.records.setdefault(subject_id, BatchSubjectRecord(subject_id=subject_id))
        if rec.status == "completed":
            return "skipped_verified_completed"

        rec.status = "running"
        rec.attempts += 1
        rec.started_utc = datetime.now(timezone.utc).isoformat()
        rec.error = None
        self.save()

        try:
            ok = bool(worker_fn(subject_id)) and verify_fmriprep_subject_outputs(self.derivatives_dir, subject_id)
            rec.finished_utc = datetime.now(timezone.utc).isoformat()
            if ok:
                rec.status = "completed"
            else:
                rec.status = "failed"
                rec.error = "Worker returned False or derivative verification failed."
        except Exception as exc:
            rec.finished_utc = datetime.now(timezone.utc).isoformat()
            rec.status = "failed"
            rec.error = str(exc)
        self.save()
        return rec.status

    def summary(self) -> dict[str, int]:
        counts: dict[str, int] = {"pending": 0, "running": 0, "completed": 0, "failed": 0, "ineligible_excluded": 0}
        for rec in self.records.values():
            counts[rec.status] = counts.get(rec.status, 0) + 1
        return counts

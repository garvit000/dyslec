"""Central Antigravity execution controller for automated MRI infrastructure workflows."""

from __future__ import annotations

import json
import os
import platform
import shutil
import time
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

from dyslec.automation.clients import (
    BrainlifeClient,
    GitHubSyncClient,
    KaggleAPIClient,
    NSGRestClient,
)
from dyslec.datasets.downloader import compute_file_checksum
from dyslec.preprocessing.colab_mri import (
    _detect_total_ram_gb,
    _installed_package_versions,
    check_container_runtime_feasibility,
)
from dyslec.preprocessing.storage import StorageManager


@dataclass
class JobRecord:
    """Persistent execution state for an automated external preprocessing/cloud job."""

    job_id: str
    backend: str  # "kaggle" | "nsg"
    target_ref: str
    status: str = "PENDING"  # PENDING | SUBMITTED | RUNNING | COMPLETED | FAILED | BLOCKED
    remote_url: str | None = None
    attempts: int = 0
    max_retries: int = 2
    created_utc: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    updated_utc: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    output_dir: str | None = None
    output_sha256: dict[str, str] = field(default_factory=dict)
    error: str | None = None


class AntigravityExecutionController:
    """Orchestrates preflight checks, auth verification, job dispatch, monitoring, and checksums."""

    def __init__(
        self,
        repo_root: str | Path = ".",
        state_path: str | Path = "outputs/automation/antigravity_jobs.json",
        log_path: str | Path = "outputs/automation/antigravity_controller.jsonl",
        min_local_reserve_gb: float = 5.0,
    ) -> None:
        self.repo_root = Path(repo_root)
        self.state_path = Path(state_path)
        self.log_path = Path(log_path)
        self.github = GitHubSyncClient(self.repo_root)
        self.kaggle = KaggleAPIClient()
        self.nsg = NSGRestClient()
        self.brainlife = BrainlifeClient()
        self.storage = StorageManager(
            protected_paths=[self.repo_root / "src", self.repo_root / "outputs" / "experiments"],
            allowed_temp_dirs=[self.repo_root / "outputs" / "automation" / "tmp"],
            min_free_reserve_gb=min_local_reserve_gb,
        )
        self.jobs: dict[str, JobRecord] = {}
        self._load_state()

    def _log_event(self, event: str, payload: dict[str, Any]) -> None:
        self.log_path.parent.mkdir(parents=True, exist_ok=True)
        row = {
            "timestamp_utc": datetime.now(timezone.utc).isoformat(),
            "event": event,
            "payload": payload,
        }
        with self.log_path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(row) + "\n")

    def _load_state(self) -> None:
        if not self.state_path.exists():
            return
        raw = json.loads(self.state_path.read_text(encoding="utf-8"))
        self.jobs = {jid: JobRecord(**rec) for jid, rec in raw.items()}

    def _save_state(self) -> Path:
        self.state_path.parent.mkdir(parents=True, exist_ok=True)
        payload = {jid: asdict(rec) for jid, rec in sorted(self.jobs.items())}
        self.state_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        return self.state_path

    def check_infrastructure_availability(self) -> dict[str, Any]:
        """Inspect local tools, Git sync state, credentials, storage, and container status."""
        git_state = self.github.inspect_sync_state()
        kaggle_auth = self.kaggle.check_auth_and_cli()
        nsg_auth = self.nsg.check_auth()
        brainlife_auth = self.brainlife.check_auth_and_cli()
        container = check_container_runtime_feasibility("24.1.1", scratch_dir=self.repo_root)
        free_gb = self.storage.get_free_disk_gb(self.repo_root)
        fs_lic_present = bool(
            os.environ.get("FS_LICENSE")
            or (self.repo_root / "environments" / "freesurfer_license.txt").exists()
        )
        neuro_bins = {
            b: shutil.which(b)
            for b in ("fmriprep", "recon-all", "antsRegistration", "bet", "bids-validator")
        }
        pkgs = _installed_package_versions(("nibabel", "nilearn", "pybids", "dipy", "nipype", "kaggle"))

        report = {
            "github": git_state,
            "kaggle": kaggle_auth,
            "nsg": nsg_auth,
            "brainlife": brainlife_auth,
            "freesurfer_license_configured": fs_lic_present,
            "local_system": {
                "os_platform": platform.platform(),
                "python_version": platform.python_version(),
                "cpu_count": os.cpu_count(),
                "ram_total_gb": _detect_total_ram_gb(),
                "free_disk_gb": round(free_gb, 2),
                "neuroimaging_binaries": neuro_bins,
                "packages": pkgs,
            },
            "local_container": container,
            "local_free_disk_gb": round(free_gb, 2),
            "colab_automation": {
                "status": "BLOCKED",
                "reason": "Google Colab Free lacks an official zero-cost headless job API without manual browser interaction or paid GCP.",
            },
        }
        self._log_event("infrastructure_check", {"git_head": git_state.get("head"), "free_gb": free_gb})
        return report

    def submit_kaggle_kernel_job(
        self,
        job_id: str,
        kernel_dir: str | Path,
        confirm_remote: bool = False,
    ) -> JobRecord:
        """Dispatch a Kaggle headless notebook job with strict auth and approval checks."""
        if job_id in self.jobs and self.jobs[job_id].status == "COMPLETED":
            return self.jobs[job_id]

        rec = self.jobs.get(job_id) or JobRecord(job_id=job_id, backend="kaggle", target_ref=str(kernel_dir))
        if not confirm_remote:
            rec.status = "BLOCKED"
            rec.error = "Remote execution confirmation required (confirm_remote=False)."
            rec.updated_utc = datetime.now(timezone.utc).isoformat()
            self.jobs[job_id] = rec
            self._save_state()
            return rec

        try:
            rec.attempts += 1
            res = self.kaggle.push_kernel(kernel_dir)
            rec.status = "SUBMITTED"
            rec.target_ref = res["kernel_id"]
            rec.error = None
        except PermissionError as exc:
            rec.status = "BLOCKED"
            rec.error = f"AUTHENTICATION_REQUIRED: {exc}"
        except Exception as exc:
            rec.status = "FAILED"
            rec.error = str(exc)

        rec.updated_utc = datetime.now(timezone.utc).isoformat()
        self.jobs[job_id] = rec
        self._save_state()
        self._log_event("submit_kaggle", {"job_id": job_id, "status": rec.status, "error": rec.error})
        return rec

    def submit_nsg_job(
        self,
        job_id: str,
        tool_id: str,
        input_zip_path: str | Path,
        confirm_remote: bool = False,
        vparams: dict[str, str] | None = None,
    ) -> JobRecord:
        """Dispatch a Singularity/HPC preprocessing job via NSG-R REST API."""
        if job_id in self.jobs and self.jobs[job_id].status == "COMPLETED":
            return self.jobs[job_id]

        rec = self.jobs.get(job_id) or JobRecord(job_id=job_id, backend="nsg", target_ref=tool_id)
        if not confirm_remote:
            rec.status = "BLOCKED"
            rec.error = "Remote execution confirmation required (confirm_remote=False)."
            rec.updated_utc = datetime.now(timezone.utc).isoformat()
            self.jobs[job_id] = rec
            self._save_state()
            return rec

        try:
            rec.attempts += 1
            status_info = self.nsg.submit_job(tool_id=tool_id, input_zip_path=input_zip_path, vparams=vparams)
            rec.status = "SUBMITTED"
            rec.remote_url = status_info.get("self_uri")
            rec.error = None
        except PermissionError as exc:
            rec.status = "BLOCKED"
            rec.error = f"AUTHENTICATION_REQUIRED: {exc}"
        except Exception as exc:
            rec.status = "FAILED"
            rec.error = str(exc)

        rec.updated_utc = datetime.now(timezone.utc).isoformat()
        self.jobs[job_id] = rec
        self._save_state()
        self._log_event("submit_nsg", {"job_id": job_id, "status": rec.status, "error": rec.error})
        return rec

    def monitor_and_retrieve(
        self,
        job_id: str,
        output_dir: str | Path,
        max_polls: int = 10,
        poll_interval_sec: int = 30,
        sleep_fn: Callable[[float], None] = time.sleep,
    ) -> JobRecord:
        """Poll a submitted job with retry/timeout bounds, retrieve artifacts, and record SHA-256."""
        if job_id not in self.jobs:
            raise KeyError(f"Unknown job_id: {job_id}")
        rec = self.jobs[job_id]
        if rec.status == "COMPLETED":
            return rec
        if rec.status not in {"SUBMITTED", "RUNNING"}:
            return rec

        try:
            if rec.backend == "kaggle":
                for _ in range(max_polls):
                    st = self.kaggle.get_kernel_status(rec.target_ref)
                    state_str = str(st.get("status", "")).lower()
                    if state_str == "complete":
                        files = self.kaggle.download_kernel_outputs(rec.target_ref, output_dir)
                        rec.output_dir = str(output_dir)
                        rec.output_sha256 = {p.name: compute_file_checksum(p, "sha256") for p in files}
                        rec.status = "COMPLETED"
                        rec.error = None
                        break
                    if state_str in {"error", "cancelled"}:
                        rec.status = "FAILED"
                        rec.error = str(st.get("failureMessage", f"Kaggle kernel state={state_str}"))
                        break
                    rec.status = "RUNNING"
                    sleep_fn(poll_interval_sec)
                else:
                    rec.status = "RUNNING"
                    rec.error = f"Polling timeout after {max_polls} checks; safe to resume later."

            elif rec.backend == "nsg":
                if not rec.remote_url:
                    raise ValueError("Missing remote_url for NSG job monitoring.")
                terminal = self.nsg.poll_until_terminal(rec.remote_url, max_polls=max_polls, sleep_fn=sleep_fn)
                if terminal["failed"]:
                    rec.status = "FAILED"
                    rec.error = f"NSG job failed at stage={terminal['stage']}"
                else:
                    files = self.nsg.download_job_outputs(terminal["results_uri"], output_dir)
                    rec.output_dir = str(output_dir)
                    rec.output_sha256 = {p.name: compute_file_checksum(p, "sha256") for p in files}
                    rec.status = "COMPLETED"
                    rec.error = None
        except TimeoutError as exc:
            rec.status = "RUNNING"
            rec.error = str(exc)
        except Exception as exc:
            rec.status = "FAILED"
            rec.error = str(exc)

        rec.updated_utc = datetime.now(timezone.utc).isoformat()
        self._save_state()
        self._log_event("monitor_retrieve", {"job_id": job_id, "status": rec.status, "n_files": len(rec.output_sha256)})
        return rec

    def verify_saved_checksums(self, job_id: str) -> bool:
        """Verify downloaded files against recorded SHA-256 digests without network access."""
        rec = self.jobs[job_id]
        if not rec.output_dir or not rec.output_sha256:
            return False
        out = Path(rec.output_dir)
        for fname, expected in rec.output_sha256.items():
            target = out / fname
            if not target.exists():
                return False
            if compute_file_checksum(target, "sha256") != expected:
                return False
        return True

    def list_resumable_jobs(self) -> list[str]:
        """Return jobs in SUBMITTED, RUNNING, or retryable FAILED states."""
        resumable: list[str] = []
        for jid, rec in sorted(self.jobs.items()):
            if rec.status in {"SUBMITTED", "RUNNING"}:
                resumable.append(jid)
            elif rec.status == "FAILED" and rec.attempts < rec.max_retries:
                resumable.append(jid)
        return resumable

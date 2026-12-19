"""Portable Docker and Apptainer/Singularity runner for ds003126 fMRIPrep execution."""

from __future__ import annotations

import json
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

import pandas as pd

from dyslec.preprocessing.base import ParticipantProcessingState
from dyslec.preprocessing.storage import StorageManager


@dataclass
class FMRIPrepSpec:
    """Configuration for a portable fMRIPrep container invocation."""

    runtime: Literal["docker", "apptainer"] = "apptainer"
    fmriprep_version: str = "24.1.1"
    bids_dir: Path = Path("data/raw/ds003126")
    derivatives_dir: Path = Path("data/processed/ds003126/fmriprep")
    work_dir: Path = Path("data/tmp_work/fmriprep")
    fs_license_path: Path = Path("environments/freesurfer_license.txt")
    templateflow_dir: Path = Path("data/templateflow")
    sif_image_path: Path = Path("containers/fmriprep-24.1.1.sif")
    output_spaces: tuple[str, ...] = ("MNI152NLin2009cAsym:res-2",)
    nthreads: int = 4
    omp_nthreads: int = 2
    mem_mb: int = 12000
    fs_no_reconall: bool = False


def strip_sub_prefix(subject_id: str) -> str:
    """Return BIDS participant label without 'sub-' prefix."""
    return subject_id[4:] if subject_id.startswith("sub-") else subject_id


def _fmt_host_path(path: Path) -> str:
    """Preserve POSIX absolute paths (for HPC/cloud dry-runs on Windows) while resolving local relative paths."""
    raw = str(path)
    if raw.startswith("/"):
        return raw
    return str(path.resolve())


def build_fmriprep_command(spec: FMRIPrepSpec, subject_id: str) -> list[str]:
    """Construct a reproducible Docker or Apptainer command for one participant."""
    label = strip_sub_prefix(subject_id)
    bids_abs = _fmt_host_path(spec.bids_dir)
    out_abs = _fmt_host_path(spec.derivatives_dir)
    work_abs = _fmt_host_path(spec.work_dir / f"sub-{label}")
    lic_abs = _fmt_host_path(spec.fs_license_path)
    tf_abs = _fmt_host_path(spec.templateflow_dir)

    common_args = [
        "/data",
        "/out",
        "participant",
        "--participant-label",
        label,
        "--output-spaces",
        *spec.output_spaces,
        "--nthreads",
        str(spec.nthreads),
        "--omp-nthreads",
        str(spec.omp_nthreads),
        "--mem-mb",
        str(spec.mem_mb),
        "--work-dir",
        "/work",
        "--notrack",
    ]
    if spec.fs_no_reconall:
        common_args.append("--fs-no-reconall")

    if spec.runtime == "docker":
        return [
            "docker",
            "run",
            "--rm",
            "-e",
            "TEMPLATEFLOW_HOME=/templateflow",
            "-v",
            f"{bids_abs}:/data:ro",
            "-v",
            f"{out_abs}:/out",
            "-v",
            f"{work_abs}:/work",
            "-v",
            f"{lic_abs}:/opt/freesurfer/license.txt:ro",
            "-v",
            f"{tf_abs}:/templateflow",
            f"nipreps/fmriprep:{spec.fmriprep_version}",
            *common_args,
        ]

    if spec.runtime == "apptainer":
        return [
            "apptainer",
            "run",
            "--cleanenv",
            "--env",
            "TEMPLATEFLOW_HOME=/templateflow",
            "-B",
            f"{bids_abs}:/data:ro",
            "-B",
            f"{out_abs}:/out",
            "-B",
            f"{work_abs}:/work",
            "-B",
            f"{lic_abs}:/opt/freesurfer/license.txt:ro",
            "-B",
            f"{tf_abs}:/templateflow",
            str(spec.sif_image_path),
            *common_args,
        ]

    raise ValueError(f"Unsupported runtime: {spec.runtime}")


def select_eligible_participants(
    eligibility_csv: str | Path,
    include_exploratory_spd: bool = False,
    limit: int | None = None,
    modality: Literal["smri", "task_fmri"] = "smri",
) -> list[str]:
    """Select eligible participants from ds003126_participant_eligibility.csv."""
    df = pd.read_csv(eligibility_csv)
    if modality == "task_fmri":
        pri_col, spd_col = "eligible_primary_task_fmri", "eligible_exploratory_spd_task_fmri"
    elif modality == "smri":
        pri_col, spd_col = "eligible_primary_smri", "eligible_exploratory_spd_smri"
    else:
        raise ValueError(f"Unsupported modality '{modality}'. Expected 'smri' or 'task_fmri'.")

    mask = df[pri_col].fillna(False).astype(bool)
    if include_exploratory_spd and spd_col in df.columns:
        mask = mask | df[spd_col].fillna(False).astype(bool)
    subjects = df.loc[mask, "subject_id"].astype(str).tolist()
    return subjects[:limit] if limit is not None else subjects


def verify_fmriprep_subject_outputs(derivatives_dir: Path, subject_id: str) -> bool:
    """Verify expected HTML report and derivative directory exist for a processed subject."""
    label = strip_sub_prefix(subject_id)
    html_report = derivatives_dir / f"sub-{label}.html"
    subj_dir = derivatives_dir / f"sub-{label}"
    return html_report.exists() and subj_dir.exists()


class PortableFMRIPrepBatchRunner:
    """Resumable, storage-guarded batch orchestrator for fMRIPrep preprocessing."""

    def __init__(
        self,
        spec: FMRIPrepSpec,
        storage_manager: StorageManager,
        status_path: str | Path = "outputs/preprocessing/ds003126/fmriprep_status.json",
    ) -> None:
        self.spec = spec
        self.storage = storage_manager
        self.status_path = Path(status_path)
        self._states: dict[str, ParticipantProcessingState] = {}
        self._load_status()

    def _load_status(self) -> None:
        if not self.status_path.exists():
            return
        raw = json.loads(self.status_path.read_text(encoding="utf-8"))
        self._states = {k: ParticipantProcessingState(**v) for k, v in raw.items()}

    def _save_status(self) -> None:
        self.status_path.parent.mkdir(parents=True, exist_ok=True)
        payload = {k: v.model_dump() for k, v in sorted(self._states.items())}
        self.status_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    def run_batch(
        self,
        subject_ids: list[str],
        dry_run: bool = True,
        clean_work_on_success: bool = True,
        resume: bool = True,
    ) -> list[dict]:
        """Generate commands (dry_run=True) or execute fMRIPrep sequentially per subject."""
        results = []
        for sid in subject_ids:
            if resume and sid in self._states and self._states[sid].status == "completed":
                results.append({"subject_id": sid, "status": "skipped_already_completed"})
                continue

            cmd = build_fmriprep_command(self.spec, sid)
            if dry_run:
                results.append({"subject_id": sid, "status": "dry_run", "command": " ".join(cmd)})
                continue

            self.storage.ensure_disk_reserve(self.spec.work_dir.parent)
            if not self.spec.fs_license_path.exists():
                raise FileNotFoundError(
                    f"FreeSurfer license not found at {self.spec.fs_license_path}"
                )

            self.spec.derivatives_dir.mkdir(parents=True, exist_ok=True)
            subj_work = self.spec.work_dir / f"sub-{strip_sub_prefix(sid)}"
            subj_work.mkdir(parents=True, exist_ok=True)

            proc = subprocess.run(cmd, capture_output=True, text=True)
            ok = proc.returncode == 0 and verify_fmriprep_subject_outputs(
                self.spec.derivatives_dir, sid
            )
            if ok:
                self._states[sid] = ParticipantProcessingState(subject_id=sid, status="completed")
                self._save_status()
                if clean_work_on_success:
                    self.storage.clean_temp_dir(subj_work, validation_passed=True, dry_run=False)
                results.append({"subject_id": sid, "status": "completed"})
            else:
                self._states[sid] = ParticipantProcessingState(
                    subject_id=sid, status="failed", error=proc.stderr[-500:]
                )
                self._save_status()
                results.append({"subject_id": sid, "status": "failed", "returncode": proc.returncode})
        return results

"""Prompt 10C Brainlife pilot authorization gate, live verification, and QC runner."""

from __future__ import annotations

import hashlib
import json
import shutil
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pandas as pd

from dyslec.preprocessing.mri_qc import MRIQCThresholds, MRIQualityController
from dyslec.preprocessing.prompt10_mri import (
    acquire_ds003126_pilot_subset,
    verify_live_ds003126_metadata_and_tree,
)


def _append_jsonl(log_path: Path, event: str, status: str, payload: dict[str, Any]) -> None:
    log_path.parent.mkdir(parents=True, exist_ok=True)
    rec = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "event": event,
        "status": status,
        "payload": payload,
    }
    with log_path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(rec) + "\n")


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def run_prompt10c_pilot_authorization_and_qc(
    pilot_subject: str = "sub-047EPKL011005",
    brainlife_project_id: str | None = None,
    confirm_external_upload: bool = False,
    confirm_job_submit: bool = False,
    poll_interval_sec: int = 60,
    max_wait_sec: int = 18000,
    logs_dir: str | Path = "MRI_PROCESSING_LOGS",
    raw_dir: str | Path = "data/raw/ds003126_pilot",
    derivatives_dir: str | Path = "data/derivatives/ds003126_fmriprep_pilot",
    manifest_dir: str | Path = "data/manifests",
    participant_manifest_csv: str | Path = "MRI_PARTICIPANT_MANIFEST.csv",
    derivatives_manifest_csv: str | Path = "REAL_MRI_DERIVATIVES_MANIFEST.csv",
) -> dict[str, Any]:
    """Execute Prompt 10C steps 1-5 live checks and gate steps 6-13 behind auth + explicit confirmation."""
    from dyslec.automation.clients import BrainlifeClient

    log_file = Path(logs_dir) / "prompt10c_execution.jsonl"
    log_file.parent.mkdir(parents=True, exist_ok=True)
    log_file.write_text("", encoding="utf-8")

    # 1. Brainlife CLI + live auth check
    bl = BrainlifeClient()
    auth_state = bl.check_auth_and_cli()
    jwt_live = bl.verify_live_jwt() if auth_state["credentials"]["configured"] else {
        "valid": False,
        "status": "AUTHENTICATION_REQUIRED",
    }
    _append_jsonl(log_file, "brainlife_cli_and_auth", jwt_live["status"], {**auth_state, "jwt_live": jwt_live})

    # 2. Authenticated account compute eligibility, quota, storage & project permissions
    eligibility = bl.inspect_account_eligibility() if jwt_live.get("valid") else {
        "eligible": False,
        "status": "AUTHENTICATION_REQUIRED",
        "bl_cli_installed": auth_state.get("bl_cli_path") is not None,
        "projects_count": 0,
        "resources_accessible": [],
        "reason": "Account eligibility cannot be checked without live Brainlife authentication ('bl login').",
    }
    _append_jsonl(log_file, "brainlife_account_eligibility", eligibility["status"], eligibility)

    # 3-4. Live Brainlife app-fmriprep config & OpenNeuro ds003126 v1.4.0 pilot manifest verification
    fmriprep_app = bl.inspect_app(BrainlifeClient.MRI_APP_IDS["fmriprep"])
    recommended_cfg = bl.build_fmriprep_job_config(
        space="MNI152NLin2009cAsym",
        resolution="2mm",
        skip_bids_validation=False,
        aroma=False,
    )
    live_meta = verify_live_ds003126_metadata_and_tree(pilot_subject=pilot_subject)
    man_df = live_meta.pop("participant_manifest_df")
    Path(participant_manifest_csv).parent.mkdir(parents=True, exist_ok=True)
    man_df.to_csv(participant_manifest_csv, index=False)

    # 5. Storage & transfer check
    disk = shutil.disk_usage(".")
    disk_free_gb = round(disk.free / (1024 ** 3), 2)
    pilot_files = int(live_meta["pilot_subset_file_count"])
    pilot_mb = float(live_meta["pilot_subset_mb"])
    storage_ok = disk_free_gb >= 5.0
    _append_jsonl(
        log_file,
        "pilot_manifest_and_storage_check",
        "VERIFIED" if storage_ok else "BLOCKED",
        {
            "pilot_subject": pilot_subject,
            "expected_file_count": pilot_files,
            "expected_size_mb": pilot_mb,
            "local_disk_free_gb": disk_free_gb,
            "storage_headroom_ok": storage_ok,
            "fmriprep_app_id": fmriprep_app["app_id"],
            "recommended_fmriprep_config": recommended_cfg,
        },
    )

    # 6. Authorization & blocker gate (never infer upload/submit confirmation from prompt alone)
    blockers: list[str] = []
    if not auth_state.get("bl_cli_path"):
        blockers.append("Brainlife CLI ('bl') is not installed ('npm install -g brainlife').")
    if not jwt_live.get("valid"):
        blockers.append("Brainlife live JWT missing or invalid ('bl login --ttl 7').")
    if not eligibility.get("eligible"):
        blockers.append(f"Authenticated Brainlife compute/project eligibility unverified ({eligibility.get('status')}).")
    if not storage_ok:
        blockers.append(f"Insufficient local temporary disk space ({disk_free_gb} GB free < 5.0 GB threshold).")
    if not confirm_external_upload:
        blockers.append(
            f"Explicit user confirmation missing for uploading {pilot_subject} ({pilot_files} files, {pilot_mb} MB) to Brainlife."
        )
    if not confirm_job_submit:
        blockers.append(
            "Explicit user confirmation missing for submitting single-subject fMRIPrep job on Brainlife."
        )
    if confirm_external_upload and confirm_job_submit and not brainlife_project_id:
        blockers.append("Target Brainlife project ID (--project-id) is required before upload/submission.")

    qc_thresholds = MRIQCThresholds()  # Preserved untouched: mean_fd <= 0.5 mm, outlier <= 25.0%

    if blockers:
        _append_jsonl(log_file, "pilot_execution_gate", "BLOCKED", {"blockers": blockers})
        Path(derivatives_manifest_csv).parent.mkdir(parents=True, exist_ok=True)
        pd.DataFrame([{
            "dataset_id": "ds003126",
            "dataset_version": live_meta["verified_tag"],
            "subject_id": pilot_subject,
            "stage": "Prompt10C_Brainlife_fMRIPrep_Pilot",
            "derivatives_generated": False,
            "status": "BLOCKED",
            "blocker_details": " | ".join(blockers),
            "checked_utc": datetime.now(timezone.utc).isoformat(),
        }]).to_csv(derivatives_manifest_csv, index=False)
        return {
            "execution_status": "BLOCKED",
            "participants_processed": 0,
            "derivatives_generated": 0,
            "cohort_scaleup_authorized": False,
            "blockers": blockers,
            "brainlife_auth": auth_state,
            "brainlife_jwt_live": jwt_live,
            "account_eligibility": eligibility,
            "fmriprep_app": fmriprep_app,
            "recommended_fmriprep_config": recommended_cfg,
            "live_ds003126": live_meta,
            "storage": {"local_disk_free_gb": disk_free_gb, "pilot_mb": pilot_mb, "storage_ok": storage_ok},
            "qc_thresholds": {
                "max_mean_fd_mm": qc_thresholds.max_mean_fd_mm,
                "max_fd_outlier_pct": qc_thresholds.max_fd_outlier_pct,
            },
            "log_file": str(log_file),
        }

    # Steps 7-13: Only reached when CLI, live JWT, eligibility, storage, project ID, and BOTH explicit confirmations pass
    acq = acquire_ds003126_pilot_subset(
        subject_id=pilot_subject,
        raw_dir=raw_dir,
        manifest_dir=manifest_dir,
        confirm_download=True,
    )
    _append_jsonl(log_file, "pilot_acquisition_complete", "EXECUTED", acq)

    bids_upload = bl.run_bl_cli(["bids", "upload", "--project", str(brainlife_project_id), "--directory", str(raw_dir)])
    if bids_upload.returncode != 0:
        err = bids_upload.stderr.strip() or bids_upload.stdout.strip()
        _append_jsonl(log_file, "brainlife_bids_upload", "FAILED", {"stderr": err})
        raise RuntimeError(f"Brainlife BIDS upload failed: {err}")
    _append_jsonl(log_file, "brainlife_bids_upload", "EXECUTED", {"stdout": bids_upload.stdout.strip()})

    app_run = bl.run_bl_cli([
        "app", "run",
        "--id", BrainlifeClient.MRI_APP_IDS["fmriprep"],
        "--project", str(brainlife_project_id),
        "--config", json.dumps(recommended_cfg),
    ])
    if app_run.returncode != 0:
        err = app_run.stderr.strip() or app_run.stdout.strip()
        _append_jsonl(log_file, "brainlife_fmriprep_submit", "FAILED", {"stderr": err})
        raise RuntimeError(f"Brainlife fMRIPrep submission failed: {err}")
    _append_jsonl(log_file, "brainlife_fmriprep_submit", "EXECUTED", {"stdout": app_run.stdout.strip()})

    # Poll until terminal job state and check QC gates before reporting success
    deadline = time.time() + max_wait_sec
    last_status_txt = ""
    while time.time() < deadline:
        q = bl.run_bl_cli(["app", "wait", "--project", str(brainlife_project_id)])
        last_status_txt = q.stdout.strip()
        if q.returncode == 0:
            break
        time.sleep(max(10, poll_interval_sec))

    deriv_path = Path(derivatives_dir)
    deriv_path.mkdir(parents=True, exist_ok=True)
    dl = bl.run_bl_cli(["dataset", "download", "--project", str(brainlife_project_id), "--directory", str(deriv_path)])
    if dl.returncode != 0:
        err = dl.stderr.strip() or dl.stdout.strip()
        _append_jsonl(log_file, "brainlife_derivatives_download", "FAILED", {"stderr": err})
        raise RuntimeError(f"Brainlife derivative download failed: {err}")

    files = sorted(p for p in deriv_path.rglob("*") if p.is_file())
    rows = []
    for fp in files:
        rows.append({
            "dataset_id": "ds003126",
            "dataset_version": live_meta["verified_tag"],
            "subject_id": pilot_subject,
            "stage": "Prompt10C_Brainlife_fMRIPrep_Pilot",
            "derivatives_generated": True,
            "file_path": str(fp.as_posix()),
            "size_bytes": fp.stat().st_size,
            "sha256": _sha256_file(fp),
            "status": "EXECUTED",
            "blocker_details": "",
            "checked_utc": datetime.now(timezone.utc).isoformat(),
        })

    # Quantitative anatomical + functional QC across downloaded derivatives using preserved thresholds
    qc = MRIQualityController(thresholds=qc_thresholds)
    t1_files = sorted(deriv_path.rglob("*_desc-preproc_T1w.nii*"))
    bold_files = sorted(deriv_path.rglob("*_desc-preproc_bold.nii*"))
    anat_ok = bool(t1_files) and all(
        qc.check_nifti_image(tf, subject_id=pilot_subject, modality="T1w", verify_finite_data=True)
        for tf in t1_files
    )
    bold_ok = bool(bold_files) and all(
        qc.check_nifti_image(bf, subject_id=pilot_subject, modality="BOLD", verify_finite_data=True)
        for bf in bold_files
    )
    confound_files = sorted(deriv_path.rglob("*_desc-confounds_timeseries.tsv"))
    qc_results = []
    for cf in confound_files:
        df_c = pd.read_csv(cf, sep="\t")
        qc_results.append(qc.check_confounds_table(df_c, subject_id=pilot_subject, run_id=cf.name))

    qc_passed = anat_ok and bold_ok and bool(confound_files) and all(r.get("passed", False) for r in qc_results)
    if rows:
        pd.DataFrame(rows).to_csv(derivatives_manifest_csv, index=False)

    _append_jsonl(log_file, "pilot_qc_evaluated", "EXECUTED" if qc_passed else "FAILED", {
        "confound_files": len(confound_files),
        "qc_passed": qc_passed,
        "qc_results": qc_results,
    })
    return {
        "execution_status": "EXECUTED" if qc_passed else "FAILED",
        "participants_processed": 1 if rows else 0,
        "derivatives_generated": len(rows),
        "qc_passed": qc_passed,
        "qc_results": qc_results,
        "cohort_scaleup_authorized": qc_passed,
        "last_status": last_status_txt,
        "log_file": str(log_file),
    }

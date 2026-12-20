"""Prompt 10B Brainlife execution readiness check, live app probe, and pilot gate."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pandas as pd

from dyslec.preprocessing.prompt10_mri import verify_live_ds003126_metadata_and_tree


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


def run_prompt10b_readiness_and_pilot_gate(
    pilot_subject: str = "sub-047EPKL011005",
    confirm_external_upload: bool = False,
    confirm_job_submit: bool = False,
    logs_dir: str | Path = "MRI_PROCESSING_LOGS",
    participant_manifest_csv: str | Path = "MRI_PARTICIPANT_MANIFEST.csv",
    derivatives_manifest_csv: str | Path = "REAL_MRI_DERIVATIVES_MANIFEST.csv",
) -> dict[str, Any]:
    """Verify GitHub sync, Brainlife live apps + auth, live ds003126 pilot metadata, and gates."""
    from dyslec.automation.clients import BrainlifeClient, GitHubSyncClient

    log_file = Path(logs_dir) / "prompt10b_execution.jsonl"
    log_file.parent.mkdir(parents=True, exist_ok=True)
    log_file.write_text("", encoding="utf-8")  # fresh deterministic run log for Prompt 10B

    gh_state = GitHubSyncClient(".").inspect_sync_state()
    _append_jsonl(log_file, "github_sync_check", gh_state["status"], gh_state)

    bl = BrainlifeClient()
    bl_auth = bl.check_auth_and_cli()
    _append_jsonl(log_file, "brainlife_auth_check", bl_auth["status"], bl_auth)

    fmriprep_app = bl.inspect_app("5c61c69f14027a01b14adcb3")
    fs_old_app = bl.inspect_app("58c56d92e13a50849b258801")
    fs_active_app = bl.inspect_app("5fe1056057aacd480f2f8e48")
    _append_jsonl(
        log_file,
        "brainlife_apps_verified",
        "VERIFIED",
        {
            "fmriprep_app": fmriprep_app,
            "freesurfer_deprecated": fs_old_app,
            "freesurfer_active": fs_active_app,
            "recommended_fmriprep_config": bl.build_fmriprep_job_config(),
        },
    )

    # Revalidate pilot participant sub-047EPKL011005 against live OpenNeuro v1.4.0 metadata
    live_meta = verify_live_ds003126_metadata_and_tree(pilot_subject=pilot_subject)
    man_df = live_meta.pop("participant_manifest_df")
    Path(participant_manifest_csv).parent.mkdir(parents=True, exist_ok=True)
    man_df.to_csv(participant_manifest_csv, index=False)
    _append_jsonl(
        log_file,
        "openneuro_pilot_revalidated",
        "VERIFIED",
        {
            "dataset_id": live_meta["dataset_id"],
            "verified_tag": live_meta["verified_tag"],
            "pilot_subject": pilot_subject,
            "pilot_subset_file_count": live_meta["pilot_subset_file_count"],
            "pilot_subset_mb": live_meta["pilot_subset_mb"],
            "pilot_trial_types_verified": live_meta["pilot_trial_types_verified"],
        },
    )

    live_jwt_valid = False
    if bl_auth["credentials"]["configured"]:
        jwt_res = bl.verify_live_jwt()
        live_jwt_valid = bool(jwt_res.get("valid"))
        _append_jsonl(log_file, "brainlife_jwt_live_check", jwt_res["status"], jwt_res)
    else:
        _append_jsonl(
            log_file,
            "brainlife_jwt_live_check",
            "AUTHENTICATION_REQUIRED",
            {"reason": "No local ~/.config/brainlife.io/.jwt or BRAINLIFE_JWT configured."},
        )

    blocker_reasons: list[str] = []
    if not live_jwt_valid:
        blocker_reasons.append("Brainlife authentication missing (install 'bl' via npm and run 'bl login --ttl 7').")
    if not confirm_external_upload:
        blocker_reasons.append("Explicit user authorization missing for Brainlife data upload (confirm_external_upload=False).")
    if not confirm_job_submit:
        blocker_reasons.append("Explicit job submission approval missing (confirm_job_submit=False).")

    execution_status = "BLOCKED" if blocker_reasons else "READY_TO_SUBMIT"
    _append_jsonl(
        log_file,
        "pilot_execution_gate",
        execution_status,
        {"blockers": blocker_reasons},
    )

    Path(derivatives_manifest_csv).parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame([{
        "dataset_id": "ds003126",
        "dataset_version": live_meta["verified_tag"],
        "subject_id": pilot_subject,
        "stage": "Brainlife_app_fmriprep_5c61c69f14027a01b14adcb3",
        "derivatives_generated": False,
        "status": "BLOCKED" if blocker_reasons else "NOT_EXECUTED",
        "blocker_details": " | ".join(blocker_reasons),
        "checked_utc": datetime.now(timezone.utc).isoformat(),
    }]).to_csv(derivatives_manifest_csv, index=False)

    return {
        "github": gh_state,
        "brainlife_auth": bl_auth,
        "brainlife_apps": {
            "fmriprep": fmriprep_app,
            "freesurfer_deprecated": fs_old_app,
            "freesurfer_active": fs_active_app,
        },
        "recommended_fmriprep_config": bl.build_fmriprep_job_config(),
        "live_ds003126": live_meta,
        "pilot_execution_status": execution_status,
        "blockers": blocker_reasons,
        "log_file": str(log_file),
    }

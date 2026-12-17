"""Cohort eligibility, run-level manifest, and BIDS NIfTI QC audit for ds003126 v1.4.0."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import nibabel as nib
import pandas as pd

from dyslec.logging_utils import setup_logger


def build_ds003126_eligibility_manifests(config: dict[str, Any]) -> dict[str, Any]:
    """Verify ds003126 participant/run eligibility and NIfTI header metadata without MRI preprocessing."""
    raw_dir = Path(config["raw_bids_dir"])
    qc_dir = Path(config["qc_output_dir"])
    qc_dir.mkdir(parents=True, exist_ok=True)
    logger = setup_logger("dyslec.preprocessing.ds003126", log_file=qc_dir / "ds003126_cohort_audit.log")

    part_df = pd.read_csv(raw_dir / "participants.tsv", sep="\t")
    bold_meta = json.loads((raw_dir / "task-read_bold.json").read_text(encoding="utf-8"))
    expected_tr = float(bold_meta.get("RepetitionTime", 0.0))

    participant_rows: list[dict[str, Any]] = []
    run_rows: list[dict[str, Any]] = []

    for _, row in part_df.iterrows():
        sid = str(row["participant_id"])
        grp = str(row["group"])
        age = float(row["age"]) if pd.notna(row["age"]) else None
        sex = str(row["sex"]) if pd.notna(row["sex"]) else None

        sub_dir = raw_dir / sid
        t1_files = sorted(sub_dir.rglob("*_T1w.nii.gz"))
        bold_files = sorted(sub_dir.rglob("*_bold.nii.gz"))
        event_files = sorted(sub_dir.rglob("*_events.tsv"))
        event_stems = {p.name.replace("_events.tsv", "") for p in event_files}

        t1_ok = False
        t1_shape = None
        t1_orient = None
        if t1_files:
            t1_img = nib.load(str(t1_files[0]))
            t1_shape = str(t1_img.shape)
            t1_orient = "".join(nib.aff2axcodes(t1_img.affine))
            t1_ok = True

        valid_bold_runs = 0
        total_bold_runs = len(bold_files)
        for bf in bold_files:
            stem = bf.name.replace("_bold.nii.gz", "")
            run_id = next((tok for tok in stem.split("_") if tok.startswith("run-")), "run-unknown")
            has_events = stem in event_stems
            b_img = nib.load(str(bf))
            b_shape = str(b_img.shape)
            b_orient = "".join(nib.aff2axcodes(b_img.affine))
            b_zooms = tuple(round(float(z), 3) for z in b_img.header.get_zooms())

            run_eligible = bool(has_events)
            if run_eligible:
                valid_bold_runs += 1

            run_rows.append({
                "dataset_id": "ds003126",
                "dataset_version": config["dataset_version"],
                "subject_id": sid,
                "original_label": grp,
                "run_id": run_id,
                "bold_path": str(bf),
                "has_events_tsv": has_events,
                "shape": b_shape,
                "voxel_zooms": str(b_zooms),
                "orientation": b_orient,
                "expected_tr_sec": expected_tr,
                "run_eligible_for_task_fmri": run_eligible,
                "exclusion_reason": None if run_eligible else "missing_events_tsv",
            })

        is_primary = grp in set(config["primary_groups"])
        is_spd = grp in set(config["exploratory_groups"])

        smri_eligible = bool(t1_ok and is_primary)
        fmri_eligible = bool(t1_ok and valid_bold_runs >= 1 and is_primary)

        participant_rows.append({
            "dataset_id": "ds003126",
            "dataset_version": config["dataset_version"],
            "subject_id": sid,
            "original_label": grp,
            "age": age,
            "sex": sex,
            "cohort_role": "primary_binary" if is_primary else ("exploratory_spd" if is_spd else "other"),
            "t1w_available": t1_ok,
            "t1w_shape": t1_shape,
            "t1w_orientation": t1_orient,
            "total_bold_runs": total_bold_runs,
            "valid_event_backed_bold_runs": valid_bold_runs,
            "eligible_primary_smri": smri_eligible,
            "eligible_primary_task_fmri": fmri_eligible,
            "eligible_exploratory_spd_smri": bool(t1_ok and is_spd),
            "eligible_exploratory_spd_task_fmri": bool(t1_ok and valid_bold_runs >= 1 and is_spd),
            "fmri_exclusion_reason": None if (valid_bold_runs >= 1) else "no_event_backed_bold_runs",
        })

    p_df = pd.DataFrame(participant_rows)
    r_df = pd.DataFrame(run_rows)

    p_out = Path(config["participant_eligibility_path"])
    r_out = Path(config["run_eligibility_path"])
    p_out.parent.mkdir(parents=True, exist_ok=True)
    p_df.to_csv(p_out, index=False)
    r_df.to_csv(r_out, index=False)

    summary = {
        "n_total_participants": len(p_df),
        "primary_smri_eligible": int(p_df["eligible_primary_smri"].sum()),
        "primary_smri_by_group": p_df[p_df["eligible_primary_smri"]]["original_label"].value_counts().to_dict(),
        "primary_task_fmri_eligible": int(p_df["eligible_primary_task_fmri"].sum()),
        "primary_task_fmri_by_group": p_df[p_df["eligible_primary_task_fmri"]]["original_label"].value_counts().to_dict(),
        "exploratory_spd_smri_eligible": int(p_df["eligible_exploratory_spd_smri"].sum()),
        "exploratory_spd_task_fmri_eligible": int(p_df["eligible_exploratory_spd_task_fmri"].sum()),
        "total_bold_runs": len(r_df),
        "eligible_bold_runs": int(r_df["run_eligible_for_task_fmri"].sum()),
        "excluded_bold_runs": int((~r_df["run_eligible_for_task_fmri"]).sum()),
        "t1w_orientations": sorted(p_df["t1w_orientation"].dropna().unique().tolist()),
        "bold_orientations": sorted(r_df["orientation"].dropna().unique().tolist()),
    }
    with (qc_dir / "cohort_eligibility_summary.json").open("w", encoding="utf-8") as fh:
        json.dump(summary, fh, indent=2)

    logger.info("ds003126 eligibility audit complete: %s", summary)
    return summary

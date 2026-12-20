"""Deterministic SYNTHETIC_TEST_ONLY fixtures for offline MRI pipeline software validation.

WARNING: Every artifact produced by this module carries the `SYNTHETIC_TEST_ONLY` provenance tag.
These fixtures exist strictly to test file parsing, schema checks, QC rules, rank checks, and
fold-local transformers. They must NEVER be treated as MRI biological measurements or used for
dyslexia classification training/evaluation.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import nibabel as nib
import numpy as np
import pandas as pd

from dyslec.features.mri_schemas import SYNTHETIC_PROVENANCE_TAG

SYNTHETIC_FIXTURE_SEED = 90210
SYNTHETIC_ROIS_APARC: tuple[str, ...] = ("bankssts", "fusiform", "inferiorparietal", "parsopercularis")
SYNTHETIC_SUBCORTICAL: tuple[str, ...] = ("Left-Thalamus", "Left-Cerebellum-Cortex", "Right-Hippocampus")


def write_synthetic_freesurfer_stats_dir(
    fs_root: Path,
    subject_id: str,
    rng: np.random.Generator,
    corrupt_thickness_nan: bool = False,
    implausible_thickness: bool = False,
    omit_aseg: bool = False,
) -> Path:
    """Create deterministic synthetic FreeSurfer aparc/aseg .stats text files in tmp_path."""
    stats_dir = fs_root / subject_id / "stats"
    stats_dir.mkdir(parents=True, exist_ok=True)

    for hemi in ("lh", "rh"):
        lines = [
            f"# SYNTHETIC_TEST_ONLY fixture for software validation ({subject_id}, {hemi})",
            "# ColHeaders StructName NumVert SurfArea GrayVol ThickAvg ThickStd MeanCurv GausCurv FoldInd CurvInd",
        ]
        for idx, roi in enumerate(SYNTHETIC_ROIS_APARC):
            area = float(round(1200.0 + rng.uniform(50.0, 500.0), 1))
            thick = float(round(2.4 + rng.uniform(-0.3, 0.4), 3))
            if corrupt_thickness_nan and hemi == "lh" and idx == 0:
                thick_str = "nan"
            elif implausible_thickness and hemi == "lh" and idx == 0:
                thick_str = "9.500"
            else:
                thick_str = f"{thick:.3f}"
            lines.append(f"{roi} 1500 {area:.1f} 3500.0 {thick_str} 0.45 0.12 0.02 15 1.5")
        (stats_dir / f"{hemi}.aparc.stats").write_text("\n".join(lines) + "\n", encoding="utf-8")

    if not omit_aseg:
        etiv = float(round(1_350_000.0 + rng.uniform(-80_000.0, 90_000.0), 1))
        aseg_lines = [
            f"# SYNTHETIC_TEST_ONLY fixture for software validation ({subject_id}, aseg)",
            f"# Measure EstimatedTotalIntraCranialVol, eTIV, Estimated Total Intracranial Volume, {etiv:.1f}, mm^3",
            "# ColHeaders Index SegId NVoxels Volume_mm3 StructName normMean normStdDev normMin normMax normRange",
        ]
        for idx, struct in enumerate(SYNTHETIC_SUBCORTICAL, start=1):
            vol = float(round(6500.0 + rng.uniform(200.0, 2500.0), 1))
            aseg_lines.append(f"  {idx}   {10 + idx}   7000  {vol:.1f}  {struct}  95.0  8.0  70.0  115.0  45.0")
        (stats_dir / "aseg.stats").write_text("\n".join(aseg_lines) + "\n", encoding="utf-8")

    return fs_root / subject_id


def write_synthetic_task_fmri_run(
    run_dir: Path,
    subject_id: str,
    run_id: str,
    rng: np.random.Generator,
    n_scans: int = 30,
    tr_sec: float = 2.34,
    omit_events: bool = False,
    malformed_events: bool = False,
    omit_confounds: bool = False,
    high_motion: bool = False,
    singular_affine: bool = False,
) -> dict[str, Any]:
    """Create tiny deterministic SYNTHETIC_TEST_ONLY BOLD/events/confounds fixtures in tmp_path."""
    run_dir.mkdir(parents=True, exist_ok=True)
    bold_path = run_dir / f"{subject_id}_task-read_{run_id}_desc-preproc_bold.nii.gz"
    data = rng.normal(loc=100.0, scale=1.0, size=(3, 3, 3, n_scans)).astype(np.float32)
    img = nib.Nifti1Image(data, np.diag([3.0, 3.0, 3.3, 1.0]))
    img.header.set_zooms((3.0, 3.0, 3.3, tr_sec))
    if singular_affine:
        img.set_qform(None)
        img.set_sform(np.array([
            [3.0, 3.0, 0.0, 0.0],
            [0.0, 0.0, 3.3, 0.0],
            [0.0, 0.0, 0.0, 0.0],
            [0.0, 0.0, 0.0, 1.0],
        ]), code=1)
    nib.save(img, str(bold_path))

    events_path: Path | None = None
    if not omit_events:
        events_path = run_dir / f"{subject_id}_task-read_{run_id}_events.tsv"
        if malformed_events:
            pd.DataFrame({
                "onset": [-1.0, 5.0],
                "duration": [0.0, 2.0],
                "trial_type": ["word", "baseline"],
            }).to_csv(events_path, sep="\t", index=False)
        else:
            pd.DataFrame({
                "onset": [2.0, 14.0, 28.0, 42.0],
                "duration": [4.0, 4.0, 4.0, 4.0],
                "trial_type": ["word", "baseline", "word", "baseline"],
            }).to_csv(events_path, sep="\t", index=False)

    confounds_path: Path | None = None
    if not omit_confounds:
        confounds_path = run_dir / f"{subject_id}_task-read_{run_id}_desc-confounds_timeseries.tsv"
        fd = np.full(n_scans, 1.2 if high_motion else 0.12, dtype=float)
        fd[0] = np.nan
        pd.DataFrame({
            "trans_x": rng.normal(0.0, 0.05, n_scans),
            "trans_y": rng.normal(0.0, 0.05, n_scans),
            "trans_z": rng.normal(0.0, 0.05, n_scans),
            "rot_x": rng.normal(0.0, 0.005, n_scans),
            "rot_y": rng.normal(0.0, 0.005, n_scans),
            "rot_z": rng.normal(0.0, 0.005, n_scans),
            "framewise_displacement": fd,
            "dvars": np.ones(n_scans),
            "a_comp_cor_00": rng.normal(0.0, 1.0, n_scans),
            "cosine_00": np.cos(np.linspace(0, np.pi, n_scans)),
        }).to_csv(confounds_path, sep="\t", index=False)

    roi_ts = rng.normal(loc=0.0, scale=1.0, size=(n_scans, 3))
    return {
        "run_id": run_id,
        "bold_path": bold_path,
        "events_path": events_path,
        "confounds_path": confounds_path,
        "tr_sec": tr_sec,
        "roi_timeseries": roi_ts,
        "data_provenance": SYNTHETIC_PROVENANCE_TAG,
    }


def make_synthetic_labels(subject_ids: list[str]) -> pd.DataFrame:
    """Create balanced separate synthetic binary label table (SYNTHETIC_TEST_ONLY)."""
    return pd.DataFrame({
        "subject_id": subject_ids,
        "original_label": ["TD" if i % 2 == 0 else "DL" for i in range(len(subject_ids))],
        "target_label": [0 if i % 2 == 0 else 1 for i in range(len(subject_ids))],
        "data_provenance": [SYNTHETIC_PROVENANCE_TAG] * len(subject_ids),
    })

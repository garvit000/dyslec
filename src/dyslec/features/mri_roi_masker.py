"""Bridge between preprocessed MNI BOLD/GM volumes, brain masks, and ROI feature extractors."""

from __future__ import annotations

import importlib.util
from pathlib import Path
from typing import Any

import nibabel as nib
import numpy as np

from dyslec.preprocessing.mri_qc import MRIQualityController, QCFinding

HAS_NILEARN = importlib.util.find_spec("nilearn") is not None


def extract_masked_roi_timeseries(
    bold_path: str | Path,
    brain_mask_path: str | Path,
    atlas_path: str | Path,
    roi_ids: list[int],
    subject_id: str,
    run_id: str,
    qc: MRIQualityController | None = None,
    min_voxels_per_roi: int = 1,
    use_nilearn_if_available: bool = True,
) -> tuple[np.ndarray, dict[str, Any]]:
    """Extract (n_scans, n_rois) BOLD time series masked by intersection of atlas and brain mask."""
    bold_p = Path(bold_path)
    mask_p = Path(brain_mask_path)
    atlas_p = Path(atlas_path)
    for label, p in (("BOLD", bold_p), ("MASK", mask_p), ("ATLAS", atlas_p)):
        if not p.exists():
            raise FileNotFoundError(f"Missing {label} NIfTI for ROI masking: {p}")

    bold_img = nib.load(str(bold_p))
    mask_img = nib.load(str(mask_p))
    atlas_img = nib.load(str(atlas_p))

    if len(bold_img.shape) != 4:
        raise ValueError(f"Expected 4D preprocessed BOLD volume, got shape {bold_img.shape}.")
    if mask_img.shape[:3] != bold_img.shape[:3] or atlas_img.shape[:3] != bold_img.shape[:3]:
        raise ValueError(
            f"Spatial shape mismatch: BOLD={bold_img.shape[:3]}, mask={mask_img.shape[:3]}, atlas={atlas_img.shape[:3]}"
        )

    bold_data = np.asarray(bold_img.get_fdata(), dtype=float)
    brain_mask = np.asarray(mask_img.get_fdata(), dtype=float) > 0.0
    atlas_data = np.rint(np.asarray(atlas_img.get_fdata(), dtype=float)).astype(int)

    if not (np.all(np.isfinite(bold_data)) and np.all(np.isfinite(brain_mask))):
        raise ValueError("Preprocessed BOLD or brain mask contains non-finite values.")

    if HAS_NILEARN and use_nilearn_if_available:
        from nilearn.maskers import NiftiLabelsMasker  # type: ignore[import-not-found]

        # Restrict atlas strictly to participant's verified brain mask before NiftiLabelsMasker
        masked_atlas = np.where(brain_mask, atlas_data, 0)
        masked_atlas_img = nib.Nifti1Image(masked_atlas.astype(np.int32), atlas_img.affine)
        masker = NiftiLabelsMasker(labels_img=masked_atlas_img, standardize=False, detrend=False)
        ts_raw = masker.fit_transform(bold_img)
        label_order = [int(lbl) for lbl in masker.labels_ if int(lbl) != masker.background_label]
        col_map = {lbl: ts_raw[:, idx] for idx, lbl in enumerate(label_order)}
        missing_rois = [rid for rid in roi_ids if rid not in col_map]
        if missing_rois:
            if qc is not None:
                for rid in missing_rois:
                    qc.add_finding(
                        QCFinding(
                            subject_id=subject_id,
                            stage_or_file=f"{run_id}:roi_{rid}",
                            severity="ERROR",
                            code="EMPTY_OR_SMALL_ROI_MASK",
                            description=f"ROI {rid} has only 0 in-brain voxels (< {min_voxels_per_roi}).",
                            recommended_action="Inspect BOLD-to-MNI registration and brain mask coverage.",
                            eligibility_impact="exclude_run",
                        )
                    )
            raise ValueError(
                f"ROI {missing_rois} has 0 (< {min_voxels_per_roi}) voxels inside brain mask "
                f"({subject_id} {run_id})."
            )
        ts = np.column_stack([col_map[rid] for rid in roi_ids])
        voxel_counts = {str(rid): int(np.sum((atlas_data == rid) & brain_mask)) for rid in roi_ids}
        backend = "nilearn_NiftiLabelsMasker"
    else:
        n_scans = bold_data.shape[3]
        ts = np.zeros((n_scans, len(roi_ids)), dtype=float)
        voxel_counts = {}
        for idx, rid in enumerate(roi_ids):
            roi_mask = (atlas_data == rid) & brain_mask
            n_vox = int(np.sum(roi_mask))
            voxel_counts[str(rid)] = n_vox
            if n_vox < min_voxels_per_roi:
                if qc is not None:
                    qc.add_finding(
                        QCFinding(
                            subject_id=subject_id,
                            stage_or_file=f"{run_id}:roi_{rid}",
                            severity="ERROR",
                            code="EMPTY_OR_SMALL_ROI_MASK",
                            description=f"ROI {rid} has only {n_vox} in-brain voxels (< {min_voxels_per_roi}).",
                            recommended_action="Inspect BOLD-to-MNI registration and brain mask coverage.",
                            eligibility_impact="exclude_run",
                        )
                    )
                raise ValueError(f"ROI {rid} has {n_vox} (< {min_voxels_per_roi}) voxels inside brain mask.")
            roi_voxels = bold_data[roi_mask, :]  # (n_vox, n_scans)
            ts[:, idx] = np.mean(roi_voxels, axis=0)
        backend = "numpy_nibabel_masked_mean"

    if not np.all(np.isfinite(ts)):
        raise ValueError(f"Extracted ROI timeseries contains non-finite values ({subject_id} {run_id}).")

    return ts, {
        "backend": backend,
        "voxel_counts": voxel_counts,
        "n_scans": int(ts.shape[0]),
        "n_rois": int(ts.shape[1]),
    }


def extract_volumetric_gm_roi_summaries(
    gm_probseg_path: str | Path,
    brain_mask_path: str | Path,
    atlas_path: str | Path,
    roi_id_to_name: dict[int, str],
    subject_id: str,
    qc: MRIQualityController | None = None,
) -> dict[str, float]:
    """Family S2 fallback: extract mean MNI GM tissue probability per atlas ROI inside brain mask."""
    gm_img = nib.load(str(gm_probseg_path))
    mask_img = nib.load(str(brain_mask_path))
    atlas_img = nib.load(str(atlas_path))

    if gm_img.shape[:3] != mask_img.shape[:3] or gm_img.shape[:3] != atlas_img.shape[:3]:
        raise ValueError("Spatial mismatch across GM_probseg, brain_mask, and atlas volumes.")

    gm = np.asarray(gm_img.get_fdata(), dtype=float)
    mask = np.asarray(mask_img.get_fdata(), dtype=float) > 0.0
    atlas = np.rint(np.asarray(atlas_img.get_fdata(), dtype=float)).astype(int)

    if not np.all(np.isfinite(gm)):
        raise ValueError(f"Non-finite values in GM_probseg for {subject_id}.")

    out: dict[str, float] = {}
    for rid, rname in sorted(roi_id_to_name.items(), key=lambda x: x[1]):
        sel = (atlas == rid) & mask
        if int(np.sum(sel)) == 0:
            if qc is not None:
                qc.add_finding(
                    QCFinding(
                        subject_id=subject_id,
                        stage_or_file=f"gm_probseg:{rname}",
                        severity="ERROR",
                        code="EMPTY_GM_ROI_MASK",
                        description=f"No overlapping voxels for S2 ROI '{rname}' inside brain mask.",
                        recommended_action="Audit T1w MNI normalization.",
                        eligibility_impact="exclude_smri",
                    )
                )
            out[f"smri_gmprob_{rname.lower()}"] = np.nan
        else:
            out[f"smri_gmprob_{rname.lower()}"] = float(np.mean(gm[sel]))
    return out

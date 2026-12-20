"""Task-fMRI first-level GLM, contrast validation, and fixed-effects participant aggregation."""

from __future__ import annotations

import importlib.util
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import nibabel as nib
import numpy as np
import pandas as pd
from scipy.stats import gamma

from dyslec.features.mri_roi_masker import extract_masked_roi_timeseries
from dyslec.features.mri_schemas import (
    FMRI_METADATA_COLUMNS,
    REAL_PROVENANCE_TAG,
    validate_mri_feature_table,
)
from dyslec.preprocessing.mri_qc import MRIQualityController, QCFinding

HAS_NILEARN = importlib.util.find_spec("nilearn") is not None

BASE_MOTION_6: tuple[str, ...] = (
    "trans_x",
    "trans_y",
    "trans_z",
    "rot_x",
    "rot_y",
    "rot_z",
)


def _glover_hrf(tr_sec: float, oversampling: int = 16, length_sec: float = 32.0) -> np.ndarray:
    """Compute a normalized canonical Glover double-gamma HRF sampled at TR."""
    dt = tr_sec / oversampling
    t = np.arange(0.0, length_sec, dt)
    peak1 = gamma.pdf(t, a=6.0, scale=0.9)
    peak2 = 0.35 * gamma.pdf(t, a=12.0, scale=0.9)
    hrf = peak1 - peak2
    norm = np.sum(hrf)
    return hrf / norm if abs(norm) > 1e-12 else hrf


def select_and_validate_confounds(
    confounds_df: pd.DataFrame,
    include_derivatives_and_powers: bool = True,
    max_acompcor: int = 5,
) -> pd.DataFrame:
    """Extract validated motion (up to 24-param Friston), aCompCor, and cosine drift regressors."""
    cols: list[str] = []
    for base in BASE_MOTION_6:
        if base in confounds_df.columns:
            cols.append(base)
        if include_derivatives_and_powers:
            for suffix in ("_derivative1", "_power2", "_derivative1_power2"):
                cname = f"{base}{suffix}"
                if cname in confounds_df.columns:
                    cols.append(cname)

    acomp = sorted(c for c in confounds_df.columns if c.startswith("a_comp_cor_"))[:max_acompcor]
    cosines = sorted(c for c in confounds_df.columns if c.startswith("cosine_"))
    cols.extend([*acomp, *cosines])

    if not cols:
        raise ValueError("No valid motion, aCompCor, or cosine confound columns selected.")

    selected = confounds_df[cols].apply(pd.to_numeric, errors="coerce").copy()
    # Replace first-row derivative NaNs with 0.0 only on known derivative columns; reject remaining NaNs.
    for col in selected.columns:
        if col.endswith("_derivative1") or col.endswith("_derivative1_power2"):
            if len(selected) > 0 and pd.isna(selected.iloc[0][col]):
                selected.iloc[0, selected.columns.get_loc(col)] = 0.0
    if not np.all(np.isfinite(selected.to_numpy(dtype=float))):
        raise ValueError("Selected confound matrix contains non-finite values.")
    return selected


def build_validated_design_matrix(
    events_df: pd.DataFrame,
    confounds_df: pd.DataFrame,
    n_scans: int,
    tr_sec: float,
    subject_id: str,
    run_id: str,
    qc: MRIQualityController | None = None,
) -> pd.DataFrame:
    """Build HRF-convolved design matrix using Nilearn when installed or SciPy Glover fallback."""
    if len(confounds_df) != n_scans:
        raise ValueError(
            f"Confound row count ({len(confounds_df)}) does not match BOLD scan count ({n_scans})."
        )
    if tr_sec <= 0:
        raise ValueError(f"RepetitionTime must be positive, got {tr_sec}.")

    clean_conf = select_and_validate_confounds(confounds_df)
    frame_times = np.arange(n_scans, dtype=float) * tr_sec

    if HAS_NILEARN:
        from nilearn.glm.first_level import make_first_level_design_matrix  # type: ignore[import-not-found]

        design = make_first_level_design_matrix(
            frame_times=frame_times,
            events=events_df[["onset", "duration", "trial_type"]],
            hrf_model="glover",
            drift_model=None if any(c.startswith("cosine_") for c in clean_conf.columns) else "cosine",
            add_regs=clean_conf,
        )
    else:
        oversampling = 16
        dt = tr_sec / oversampling
        hr_times = np.arange(0.0, n_scans * tr_sec, dt)
        hrf = _glover_hrf(tr_sec=tr_sec, oversampling=oversampling)
        reg_dict: dict[str, np.ndarray] = {}
        for cond, sub_ev in events_df.groupby("trial_type", sort=True):
            box = np.zeros_like(hr_times)
            for _, row in sub_ev.iterrows():
                start = float(row["onset"])
                end = start + float(row["duration"])
                mask = (hr_times >= start) & (hr_times < end)
                box[mask] = 1.0
            conv = np.convolve(box, hrf)[: len(hr_times)]
            reg_dict[str(cond)] = conv[::oversampling][:n_scans]
        for col in clean_conf.columns:
            reg_dict[col] = clean_conf[col].to_numpy(dtype=float)
        reg_dict["constant"] = np.ones(n_scans, dtype=float)
        design = pd.DataFrame(reg_dict)

    if qc is not None:
        conds = tuple(sorted(events_df["trial_type"].astype(str).unique().tolist()))
        ok = qc.check_design_matrix(design, subject_id=subject_id, run_id=run_id, required_conditions=conds)
        if not ok:
            raise ValueError(f"Design matrix failed QC for {subject_id} {run_id}.")
    return design


def fit_roi_glm_and_contrast(
    roi_timeseries: np.ndarray,
    design_df: pd.DataFrame,
    contrast_weights: dict[str, float],
    roi_names: list[str],
    subject_id: str,
    run_id: str,
    contrast_name: str,
    qc: MRIQualityController | None = None,
) -> tuple[np.ndarray, np.ndarray]:
    """Fit OLS first-level GLM on ROI time series and compute contrast betas and variances."""
    Y = np.asarray(roi_timeseries, dtype=float)
    X = design_df.to_numpy(dtype=float)
    if Y.ndim != 2 or Y.shape[0] != X.shape[0] or Y.shape[1] != len(roi_names):
        raise ValueError(f"ROI timeseries shape {Y.shape} incompatible with X {X.shape} and {len(roi_names)} ROIs.")
    if not np.all(np.isfinite(Y)):
        raise ValueError("ROI timeseries contains non-finite values.")

    if qc is not None:
        if not qc.check_contrast(
            contrast_weights=contrast_weights,
            design_columns=list(design_df.columns),
            subject_id=subject_id,
            run_id=run_id,
            contrast_name=contrast_name,
        ):
            raise ValueError(f"Invalid contrast '{contrast_name}' for {subject_id} {run_id}.")

    c_vec = np.array([float(contrast_weights.get(col, 0.0)) for col in design_df.columns], dtype=float)
    xtx_inv = np.linalg.pinv(X.T @ X)
    betas = xtx_inv @ X.T @ Y  # (p, n_rois)
    resid = Y - X @ betas
    dof = max(1, X.shape[0] - int(np.linalg.matrix_rank(X)))
    sigma2 = np.sum(resid**2, axis=0) / dof
    c_xtx_c = float(c_vec @ xtx_inv @ c_vec)

    contrast_beta = c_vec @ betas
    contrast_var = np.maximum(sigma2 * c_xtx_c, 1e-12)
    return contrast_beta, contrast_var


def aggregate_valid_runs_fixed_effects(
    run_betas: list[np.ndarray],
    run_vars: list[np.ndarray],
    run_valid_flags: list[bool],
) -> tuple[np.ndarray, np.ndarray, int]:
    """Inverse-variance fixed-effects pooling strictly across valid runs of one participant."""
    valid_idx = [i for i, flag in enumerate(run_valid_flags) if flag]
    if not valid_idx:
        raise ValueError("Cannot pool runs: 0 valid runs provided.")

    weights_sum = np.zeros_like(run_betas[valid_idx[0]], dtype=float)
    weighted_beta_sum = np.zeros_like(weights_sum, dtype=float)

    for idx in valid_idx:
        b = np.asarray(run_betas[idx], dtype=float)
        v = np.maximum(np.asarray(run_vars[idx], dtype=float), 1e-12)
        if not (np.all(np.isfinite(b)) and np.all(np.isfinite(v))):
            raise ValueError(f"Non-finite beta/variance encountered in valid run index {idx}.")
        w = 1.0 / v
        weights_sum += w
        weighted_beta_sum += w * b

    pooled_beta = weighted_beta_sum / weights_sum
    pooled_var = 1.0 / weights_sum
    pooled_z = pooled_beta / np.sqrt(pooled_var)
    return pooled_beta, pooled_z, len(valid_idx)


@dataclass
class TaskFMRIExtractionOutput:
    """Participant-level validated task-fMRI features, run exclusions, and QC metadata."""

    feature_table: pd.DataFrame
    feature_columns: list[str]
    excluded_runs: list[dict[str, Any]] = field(default_factory=list)
    nilearn_backend_available: bool = HAS_NILEARN
    qc_summary: dict[str, Any] = field(default_factory=dict)


class TaskFMRIFeatureExtractor:
    """Task-fMRI extraction pipeline supporting run validation, GLM contrasts, and fixed-effects pooling."""

    def __init__(
        self,
        roi_names: list[str],
        contrasts: dict[str, dict[str, float]],
        tr_sec: float = 2.34,
        qc_controller: MRIQualityController | None = None,
        provenance_label: str = REAL_PROVENANCE_TAG,
    ) -> None:
        self.roi_names = [r.lower() for r in roi_names]
        self.contrasts = contrasts
        self.tr_sec = tr_sec
        self.qc = qc_controller or MRIQualityController()
        self.provenance_label = provenance_label

    def extract_subject(
        self,
        subject_id: str,
        runs: list[dict[str, Any]],
    ) -> tuple[dict[str, Any], list[dict[str, Any]]]:
        """Validate all runs of one participant and aggregate valid runs into one feature row."""
        id_ok = self.qc.check_subject_id(subject_id, stage="task_fmri_extraction")
        excluded: list[dict[str, Any]] = []
        valid_fd_means: list[float] = []

        contrast_betas: dict[str, list[np.ndarray]] = {cname: [] for cname in self.contrasts}
        contrast_vars: dict[str, list[np.ndarray]] = {cname: [] for cname in self.contrasts}
        valid_flags: list[bool] = []

        for run in runs:
            run_id = str(run["run_id"])
            bold_path = run.get("bold_path")
            events_path = run.get("events_path")
            confounds_path = run.get("confounds_path")

            bold_ok = self.qc.check_nifti_image(bold_path, subject_id, modality="BOLD")
            events_df = self.qc.check_events_file(events_path, subject_id, run_id)

            conf_df: pd.DataFrame | None = None
            if confounds_path is not None and Path(confounds_path).exists():
                conf_df = pd.read_csv(confounds_path, sep="\t")
            conf_res = self.qc.check_confounds_table(conf_df, subject_id, run_id)

            if not (id_ok and bold_ok and events_df is not None and conf_res["passed"] and conf_df is not None):
                excluded.append({"subject_id": subject_id, "run_id": run_id, "reason": "failed_input_or_motion_qc"})
                continue

            img = nib.load(str(bold_path))
            n_scans = int(img.shape[3]) if len(img.shape) == 4 else 0
            try:
                design_df = build_validated_design_matrix(
                    events_df=events_df,
                    confounds_df=conf_df,
                    n_scans=n_scans,
                    tr_sec=float(run.get("tr_sec", self.tr_sec)),
                    subject_id=subject_id,
                    run_id=run_id,
                    qc=self.qc,
                )
            except Exception as exc:
                excluded.append({"subject_id": subject_id, "run_id": run_id, "reason": f"design_error: {exc}"})
                continue

            roi_ts = run.get("roi_timeseries")
            if roi_ts is None and run.get("atlas_path") and run.get("brain_mask_path") and run.get("roi_ids"):
                try:
                    roi_ts, _ = extract_masked_roi_timeseries(
                        bold_path=bold_path,
                        brain_mask_path=run["brain_mask_path"],
                        atlas_path=run["atlas_path"],
                        roi_ids=run["roi_ids"],
                        subject_id=subject_id,
                        run_id=run_id,
                        qc=self.qc,
                        min_voxels_per_roi=int(run.get("min_voxels_per_roi", 1)),
                    )
                except Exception as exc:
                    excluded.append({"subject_id": subject_id, "run_id": run_id, "reason": f"roi_masking_error: {exc}"})
                    continue

            if roi_ts is None:
                excluded.append({
                    "subject_id": subject_id,
                    "run_id": run_id,
                    "reason": "roi_timeseries_or_atlas_mask_missing",
                })
                continue

            run_ok = True
            per_contrast_tmp: dict[str, tuple[np.ndarray, np.ndarray]] = {}
            for cname, cweights in self.contrasts.items():
                try:
                    b, v = fit_roi_glm_and_contrast(
                        roi_timeseries=roi_ts,
                        design_df=design_df,
                        contrast_weights=cweights,
                        roi_names=self.roi_names,
                        subject_id=subject_id,
                        run_id=run_id,
                        contrast_name=cname,
                        qc=self.qc,
                    )
                    per_contrast_tmp[cname] = (b, v)
                except Exception as exc:
                    run_ok = False
                    excluded.append({"subject_id": subject_id, "run_id": run_id, "reason": f"contrast_error: {exc}"})
                    break

            if run_ok:
                for cname, (b, v) in per_contrast_tmp.items():
                    contrast_betas[cname].append(b)
                    contrast_vars[cname].append(v)
                valid_flags.append(True)
                valid_fd_means.append(float(conf_res["mean_fd_mm"]))

        n_valid = len(valid_flags)
        row: dict[str, Any] = {
            "subject_id": subject_id,
            "data_provenance": self.provenance_label,
            "eligible_task_fmri": bool(n_valid >= 1),
            "n_valid_runs": n_valid,
            "mean_fd_mm": float(np.mean(valid_fd_means)) if valid_fd_means else np.nan,
            "qc_status": "pass" if n_valid >= 1 else "fail",
        }
        if n_valid >= 1:
            for cname in sorted(self.contrasts):
                pooled_beta, _, _ = aggregate_valid_runs_fixed_effects(
                    contrast_betas[cname], contrast_vars[cname], valid_flags
                )
                for r_idx, r_name in enumerate(self.roi_names):
                    row[f"fmri_{cname}_{r_name}_beta"] = float(pooled_beta[r_idx])
        return row, excluded

    def extract_cohort(
        self,
        subject_runs: dict[str, list[dict[str, Any]]],
        allow_synthetic: bool = False,
    ) -> TaskFMRIExtractionOutput:
        """Build participant-level task-fMRI feature table with strict schema validation."""
        rows: list[dict[str, Any]] = []
        excluded_all: list[dict[str, Any]] = []
        self.qc.check_duplicate_or_inconsistent_subjects(list(subject_runs.keys()), stage="task_fmri_cohort")

        for sid in sorted(subject_runs):
            row, excl = self.extract_subject(sid, subject_runs[sid])
            rows.append(row)
            excluded_all.extend(excl)

        df = pd.DataFrame(rows)
        expected_feat_cols = sorted(
            f"fmri_{cname}_{r_name}_beta"
            for cname in self.contrasts
            for r_name in self.roi_names
        )
        for col in expected_feat_cols:
            if col not in df.columns:
                df[col] = np.nan

        df["missing_feature_count"] = df[expected_feat_cols].isna().sum(axis=1).astype(int)
        ordered = [*FMRI_METADATA_COLUMNS, *expected_feat_cols]
        df = df[ordered].sort_values("subject_id").reset_index(drop=True)

        val_res = validate_mri_feature_table(
            df,
            modality="task_fmri",
            expected_feature_cols=expected_feat_cols,
            allow_synthetic=allow_synthetic,
        )
        if not val_res.is_valid:
            raise ValueError(f"Task-fMRI feature schema check failed: {val_res.errors}")

        return TaskFMRIExtractionOutput(
            feature_table=df,
            feature_columns=expected_feat_cols,
            excluded_runs=excluded_all,
            nilearn_backend_available=HAS_NILEARN,
            qc_summary=self.qc.build_summary(provenance_label=self.provenance_label),
        )

"""Structural MRI (FreeSurfer aparc/aseg + eTIV) feature extraction and fold-local eTIV adjustment."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin

from dyslec.features.mri_schemas import (
    REAL_PROVENANCE_TAG,
    SMRI_METADATA_COLUMNS,
    validate_mri_feature_table,
)
from dyslec.preprocessing.mri_qc import MRIQualityController, QCFinding

EXPECTED_FREESURFER_STATS_FILES: tuple[str, ...] = (
    "stats/lh.aparc.stats",
    "stats/rh.aparc.stats",
    "stats/aseg.stats",
)


def _normalize_roi_name(name: str) -> str:
    return re.sub(r"[^a-z0-9_]+", "_", name.strip().lower()).strip("_")


def parse_aparc_stats_file(stats_path: str | Path, hemisphere: str) -> dict[str, float]:
    """Parse cortical surface area (mm2) and mean thickness (mm) from FreeSurfer aparc.stats."""
    path = Path(stats_path)
    if not path.exists():
        raise FileNotFoundError(f"Missing FreeSurfer aparc stats file: {path}")

    features: dict[str, float] = {}
    for raw_line in path.read_text(encoding="utf-8", errors="ignore").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split()
        # Canonical aparc.stats columns: StructName NumVert SurfArea GrayVol ThickAvg ...
        if len(parts) < 5:
            continue
        roi = _normalize_roi_name(parts[0])
        try:
            surf_area = float(parts[2])
            thick_avg = float(parts[4])
        except ValueError:
            continue
        features[f"smri_area_{hemisphere}_{roi}_mm2"] = surf_area
        features[f"smri_ct_{hemisphere}_{roi}_mm"] = thick_avg
    return features


def parse_aseg_stats_file(stats_path: str | Path) -> dict[str, float]:
    """Parse subcortical volumes (mm3) and EstimatedTotalIntraCranialVol (eTIV) from aseg.stats."""
    path = Path(stats_path)
    if not path.exists():
        raise FileNotFoundError(f"Missing FreeSurfer aseg stats file: {path}")

    features: dict[str, float] = {}
    for raw_line in path.read_text(encoding="utf-8", errors="ignore").splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if line.startswith("# Measure EstimatedTotalIntraCranialVol"):
            tokens = [tok.strip() for tok in line.split(",")]
            if len(tokens) >= 4:
                try:
                    features["smri_etiv_mm3"] = float(tokens[3])
                except ValueError:
                    pass
            continue
        if line.startswith("#"):
            continue
        parts = line.split()
        # Canonical aseg.stats: Index SegId NVoxels Volume_mm3 StructName ...
        if len(parts) < 5:
            continue
        roi = _normalize_roi_name(parts[4])
        try:
            vol_mm3 = float(parts[3])
        except ValueError:
            continue
        features[f"smri_subcort_{roi}_mm3"] = vol_mm3
    return features


@dataclass
class StructuralExtractionOutput:
    """Container for validated participant-level sMRI features and QC report metadata."""

    feature_table: pd.DataFrame
    feature_columns: list[str]
    qc_summary: dict[str, Any]


class StructuralMRIFeatureExtractor:
    """Extract participant-level FreeSurfer sMRI features with strict QC and missingness tracking."""

    def __init__(
        self,
        expected_regions: list[str] | None = None,
        qc_controller: MRIQualityController | None = None,
        provenance_label: str = REAL_PROVENANCE_TAG,
    ) -> None:
        self.expected_regions = expected_regions
        self.qc = qc_controller or MRIQualityController()
        self.provenance_label = provenance_label

    def extract_subject(
        self,
        subject_id: str,
        freesurfer_subject_dir: str | Path,
    ) -> dict[str, Any]:
        """Extract and QC one participant's FreeSurfer cortical/subcortical/eTIV record."""
        sub_dir = Path(freesurfer_subject_dir)
        id_ok = self.qc.check_subject_id(subject_id, stage="smri_extraction")

        missing_files = [rel for rel in EXPECTED_FREESURFER_STATS_FILES if not (sub_dir / rel).exists()]
        if missing_files:
            self.qc.add_finding(
                QCFinding(
                    subject_id=subject_id,
                    stage_or_file=str(sub_dir),
                    severity="ERROR",
                    code="MISSING_FREESURFER_STATS",
                    description=f"Missing FreeSurfer stats files: {missing_files}",
                    recommended_action="Verify recon-all completion before sMRI feature extraction.",
                    eligibility_impact="exclude_smri",
                )
            )
            return {
                "subject_id": subject_id,
                "data_provenance": self.provenance_label,
                "eligible_smri": False,
                "qc_status": "fail",
            }

        feats: dict[str, float] = {}
        feats.update(parse_aparc_stats_file(sub_dir / "stats" / "lh.aparc.stats", "lh"))
        feats.update(parse_aparc_stats_file(sub_dir / "stats" / "rh.aparc.stats", "rh"))
        feats.update(parse_aseg_stats_file(sub_dir / "stats" / "aseg.stats"))

        has_error = not id_ok
        if self.expected_regions:
            missing_regs = [r for r in self.expected_regions if r not in feats]
            if missing_regs:
                has_error = True
                self.qc.add_finding(
                    QCFinding(
                        subject_id=subject_id,
                        stage_or_file=str(sub_dir),
                        severity="ERROR",
                        code="MISSING_EXPECTED_SMRI_REGIONS",
                        description=f"Missing expected FreeSurfer regions: {missing_regs[:5]}",
                        recommended_action="Exclude incomplete FreeSurfer parcellation.",
                        eligibility_impact="exclude_smri",
                    )
                )

        if "smri_etiv_mm3" not in feats or not np.isfinite(feats["smri_etiv_mm3"]):
            has_error = True
            self.qc.add_finding(
                QCFinding(
                    subject_id=subject_id,
                    stage_or_file="aseg.stats:eTIV",
                    severity="ERROR",
                    code="MISSING_OR_NONFINITE_ETIV",
                    description="EstimatedTotalIntraCranialVol (eTIV) missing or non-finite.",
                    recommended_action="Inspect FreeSurfer aseg output.",
                    eligibility_impact="exclude_smri",
                )
            )
        else:
            etiv = feats["smri_etiv_mm3"]
            if etiv < self.qc.thresholds.min_etiv_mm3 or etiv > self.qc.thresholds.max_etiv_mm3:
                has_error = True
                self.qc.add_finding(
                    QCFinding(
                        subject_id=subject_id,
                        stage_or_file="aseg.stats:eTIV",
                        severity="ERROR",
                        code="IMPLAUSIBLE_ETIV",
                        description=f"Observed eTIV={etiv:.1f} mm3 outside plausibility bounds [{self.qc.thresholds.min_etiv_mm3}, {self.qc.thresholds.max_etiv_mm3}].",
                        recommended_action="Audit skull-stripping / Talairach alignment.",
                        eligibility_impact="exclude_smri",
                        threshold_source="pediatric_cranial_plausibility_guard",
                    )
                )

        for fname, val in list(feats.items()):
            if not np.isfinite(val):
                has_error = True
                self.qc.add_finding(
                    QCFinding(
                        subject_id=subject_id,
                        stage_or_file=fname,
                        severity="ERROR",
                        code="NON_FINITE_SMRI_FEATURE",
                        description=f"Non-finite measurement in '{fname}'.",
                        recommended_action="Flag or impute in-fold only if sporadic; exclude if corrupt.",
                        eligibility_impact="exclude_smri",
                    )
                )
                continue
            if fname.startswith("smri_ct_") and (
                val < self.qc.thresholds.min_cortical_thickness_mm
                or val > self.qc.thresholds.max_cortical_thickness_mm
            ):
                has_error = True
                self.qc.add_finding(
                    QCFinding(
                        subject_id=subject_id,
                        stage_or_file=fname,
                        severity="ERROR",
                        code="IMPLAUSIBLE_CORTICAL_THICKNESS",
                        description=f"Cortical thickness {fname}={val:.3f} mm outside plausibility guard [0.5, 6.0].",
                        recommended_action="Inspect FreeSurfer pial/white surface reconstruction.",
                        eligibility_impact="exclude_smri",
                        threshold_source="physiological_cortex_plausibility_guard",
                    )
                )
            elif (fname.startswith("smri_area_") or fname.startswith("smri_subcort_")) and val <= 0:
                has_error = True
                self.qc.add_finding(
                    QCFinding(
                        subject_id=subject_id,
                        stage_or_file=fname,
                        severity="ERROR",
                        code="NON_POSITIVE_MORPHOMETRY",
                        description=f"Morphometry value {fname}={val:.3f} must be > 0.",
                        recommended_action="Inspect FreeSurfer segmentation.",
                        eligibility_impact="exclude_smri",
                    )
                )

        row: dict[str, Any] = {
            "subject_id": subject_id,
            "data_provenance": self.provenance_label,
            "eligible_smri": not has_error,
            "qc_status": "pass" if not has_error else "fail",
        }
        row.update(feats)
        return row

    def extract_cohort(
        self,
        subject_dirs: dict[str, str | Path],
        allow_synthetic: bool = False,
    ) -> StructuralExtractionOutput:
        """Extract ordered participant-level structural feature table for a cohort."""
        rows: list[dict[str, Any]] = []
        subject_list = list(subject_dirs.keys())
        self.qc.check_duplicate_or_inconsistent_subjects(subject_list, stage="smri_cohort")

        for sid in sorted(subject_dirs):
            rows.append(self.extract_subject(sid, subject_dirs[sid]))

        df = pd.DataFrame(rows)
        feat_cols = sorted(c for c in df.columns if c not in SMRI_METADATA_COLUMNS)
        for col in feat_cols:
            if col not in df.columns:
                df[col] = np.nan

        if feat_cols:
            df["missing_feature_count"] = df[feat_cols].isna().sum(axis=1).astype(int)
        else:
            df["missing_feature_count"] = 0

        ordered = [*SMRI_METADATA_COLUMNS, *feat_cols]
        df = df[ordered].sort_values("subject_id").reset_index(drop=True)

        val_res = validate_mri_feature_table(
            df,
            modality="smri",
            expected_feature_cols=feat_cols if feat_cols else None,
            allow_synthetic=allow_synthetic,
        )
        if not val_res.is_valid and feat_cols:
            raise ValueError(f"Structural MRI feature schema check failed: {val_res.errors}")

        return StructuralExtractionOutput(
            feature_table=df,
            feature_columns=feat_cols,
            qc_summary=self.qc.build_summary(provenance_label=self.provenance_label),
        )


class ETIVResidualizer(BaseEstimator, TransformerMixin):
    """Leakage-safe fold-local eTIV linear residualizer (fits OLS slope solely on training fold)."""

    def __init__(
        self,
        etiv_col_index: int | None = None,
        adjust_col_indices: list[int] | tuple[int, ...] | None = None,
        drop_etiv_after_adjust: bool = False,
    ) -> None:
        self.etiv_col_index = etiv_col_index
        self.adjust_col_indices = adjust_col_indices
        self.drop_etiv_after_adjust = drop_etiv_after_adjust

    def fit(self, X: np.ndarray, y: np.ndarray | None = None) -> ETIVResidualizer:
        arr = np.asarray(X, dtype=float)
        n_samples, n_features = arr.shape
        self.n_features_in_ = n_features
        self.slopes_ = np.zeros(n_features, dtype=float)
        self.intercepts_ = np.zeros(n_features, dtype=float)

        if self.etiv_col_index is None or n_samples < 3:
            self.active_ = False
            self.keep_mask_ = np.ones(n_features, dtype=bool)
            return self

        etiv = arr[:, self.etiv_col_index]
        etiv_var = float(np.var(etiv))
        if not np.all(np.isfinite(etiv)) or etiv_var <= 1e-12:
            self.active_ = False
            self.keep_mask_ = np.ones(n_features, dtype=bool)
            return self

        targets = (
            list(self.adjust_col_indices)
            if self.adjust_col_indices is not None
            else [idx for idx in range(n_features) if idx != self.etiv_col_index]
        )
        etiv_mean = float(np.mean(etiv))
        centered_etiv = etiv - etiv_mean
        denom = float(np.sum(centered_etiv**2))

        self.active_ = True
        self.adjusted_indices_ = [idx for idx in targets if idx != self.etiv_col_index]
        for idx in self.adjusted_indices_:
            col = arr[:, idx]
            slope = float(np.sum(centered_etiv * (col - np.mean(col))) / denom)
            intercept = float(np.mean(col) - slope * etiv_mean)
            self.slopes_[idx] = slope
            self.intercepts_[idx] = intercept

        keep = np.ones(n_features, dtype=bool)
        if self.drop_etiv_after_adjust:
            keep[self.etiv_col_index] = False
        self.keep_mask_ = keep
        return self

    def transform(self, X: np.ndarray) -> np.ndarray:
        arr = np.asarray(X, dtype=float).copy()
        if getattr(self, "active_", False):
            etiv = arr[:, self.etiv_col_index]  # type: ignore[index]
            for idx in self.adjusted_indices_:
                predicted = self.intercepts_[idx] + self.slopes_[idx] * etiv
                arr[:, idx] = arr[:, idx] - predicted
        return arr[:, self.keep_mask_]

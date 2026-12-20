"""Central MRI quality-control framework for ds003126 BIDS, preprocessing, and features."""

from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Literal

import nibabel as nib
import numpy as np
import pandas as pd

QCSeverity = Literal["ERROR", "WARNING", "INFO"]
EligibilityImpact = Literal[
    "exclude_smri",
    "exclude_task_fmri",
    "exclude_both",
    "exclude_run",
    "none",
]

SUBJECT_ID_PATTERN = re.compile(r"^sub-[A-Za-z0-9]+$")


@dataclass(frozen=True)
class MRIQCThresholds:
    """Prespecified, source-documented MRI QC thresholds (not universal biological constants)."""

    max_mean_fd_mm: float = 0.5  # configs/preprocessing/ds003126.yaml (pediatric motion bar)
    max_fd_outlier_pct: float = 25.0  # configs/preprocessing/ds003126.yaml
    fd_spike_threshold_mm: float = 0.5  # Power et al. 2012/2014 conservative FD cutoff
    expected_t1w_zooms_mm: tuple[float, float, float] = (1.0, 1.0, 1.0)  # ds003126 T1w protocol
    expected_bold_zooms_mm: tuple[float, float, float] = (3.0, 3.0, 3.3)  # ds003126 BOLD protocol
    zoom_tolerance_mm: float = 0.25  # Numerical header rounding margin
    min_cortical_thickness_mm: float = 0.5  # Physiological lower cortex plausibility guard
    max_cortical_thickness_mm: float = 6.0  # Physiological upper cortex plausibility guard
    min_etiv_mm3: float = 700_000.0  # Pediatric cranial lower bound guard
    max_etiv_mm3: float = 2_600_000.0  # Human cranial upper bound guard


@dataclass
class QCFinding:
    """Structured QC observation emitted across MRI validation stages."""

    subject_id: str
    stage_or_file: str
    severity: QCSeverity
    code: str
    description: str
    recommended_action: str
    eligibility_impact: EligibilityImpact
    threshold_source: str = "protocol_or_schema_rule"

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class MRIQualityController:
    """Collects deterministic MRI QC findings across BIDS, fMRIPrep, and feature stages."""

    def __init__(self, thresholds: MRIQCThresholds | None = None) -> None:
        self.thresholds = thresholds or MRIQCThresholds()
        self.findings: list[QCFinding] = []

    def add_finding(self, finding: QCFinding) -> None:
        self.findings.append(finding)

    def check_subject_id(self, subject_id: str, stage: str = "participant_id") -> bool:
        """Validate canonical BIDS subject identifier format."""
        if not isinstance(subject_id, str) or not SUBJECT_ID_PATTERN.match(subject_id):
            self.add_finding(
                QCFinding(
                    subject_id=str(subject_id),
                    stage_or_file=stage,
                    severity="ERROR",
                    code="INVALID_SUBJECT_ID",
                    description=f"Participant ID '{subject_id}' violates BIDS 'sub-<alnum>' format.",
                    recommended_action="Correct or exclude invalid participant identifier.",
                    eligibility_impact="exclude_both",
                )
            )
            return False
        return True

    def check_nifti_image(
        self,
        nii_path: str | Path | None,
        subject_id: str,
        modality: Literal["T1w", "BOLD", "MASK"],
        expected_zooms: tuple[float, float, float] | None = None,
        verify_finite_data: bool = False,
    ) -> bool:
        """Inspect NIfTI existence, dimensions, affine validity, voxel sizes, and optional finiteness."""
        path = Path(nii_path) if nii_path is not None else None
        if path is None or not path.exists():
            impact: EligibilityImpact = "exclude_smri" if modality == "T1w" else "exclude_run"
            self.add_finding(
                QCFinding(
                    subject_id=subject_id,
                    stage_or_file=str(path or modality),
                    severity="ERROR",
                    code=f"MISSING_{modality}_IMAGE",
                    description=f"Missing required {modality} NIfTI file.",
                    recommended_action="Verify acquisition inventory or exclude missing modality/run.",
                    eligibility_impact=impact,
                )
            )
            return False

        try:
            img = nib.load(str(path))
            shape = img.shape
            affine = np.asarray(img.affine, dtype=float)
            zooms = tuple(float(z) for z in img.header.get_zooms()[:3])
        except Exception as exc:
            impact = "exclude_smri" if modality == "T1w" else "exclude_run"
            self.add_finding(
                QCFinding(
                    subject_id=subject_id,
                    stage_or_file=str(path),
                    severity="ERROR",
                    code="UNREADABLE_NIFTI",
                    description=f"Failed reading NIfTI header: {exc}",
                    recommended_action="Re-verify archive checksums; exclude if corrupted.",
                    eligibility_impact=impact,
                )
            )
            return False

        ok = True
        min_ndim = 4 if modality == "BOLD" else 3
        if len(shape) < min_ndim or any(dim <= 0 for dim in shape):
            ok = False
            self.add_finding(
                QCFinding(
                    subject_id=subject_id,
                    stage_or_file=str(path),
                    severity="ERROR",
                    code="INVALID_IMAGE_DIMENSIONS",
                    description=f"Unexpected {modality} shape {shape}; expected ndim >= {min_ndim}.",
                    recommended_action="Inspect scan reconstruction and exclude malformed volume.",
                    eligibility_impact="exclude_smri" if modality == "T1w" else "exclude_run",
                )
            )

        if (
            affine.shape != (4, 4)
            or not np.all(np.isfinite(affine))
            or abs(float(np.linalg.det(affine[:3, :3]))) < 1e-8
        ):
            ok = False
            self.add_finding(
                QCFinding(
                    subject_id=subject_id,
                    stage_or_file=str(path),
                    severity="ERROR",
                    code="INVALID_AFFINE_MATRIX",
                    description="Affine matrix is non-finite or singular (zero determinant).",
                    recommended_action="Do not spatially normalize without verified header geometry.",
                    eligibility_impact="exclude_smri" if modality == "T1w" else "exclude_run",
                )
            )

        target_zooms = expected_zooms
        if target_zooms is None and modality == "T1w":
            target_zooms = self.thresholds.expected_t1w_zooms_mm
        elif target_zooms is None and modality == "BOLD":
            target_zooms = self.thresholds.expected_bold_zooms_mm

        if target_zooms is not None and len(zooms) == 3:
            if any(abs(a - b) > self.thresholds.zoom_tolerance_mm for a, b in zip(zooms, target_zooms)):
                self.add_finding(
                    QCFinding(
                        subject_id=subject_id,
                        stage_or_file=str(path),
                        severity="WARNING",
                        code="UNEXPECTED_VOXEL_DIMENSIONS",
                        description=f"Observed voxel zooms {zooms} mm differ from protocol {target_zooms} mm.",
                        recommended_action="Audit acquisition protocol homogeneity before group pooling.",
                        eligibility_impact="none",
                        threshold_source="ds003126_protocol_history",
                    )
                )

        if verify_finite_data:
            arr = np.asarray(img.get_fdata())
            if not np.all(np.isfinite(arr)):
                ok = False
                self.add_finding(
                    QCFinding(
                        subject_id=subject_id,
                        stage_or_file=str(path),
                        severity="ERROR",
                        code="NON_FINITE_IMAGE_VALUES",
                        description=f"Image {path.name} contains NaN or Inf voxel values.",
                        recommended_action="Exclude corrupted volume from extraction/GLM.",
                        eligibility_impact="exclude_smri" if modality == "T1w" else "exclude_run",
                    )
                )
        return ok

    def check_events_file(
        self,
        events_path: str | Path | None,
        subject_id: str,
        run_id: str,
        required_columns: tuple[str, ...] = ("onset", "duration", "trial_type"),
    ) -> pd.DataFrame | None:
        """Validate BIDS events TSV existence, schema, and finiteness; never fabricates events."""
        path = Path(events_path) if events_path is not None else None
        stage = f"{run_id}:{path.name if path else 'events.tsv'}"
        if path is None or not path.exists():
            self.add_finding(
                QCFinding(
                    subject_id=subject_id,
                    stage_or_file=stage,
                    severity="ERROR",
                    code="MISSING_EVENTS_FILE",
                    description=f"Missing _events.tsv for {run_id}; task timings must never be fabricated.",
                    recommended_action="Exclude run from task-GLM; retain participant for sMRI.",
                    eligibility_impact="exclude_run",
                )
            )
            return None

        try:
            df = pd.read_csv(path, sep="\t")
        except Exception as exc:
            self.add_finding(
                QCFinding(
                    subject_id=subject_id,
                    stage_or_file=stage,
                    severity="ERROR",
                    code="MALFORMED_EVENTS_FILE",
                    description=f"Unable to parse events TSV: {exc}",
                    recommended_action="Exclude malformed run from task-fMRI.",
                    eligibility_impact="exclude_run",
                )
            )
            return None

        missing_cols = [c for c in required_columns if c not in df.columns]
        if missing_cols or df.empty:
            self.add_finding(
                QCFinding(
                    subject_id=subject_id,
                    stage_or_file=stage,
                    severity="ERROR",
                    code="INVALID_EVENTS_SCHEMA",
                    description=f"Empty events ({df.empty}) or missing columns: {missing_cols}",
                    recommended_action="Exclude run from task-GLM.",
                    eligibility_impact="exclude_run",
                )
            )
            return None

        onset = pd.to_numeric(df["onset"], errors="coerce")
        dur = pd.to_numeric(df["duration"], errors="coerce")
        invalid_timing = (
            onset.isna().any()
            or dur.isna().any()
            or bool((onset < 0).any())
            or bool((dur <= 0).any())
            or df["trial_type"].isna().any()
        )
        if invalid_timing:
            self.add_finding(
                QCFinding(
                    subject_id=subject_id,
                    stage_or_file=stage,
                    severity="ERROR",
                    code="INVALID_EVENT_TIMINGS",
                    description="Events file has non-finite/negative onset or non-positive duration or null trial_type.",
                    recommended_action="Exclude run unless upstream BIDS source corrects timing.",
                    eligibility_impact="exclude_run",
                )
            )
            return None
        return df

    def check_confounds_table(
        self,
        confounds_df: pd.DataFrame | None,
        subject_id: str,
        run_id: str,
        required_motion_cols: tuple[str, ...] = (
            "trans_x",
            "trans_y",
            "trans_z",
            "rot_x",
            "rot_y",
            "rot_z",
        ),
    ) -> dict[str, Any]:
        """Validate motion/physiological confound columns and prespecified FD motion thresholds."""
        stage = f"{run_id}:confounds"
        if confounds_df is None or confounds_df.empty:
            self.add_finding(
                QCFinding(
                    subject_id=subject_id,
                    stage_or_file=stage,
                    severity="ERROR",
                    code="MISSING_CONFOUNDS",
                    description=f"Missing or empty confounds table for {run_id}.",
                    recommended_action="Re-inspect fMRIPrep derivatives or exclude run.",
                    eligibility_impact="exclude_run",
                )
            )
            return {"passed": False, "mean_fd_mm": np.nan, "fd_outlier_pct": np.nan}

        missing = [c for c in (*required_motion_cols, "framewise_displacement") if c not in confounds_df.columns]
        if missing:
            self.add_finding(
                QCFinding(
                    subject_id=subject_id,
                    stage_or_file=stage,
                    severity="ERROR",
                    code="MISSING_CONFOUND_COLUMNS",
                    description=f"Confounds table missing required columns: {missing}",
                    recommended_action="Check fMRIPrep confound extraction.",
                    eligibility_impact="exclude_run",
                )
            )
            return {"passed": False, "mean_fd_mm": np.nan, "fd_outlier_pct": np.nan}

        motion_arr = confounds_df[list(required_motion_cols)].apply(pd.to_numeric, errors="coerce").to_numpy()
        if not np.all(np.isfinite(motion_arr)):
            self.add_finding(
                QCFinding(
                    subject_id=subject_id,
                    stage_or_file=stage,
                    severity="ERROR",
                    code="NON_FINITE_MOTION_CONFOUNDS",
                    description="Motion parameters contain NaN or Inf values.",
                    recommended_action="Exclude run with corrupt confound estimates.",
                    eligibility_impact="exclude_run",
                )
            )
            return {"passed": False, "mean_fd_mm": np.nan, "fd_outlier_pct": np.nan}

        fd = pd.to_numeric(confounds_df["framewise_displacement"], errors="coerce")
        valid_fd = fd.iloc[1:].dropna() if len(fd) > 1 else fd.dropna()
        if valid_fd.empty or bool((valid_fd < 0).any()):
            self.add_finding(
                QCFinding(
                    subject_id=subject_id,
                    stage_or_file=stage,
                    severity="ERROR",
                    code="INVALID_FRAMEWISE_DISPLACEMENT",
                    description="Framewise displacement missing or negative.",
                    recommended_action="Exclude run from task-fMRI.",
                    eligibility_impact="exclude_run",
                )
            )
            return {"passed": False, "mean_fd_mm": np.nan, "fd_outlier_pct": np.nan}

        mean_fd = float(valid_fd.mean())
        outlier_pct = float((valid_fd > self.thresholds.fd_spike_threshold_mm).mean() * 100.0)
        passed = True
        if mean_fd > self.thresholds.max_mean_fd_mm or outlier_pct > self.thresholds.max_fd_outlier_pct:
            passed = False
            self.add_finding(
                QCFinding(
                    subject_id=subject_id,
                    stage_or_file=stage,
                    severity="ERROR",
                    code="EXCESSIVE_HEAD_MOTION",
                    description=(
                        f"mean FD={mean_fd:.3f} mm (limit {self.thresholds.max_mean_fd_mm}), "
                        f"outliers={outlier_pct:.1f}% (limit {self.thresholds.max_fd_outlier_pct}%)."
                    ),
                    recommended_action="Exclude high-motion run; audit whether subject has remaining valid runs.",
                    eligibility_impact="exclude_run",
                    threshold_source="configs/preprocessing/ds003126.yaml",
                )
            )

        if not any(c.startswith("a_comp_cor_") for c in confounds_df.columns):
            self.add_finding(
                QCFinding(
                    subject_id=subject_id,
                    stage_or_file=stage,
                    severity="WARNING",
                    code="MISSING_ACOMPCOR_CONFOUNDS",
                    description="No a_comp_cor_* components found in confounds table.",
                    recommended_action="Inspect CSF/WM mask quality before GLM.",
                    eligibility_impact="none",
                )
            )

        return {"passed": passed, "mean_fd_mm": mean_fd, "fd_outlier_pct": outlier_pct}

    def check_design_matrix(
        self,
        design_df: pd.DataFrame | None,
        subject_id: str,
        run_id: str,
        required_conditions: tuple[str, ...] = (),
    ) -> bool:
        """Detect empty, non-finite, missing-regressor, or rank-deficient GLM design matrices."""
        stage = f"{run_id}:design_matrix"
        if design_df is None or design_df.empty:
            self.add_finding(
                QCFinding(
                    subject_id=subject_id,
                    stage_or_file=stage,
                    severity="ERROR",
                    code="INVALID_DESIGN_MATRIX",
                    description="Design matrix is empty or could not be built.",
                    recommended_action="Verify events and confound alignment.",
                    eligibility_impact="exclude_run",
                )
            )
            return False

        arr = design_df.to_numpy(dtype=float)
        if not np.all(np.isfinite(arr)):
            self.add_finding(
                QCFinding(
                    subject_id=subject_id,
                    stage_or_file=stage,
                    severity="ERROR",
                    code="NON_FINITE_DESIGN_MATRIX",
                    description="Design matrix contains NaN or Inf values.",
                    recommended_action="Exclude run or fix non-finite regressor.",
                    eligibility_impact="exclude_run",
                )
            )
            return False

        missing_conds = [c for c in required_conditions if c not in design_df.columns]
        if missing_conds:
            self.add_finding(
                QCFinding(
                    subject_id=subject_id,
                    stage_or_file=stage,
                    severity="ERROR",
                    code="MISSING_DESIGN_CONDITIONS",
                    description=f"Design matrix missing required task regressors: {missing_conds}",
                    recommended_action="Verify run trial types match prespecified contrast.",
                    eligibility_impact="exclude_run",
                )
            )
            return False

        rank = int(np.linalg.matrix_rank(arr))
        if arr.shape[0] <= arr.shape[1] or rank < arr.shape[1]:
            self.add_finding(
                QCFinding(
                    subject_id=subject_id,
                    stage_or_file=stage,
                    severity="ERROR",
                    code="RANK_DEFICIENT_DESIGN_MATRIX",
                    description=f"Design matrix shape={arr.shape}, rank={rank} (< {arr.shape[1]} columns).",
                    recommended_action="Exclude collinear/underdetermined run from GLM.",
                    eligibility_impact="exclude_run",
                )
            )
            return False
        return True

    def check_contrast(
        self,
        contrast_weights: dict[str, float] | None,
        design_columns: list[str],
        subject_id: str,
        run_id: str,
        contrast_name: str,
        contrast_values: np.ndarray | None = None,
    ) -> bool:
        """Validate prespecified contrast weights against design columns and contrast map values."""
        stage = f"{run_id}:contrast:{contrast_name}"
        if not contrast_weights:
            self.add_finding(
                QCFinding(
                    subject_id=subject_id,
                    stage_or_file=stage,
                    severity="ERROR",
                    code="MISSING_CONTRAST",
                    description=f"Empty or missing contrast '{contrast_name}'.",
                    recommended_action="Define prespecified linear contrast weights.",
                    eligibility_impact="exclude_run",
                )
            )
            return False

        unknown = [col for col in contrast_weights if col not in design_columns]
        if unknown or all(abs(float(v)) == 0.0 for v in contrast_weights.values()):
            self.add_finding(
                QCFinding(
                    subject_id=subject_id,
                    stage_or_file=stage,
                    severity="ERROR",
                    code="INVALID_CONTRAST_DEFINITION",
                    description=f"Contrast '{contrast_name}' references missing columns {unknown} or all-zero weights.",
                    recommended_action="Align contrast with verified design regressors.",
                    eligibility_impact="exclude_run",
                )
            )
            return False

        if contrast_values is not None:
            vals = np.asarray(contrast_values, dtype=float)
            if vals.size == 0 or not np.all(np.isfinite(vals)):
                self.add_finding(
                    QCFinding(
                        subject_id=subject_id,
                        stage_or_file=stage,
                        severity="ERROR",
                        code="NON_FINITE_CONTRAST_VALUES",
                        description=f"Contrast output '{contrast_name}' contains empty or non-finite values.",
                        recommended_action="Exclude failed GLM run.",
                        eligibility_impact="exclude_run",
                    )
                )
                return False
        return True

    def check_duplicate_or_inconsistent_subjects(
        self,
        subject_ids: list[str],
        reference_subject_ids: list[str] | None = None,
        stage: str = "feature_table",
    ) -> bool:
        """Detect duplicate participant records and cross-table participant ID mismatches."""
        ok = True
        seen: set[str] = set()
        for sid in subject_ids:
            if not self.check_subject_id(sid, stage=stage):
                ok = False
            if sid in seen:
                ok = False
                self.add_finding(
                    QCFinding(
                        subject_id=sid,
                        stage_or_file=stage,
                        severity="ERROR",
                        code="DUPLICATE_PARTICIPANT_RECORD",
                        description=f"Duplicate record detected for '{sid}' in {stage}.",
                        recommended_action="Enforce 1-row-per-participant aggregation before proceeding.",
                        eligibility_impact="exclude_both",
                    )
                )
            seen.add(sid)

        if reference_subject_ids is not None:
            ref_set = set(reference_subject_ids)
            unexpected = sorted(seen - ref_set)
            for sid in unexpected:
                ok = False
                self.add_finding(
                    QCFinding(
                        subject_id=sid,
                        stage_or_file=stage,
                        severity="ERROR",
                        code="INCONSISTENT_PARTICIPANT_ID",
                        description=f"Participant '{sid}' in {stage} is absent from reference cohort manifest.",
                        recommended_action="Reconcile participant IDs against verified participants.tsv.",
                        eligibility_impact="exclude_both",
                    )
                )
        return ok

    def build_summary(self, provenance_label: str = "UNSPECIFIED") -> dict[str, Any]:
        """Aggregate QC findings by severity, code, and impacted participants."""
        by_severity: dict[str, int] = {"ERROR": 0, "WARNING": 0, "INFO": 0}
        by_code: dict[str, int] = {}
        excluded_smri: set[str] = set()
        excluded_fmri: set[str] = set()

        for f in self.findings:
            by_severity[f.severity] = by_severity.get(f.severity, 0) + 1
            by_code[f.code] = by_code.get(f.code, 0) + 1
            if f.severity == "ERROR":
                if f.eligibility_impact in {"exclude_smri", "exclude_both"}:
                    excluded_smri.add(f.subject_id)
                if f.eligibility_impact in {"exclude_task_fmri", "exclude_both"}:
                    excluded_fmri.add(f.subject_id)

        return {
            "data_provenance": provenance_label,
            "total_findings": len(self.findings),
            "counts_by_severity": by_severity,
            "counts_by_code": dict(sorted(by_code.items())),
            "subjects_impacted_smri_error": sorted(excluded_smri),
            "subjects_impacted_task_fmri_error": sorted(excluded_fmri),
        }

    def save_reports(
        self,
        output_dir: str | Path,
        provenance_label: str = "UNSPECIFIED",
    ) -> dict[str, Path]:
        """Write machine-readable CSV/JSON and human-readable Markdown QC reports."""
        out_dir = Path(output_dir)
        out_dir.mkdir(parents=True, exist_ok=True)

        csv_path = out_dir / "mri_qc_findings.csv"
        json_path = out_dir / "mri_qc_summary.json"
        md_path = out_dir / "mri_qc_summary.md"

        cols = [
            "subject_id",
            "stage_or_file",
            "severity",
            "code",
            "description",
            "recommended_action",
            "eligibility_impact",
            "threshold_source",
        ]
        rows = [f.to_dict() for f in self.findings]
        pd.DataFrame(rows, columns=cols).to_csv(csv_path, index=False)

        summary = self.build_summary(provenance_label=provenance_label)
        json_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")

        lines = [
            "# MRI Quality-Control Summary Report",
            "",
            f"**Data Provenance:** `{provenance_label}`  ",
            f"**Total Findings:** `{summary['total_findings']}` (`ERROR={summary['counts_by_severity']['ERROR']}`, `WARNING={summary['counts_by_severity']['WARNING']}`, `INFO={summary['counts_by_severity']['INFO']}`)",
            "",
            "## Counts by QC Code",
        ]
        if summary["counts_by_code"]:
            for code, cnt in summary["counts_by_code"].items():
                lines.append(f"- `{code}`: `{cnt}`")
        else:
            lines.append("- None (0 issues recorded).")
        md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

        return {"csv": csv_path, "json": json_path, "markdown": md_path}

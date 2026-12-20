# ds003126 MRI Quality-Control Framework (Prompt 9C)

**Module:** [mri_qc.py](file:///C:/Users/Alankriti%20Rastogi/Desktop/dyslexia/dyslec/src/dyslec/preprocessing/mri_qc.py)  
**Status:** **`IMPLEMENTED_AND_TESTED_LOCALLY`** (validated against `SYNTHETIC_TEST_ONLY` edge cases; **`IMPLEMENTED_NOT_VALIDATED_ON_REAL_MRI`**)

---

## 1. Detected Quality-Control Failure Modes
`MRIQualityController` emits structured `QCFinding(subject_id, stage_or_file, severity, code, description, recommended_action, eligibility_impact, threshold_source)` records for:
- Missing T1w/BOLD images (`MISSING_T1W_IMAGE`, `MISSING_BOLD_IMAGE`), unreadable NIfTI (`UNREADABLE_NIFTI`)
- Invalid dimensions (`INVALID_IMAGE_DIMENSIONS`), singular/non-finite affine (`INVALID_AFFINE_MATRIX`), unexpected voxel sizes (`UNEXPECTED_VOXEL_DIMENSIONS`), non-finite voxels (`NON_FINITE_IMAGE_VALUES`)
- Missing/malformed/invalid events (`MISSING_EVENTS_FILE`, `MALFORMED_EVENTS_FILE`, `INVALID_EVENTS_SCHEMA`, `INVALID_EVENT_TIMINGS`)
- Missing/corrupt confounds (`MISSING_CONFOUNDS`, `MISSING_CONFOUND_COLUMNS`, `NON_FINITE_MOTION_CONFOUNDS`), excessive motion (`EXCESSIVE_HEAD_MOTION`), missing aCompCor (`MISSING_ACOMPCOR_CONFOUNDS`)
- Invalid/rank-deficient design matrices (`INVALID_DESIGN_MATRIX`, `NON_FINITE_DESIGN_MATRIX`, `MISSING_DESIGN_CONDITIONS`, `RANK_DEFICIENT_DESIGN_MATRIX`) & contrasts (`MISSING_CONTRAST`, `INVALID_CONTRAST_DEFINITION`, `NON_FINITE_CONTRAST_VALUES`)
- Duplicate or inconsistent/invalid participant IDs (`INVALID_SUBJECT_ID`, `DUPLICATE_PARTICIPANT_RECORD`, `INCONSISTENT_PARTICIPANT_ID`) and morphometry anomalies (`MISSING_FREESURFER_STATS`, `IMPLAUSIBLE_CORTICAL_THICKNESS`, `IMPLAUSIBLE_ETIV`).

## 2. Threshold Sources & Report Artifacts
- Motion limits (`mean FD <= 0.5 mm`, `FD > 0.5 mm` spikes `<= 25%`) trace directly to `configs/preprocessing/ds003126.yaml` and Power et al. (2012/2014) pediatric motion conventions; anatomical guards (`0.5–6.0 mm` cortex, `0.7–2.6e6 mm^3` eTIV) serve strictly as corruption/alignment sanity bounds, not universal biological norms.
- `save_reports()` outputs `mri_qc_findings.csv`, `mri_qc_summary.json`, and `mri_qc_summary.md` tagged with explicit `data_provenance`.

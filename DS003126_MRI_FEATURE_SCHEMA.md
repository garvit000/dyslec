# ds003126 MRI Feature Schemas & Leakage Guards (Prompt 9C)

**Modules:** [mri_schemas.py](file:///C:/Users/Alankriti%20Rastogi/Desktop/dyslexia/dyslec/src/dyslec/features/mri_schemas.py), [mri_interface.py](file:///C:/Users/Alankriti%20Rastogi/Desktop/dyslexia/dyslec/src/dyslec/experiments/mri_interface.py)  
**Status:** **`IMPLEMENTED_AND_TESTED_LOCALLY`**

---

## 1. Schema Definitions (`1` Row Per Participant, Target Labels Stored Separately)

| Schema | Metadata Columns | Predictive Feature Prefixes & Units | Join / Isolation Rule |
| :--- | :--- | :--- | :--- |
| **A. Structural MRI (`smri`)** | `subject_id`, `data_provenance`, `eligible_smri`, `missing_feature_count`, `qc_status` | `smri_ct_<hemi>_<roi>_mm` (`mm`), `smri_area_<hemi>_<roi>_mm2` (`mm^2`), `smri_subcort_<struct>_mm3` (`mm^3`), `smri_etiv_mm3` (`mm^3`) | Preserves subjects missing fMRI events (`N=42` historical); deterministic sorted feature order. |
| **B. Task-fMRI (`task_fmri`)** | `subject_id`, `data_provenance`, `eligible_task_fmri`, `n_valid_runs`, `mean_fd_mm`, `missing_feature_count`, `qc_status` | `fmri_<contrast>_<roi>_beta` (or `_z`, contrast beta/z units) | Only `>=1` valid run participants eligible (`N=41` historical); fixed-effects pooled across valid runs. |
| **C. Combined MRI (`combined`)** | Union of eligibility flags, `eligible_combined_mri`, `n_valid_runs`, `mean_fd_mm`, `missing_feature_count`, `qc_status` | Sorted union of verified `smri_*` and `fmri_*` columns | Strict inner join on genuinely overlapping eligible `subject_id`s with matching `data_provenance`. |

## 2. Hard Leakage & Provenance Enforcement
- **Separate Labels (`validate_label_table`):** Feature tables reject `group`, `original_label`, `label`, `target`, `target_label`, `diagnosis`, `dx`, `dyslexic`.
- **Default Synthetic Rejection:** `validate_mri_feature_table(..., allow_synthetic=False)` and `MRIMLExperimentInterface(allow_synthetic_test_only=False)` reject `SYNTHETIC_TEST_ONLY` rows (`SyntheticDataGuardError`). Mixed provenances in one table always fail validation.
- **No Fake Research Tables Saved:** Zero synthetic CSV/Parquet tables were saved into `data/` or `outputs/`.

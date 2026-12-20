# ds003126 Structural MRI Feature Pipeline Documentation (Prompt 9C)

**Module:** [mri_structural.py](file:///C:/Users/Alankriti%20Rastogi/Desktop/dyslexia/dyslec/src/dyslec/features/mri_structural.py)  
**Status:** **`IMPLEMENTED_AND_TESTED_LOCALLY`** (tested via `SYNTHETIC_TEST_ONLY` FreeSurfer stats text fixtures; **`IMPLEMENTED_NOT_VALIDATED_ON_REAL_MRI`**)

---

## 1. Expected Real FreeSurfer Inputs
Per participant (`freesurfer_subject_dir`):
- `stats/lh.aparc.stats` -> `smri_area_lh_<roi>_mm2` (`mm^2`), `smri_ct_lh_<roi>_mm` (`mm`)
- `stats/rh.aparc.stats` -> `smri_area_rh_<roi>_mm2` (`mm^2`), `smri_ct_rh_<roi>_mm` (`mm`)
- `stats/aseg.stats` -> `smri_subcort_<structure>_mm3` (`mm^3`) and `smri_etiv_mm3` (`mm^3`) from `# Measure EstimatedTotalIntraCranialVol`

## 2. Validation, QC & Leakage-Safe `eTIV` Adjustment
1. Checks file existence (`MISSING_FREESURFER_STATS`), valid `sub-*` ID (`INVALID_SUBJECT_ID`), duplicate cohort records, non-finite values (`NON_FINITE_SMRI_FEATURE`), missing expected ROIs, cortical thickness plausibility `[0.5, 6.0] mm`, positive area/subcortical volume, and cranial `eTIV` bounds `[700000, 2600000] mm^3`.
2. Emits **one row per participant**, tracking `eligible_smri`, `missing_feature_count`, `qc_status`, and `data_provenance`.
3. `ETIVResidualizer(BaseEstimator, TransformerMixin)` fits OLS slopes `feature ~ 1 + eTIV` **exclusively on training folds inside `fit(X, y)`** and applies those fixed training parameters to validation/test folds in `transform(X)`.
4. **Limitation:** Real FreeSurfer execution requires an approved Linux/container environment (`BLOCKED_BY_EXTERNAL_DEPENDENCY` locally); volumetric MNI `GM_probseg` fallback extractor (`Family S2`) remains `NOT_IMPLEMENTED`. No synthetic measurements were used as biological data.

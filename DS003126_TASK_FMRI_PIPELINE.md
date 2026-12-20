# ds003126 Task-fMRI Feature Pipeline Documentation (Prompt 9C)

**Module:** [mri_task_fmri.py](file:///C:/Users/Alankriti%20Rastogi/Desktop/dyslexia/dyslec/src/dyslec/features/mri_task_fmri.py)  
**Status:** **`IMPLEMENTED_NOT_VALIDATED_ON_REAL_MRI`** (`nilearn` `NOT_INSTALLED` locally; array/design/GLM/pooling interfaces **`IMPLEMENTED_AND_TESTED_LOCALLY`** via `SYNTHETIC_TEST_ONLY` fixtures)

---

## 1. Architecture & Implemented Safeguards
1. **Strict Input & Events Validation (`MRIQualityController`):** Checks BOLD NIfTI existence, `4D` dimensions, non-singular affine, `_events.tsv` existence/schema/non-negative finite timings, and confounds TSV existence. **Missing `_events.tsv` runs are excluded (`MISSING_EVENTS_FILE`); task timings are never fabricated.**
2. **Confound Extraction (`select_and_validate_confounds`):** Extracts `6` rigid-body motion parameters (`trans_{x,y,z}`, `rot_{x,y,z}`), optional Friston `24`-parameter expansions (`_derivative1`, `_power2`, `_derivative1_power2`), `a_comp_cor_*` physiological components (up to `max_acompcor=5`), and `cosine_*` high-pass drift terms; validates against `max_mean_fd_mm <= 0.5 mm` and `max_fd_outlier_pct <= 25.0%`.
3. **Design Matrix & Contrast Validation (`build_validated_design_matrix`, `fit_roi_glm_and_contrast`):** Uses `nilearn.glm.first_level.make_first_level_design_matrix` when `nilearn` is installed (`HAS_NILEARN`), with a deterministic SciPy Glover double-gamma HRF convolution path for local interface testing; checks finite values, required condition regressors, matrix rank (`rank >= ncols`), and contrast weights before computing contrast betas and variances.
4. **Participant-Level Fixed-Effects Aggregation (`aggregate_valid_runs_fixed_effects`):** Combines **only QC-passing runs** per participant via inverse-variance weighting `w_i = 1 / var_i`, producing **one feature record per participant** (`n_valid_runs`, `eligible_task_fmri`, excluded-run log).

## 2. Offline Limitation
- Direct volumetric NIfTI -> atlas ROI time-series extraction (`nilearn.maskers.NiftiLabelsMasker` on `space-MNI152NLin2009cAsym_res-2_desc-preproc_bold.nii.gz`) cannot execute locally without `nilearn` (`BLOCKED_BY_EXTERNAL_DEPENDENCY`) and real `fMRIPrep` derivatives. Synthetic ROI arrays test software math only and are **never** interpreted as brain activity.

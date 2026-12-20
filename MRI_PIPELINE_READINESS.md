# ds003126 MRI Pipeline Readiness Audit (Prompt 9E)

**Date:** 2026-12-20 | **Regression Status:** **`64 passed in 71.28s`**

---

## 1. Component-Level Readiness Audit

| Stage | Module(s) | Status Label | Notes |
| :--- | :--- | :---: | :--- |
| **BIDS & Cohort Eligibility (`N=58`, `6` missing runs)** | `datasets.validator`, `preprocessing.ds003126`, `preprocessing.colab_mri` | **`IMPLEMENTED_NOT_VALIDATED_ON_REAL_MRI`** | Software & synthetic tests pass; raw `ds003126` stays off local Windows disk by design. |
| **MRI Preprocessing (`fMRIPrep 24.1.1` + `FreeSurfer`)** | `preprocessing.fmriprep_runner`, `automation.clients` (`NSGRestClient`), `kaggle_mri.py` | **`BLOCKED`** | Local Docker/Apptainer unavailable (`12.07 GB` free disk); standard Kaggle/Colab block nested containers; live NSG-R awaiting user registration credentials. |
| **BOLD-to-ROI & Tissue Mask Bridge** | [mri_roi_masker.py](file:///C:/Users/Alankriti%20Rastogi/Desktop/dyslexia/dyslec/src/dyslec/features/mri_roi_masker.py) (`extract_masked_roi_timeseries`) | **`IMPLEMENTED_AND_TESTED`** | Uses `nilearn.maskers.NiftiLabelsMasker` when `nilearn` is installed and `nibabel`/`numpy` masked ROI mean intersection (`atlas & brain_mask`); detects shape mismatch & empty masks (`EMPTY_OR_SMALL_ROI_MASK`). |
| **Volumetric `S2` GM Probability Fallback** | `extract_volumetric_gm_roi_summaries` + `smri_gmprob_*` schema | **`IMPLEMENTED_AND_TESTED`** | Extracts ROI GM density inside `desc-brain_mask` when FreeSurfer surface stats are unavailable. |
| **Structural (`aparc`/`aseg`/`eTIV`) & `ETIVResidualizer`** | [mri_structural.py](file:///C:/Users/Alankriti%20Rastogi/Desktop/dyslexia/dyslec/src/dyslec/features/mri_structural.py) | **`IMPLEMENTED_AND_TESTED`** | Tested on synthetic FreeSurfer text fixtures; real derivatives **`IMPLEMENTED_NOT_EXECUTED`**. |
| **Task-fMRI Design / GLM / Fixed-Effects Pooling** | [mri_task_fmri.py](file:///C:/Users/Alankriti%20Rastogi/Desktop/dyslexia/dyslec/src/dyslec/features/mri_task_fmri.py) | **`IMPLEMENTED_AND_TESTED`** | Automatically invokes `extract_masked_roi_timeseries` when BOLD+mask+atlas paths provided; real `ds003126` GLM **`IMPLEMENTED_NOT_EXECUTED`**. |
| **MRI QC & Strict Feature Schemas / Guarded ML Interface** | `mri_qc.py`, `mri_schemas.py`, `mri_interface.py` | **`IMPLEMENTED_AND_TESTED`** | Rejects `SYNTHETIC_TEST_ONLY` by default (`SyntheticDataGuardError`); enforces 1-row/subject & separate labels. |
| **Exploratory Functional Connectivity (`Family F2`)** | Deferred design in `DS003126_FEATURE_EXTRACTION_PLAN.md` | **`NOT_IMPLEMENTED`** | Intentionally deferred until primary `S1`/`F1` derivatives pass QC. |

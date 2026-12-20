# ds003126 Prompt 9C Offline Implementation Report

**Research Title:** *Advancing Early Detection of Dyslexia by Leveraging AI and Neuroimaging for Enhanced Diagnosis*  
**Date:** 2026-12-20 | **Code Commit:** `c2553a5` | **Stage Scope:** Offline Software Engineering & Synthetic Validation Only

> **Scientific Honesty Statement:** No real `ds003126` MRI scans were downloaded or processed, neither `fMRIPrep` nor `FreeSurfer` has been executed, no MRI dyslexia classification model was trained, and **no MRI scientific results have been generated**. All tests executed in Prompt 9C used deterministic `SYNTHETIC_TEST_ONLY` fixtures solely to validate software logic, schemas, QC rules, and leakage-prevention guards.

---

## 1. End-to-End MRI Pipeline Status Matrix

| Pipeline Component | Module(s) | Status Label | Notes |
| :--- | :--- | :---: | :--- |
| **BIDS Ingest & Eligibility** | `dyslec.datasets.validator`, `dyslec.preprocessing.ds003126`, `scripts/acquire_ds003126.py`, `scripts/audit_ds003126_cohort.py` | **`IMPLEMENTED_NOT_VALIDATED_ON_REAL_MRI`** | Software & synthetic tests pass; raw `ds003126` BIDS files absent locally. |
| **`fMRIPrep 24.1.1` / `FreeSurfer` Runner** | `dyslec.preprocessing.fmriprep_runner`, `dyslec.preprocessing.colab_mri`, `notebooks/mri/DS003126_Colab_Environment_and_Preprocessing_Pilot.ipynb` | **`BLOCKED_BY_EXTERNAL_DEPENDENCY`** | Docker daemon inaccessible, Apptainer/FreeSurfer/`fMRIPrep` absent locally (`11.62 GB` free disk). |
| **MRI Quality-Control Framework** | [mri_qc.py](file:///C:/Users/Alankriti%20Rastogi/Desktop/dyslexia/dyslec/src/dyslec/preprocessing/mri_qc.py) (`MRIQualityController`) | **`IMPLEMENTED_AND_TESTED_LOCALLY`** | Tested on synthetic BIDS/NIfTI/events/confounds/design/contrast/schema edge cases (`SYNTHETIC_TEST_ONLY`); awaits real derivatives (`IMPLEMENTED_NOT_VALIDATED_ON_REAL_MRI`). |
| **Structural MRI Feature Extraction & `ETIVResidualizer`** | [mri_structural.py](file:///C:/Users/Alankriti%20Rastogi/Desktop/dyslexia/dyslec/src/dyslec/features/mri_structural.py) | **`IMPLEMENTED_AND_TESTED_LOCALLY`** | Pure-Python `aparc`/`aseg`/`eTIV` parser + fold-local OLS `ETIVResidualizer`; MNI volumetric GM probability extractor (`S2` fallback) remains `NOT_IMPLEMENTED`. |
| **Task-fMRI Feature Extraction** | [mri_task_fmri.py](file:///C:/Users/Alankriti%20Rastogi/Desktop/dyslexia/dyslec/src/dyslec/features/mri_task_fmri.py) | **`IMPLEMENTED_NOT_VALIDATED_ON_REAL_MRI`** | Native events/confounds/design/GLM/fixed-effects pooling tested locally on arrays; `nilearn` NIfTI voxel/atlas masking unexecuted (`nilearn` `NOT_INSTALLED` locally; `FirstLevelModel` spatial masking awaiting derivatives). |
| **MRI Feature Schemas & Combined Guard** | [mri_schemas.py](file:///C:/Users/Alankriti%20Rastogi/Desktop/dyslexia/dyslec/src/dyslec/features/mri_schemas.py) | **`IMPLEMENTED_AND_TESTED_LOCALLY`** | Enforces `1`-row/participant uniqueness, provenance separation, forbidden target checks, and overlapping-ID-only combined merge. |
| **Guarded Future MRI ML Interface** | [mri_interface.py](file:///C:/Users/Alankriti%20Rastogi/Desktop/dyslexia/dyslec/src/dyslec/experiments/mri_interface.py) | **`IMPLEMENTED_AND_TESTED_LOCALLY`** | Rejects `SYNTHETIC_TEST_ONLY` by default (`SyntheticDataGuardError`); integrates fold-local imputation, `eTIV` residualization, correlation filter, scaling, `SelectKBest`, and `ParticipantSplitManager`. |
| **MRI Dyslexia Model Training & Statistical Evaluation** | *(Future Stage)* | **`FUTURE_RESEARCH_WORK`** | Intentionally not executed without real `fMRIPrep` derivatives. |
| **Volumetric `S2` GM Probseg & Exploratory `F2` Connectivity Extractors** | *(Planned in 9A)* | **`NOT_IMPLEMENTED`** | Documented in Prompt 9A (`NiftiLabelsMasker` on real `GM_probseg` / residualized BOLD); deferred until real `nilearn` + `fMRIPrep` derivatives exist. |

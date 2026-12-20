# Project Status

**Repository:** `https://github.com/garvit000/dyslec`  
**Updated:** 2026-12-20  
**Research Title:** *Advancing Early Detection of Dyslexia by Leveraging AI and Neuroimaging for Enhanced Diagnosis*

---

## 1. Three-Track Status Summary

- **Track A (`ETDD70` Complementary Child Eye-Tracking):** **FROZEN & VALIDATED (Prompts 7A, 8A, 8B, 8C Complete).** `E4` nested model selection `0.8345 ± 0.1517` Bal. Acc (`0.8286` pooled, `0.9050` fold-mean ROC-AUC); fixed `E4` `LogisticRegression` `0.8762 ± 0.0877`; `T4` primary contributor (`38.1–38.9%` SHAP share); `20`-perm pilot `p=0.0476` (confirmatory `1,000` perms deferred to HPC/cloud).
- **Track B (`ds003126` Primary Child Neuroimaging):** **Prompts 9A, 9B & 9C Complete (`57 / 57` Tests Pass Locally on `SYNTHETIC_TEST_ONLY` Fixtures); Real `fMRIPrep` & Neuroimaging Features `BLOCKED_BY_EXTERNAL_DEPENDENCY` / `FUTURE_RESEARCH_WORK`.**
  - Built 15-section Colab notebook ([notebooks/mri/DS003126_Colab_Environment_and_Preprocessing_Pilot.ipynb](file:///C:/Users/Alankriti%20Rastogi/Desktop/dyslexia/dyslec/notebooks/mri/DS003126_Colab_Environment_and_Preprocessing_Pilot.ipynb)), Colab/MRI preflight module (`colab_mri.py`), central MRI QC (`mri_qc.py`), sMRI/eTIV (`mri_structural.py`), task-fMRI (`mri_task_fmri.py`), strict feature schemas (`mri_schemas.py`), and `SYNTHETIC_TEST_ONLY`-guarded ML interface (`mri_interface.py`).
  - **No real `ds003126` MRI scans downloaded/processed and no MRI classification results generated** (`11.62 GB` free disk, Docker daemon inaccessible, `apptainer`/`fmriprep`/`FreeSurfer`/`nilearn` unavailable locally).
- **Track C (`taran_2024` Resting-State Connectivity):** **BLOCKED_PENDING_PERMISSION.** Guarded stub preserved.
- **Legacy `model/` (`Confused-EEG`):** Preserved untouched.

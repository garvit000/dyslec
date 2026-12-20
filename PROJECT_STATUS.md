# Project Status

**Repository:** `https://github.com/garvit000/dyslec`  
**Updated:** 2026-12-20  
**Research Title:** *Advancing Early Detection of Dyslexia by Leveraging AI and Neuroimaging for Enhanced Diagnosis*

---

## 1. Three-Track Status Summary

- **Track A (`ETDD70` Complementary Child Eye-Tracking):** **FROZEN & VALIDATED (Prompts 7A, 8A, 8B, 8C Complete).** `E4` nested model selection `0.8345 ± 0.1517` Bal. Acc (`0.8286` pooled, `0.9050` fold-mean ROC-AUC); fixed `E4` `LogisticRegression` `0.8762 ± 0.0877`; `T4` primary contributor (`38.1–38.9%` SHAP share); `20`-perm pilot `p=0.0476` (confirmatory `1,000` perms deferred to HPC/cloud).
- **Track B (`ds003126` Primary Child Neuroimaging):** **Revised Prompt 9C (Kaggle-First Zero-Budget Cloud Workflow) Ready Locally (`61 / 61` Tests Pass); Live Kaggle Session & Containerized `fMRIPrep` Awaiting Git Push + NSG/HPC Container Access.**
  - Added Kaggle zero-budget config (`configs/environments/kaggle.yaml`), diagnostics/storage/recovery manager (`src/dyslec/preprocessing/kaggle_mri.py`), and `4` modular Kaggle notebooks (`Kaggle_Runtime_Diagnostics.ipynb`, `DS003126_Kaggle_Real_Data_Pilot.ipynb`, `DS003126_Kaggle_Batch_Processing.ipynb`, `DS003126_Kaggle_Feature_Extraction.ipynb`), while preserving all offline `9C` (`c2553a5`) and `9B` (`19a4e0d`) work.
  - **No real `ds003126` MRI scans stored/downloaded locally and no MRI research models trained.** Nested Docker/Apptainer is blocked inside Kaggle/Colab Free (`BLOCKED_BY_EXTERNAL_DEPENDENCY`), designating **Neuroscience Gateway (`nsgportal.org`)** / Apptainer HPC for heavy preprocessing and **Kaggle** (`/kaggle/tmp` scratch + `/kaggle/working <= 20 GB`) for real OpenNeuro verification, downstream features, and nested CV.
- **Track C (`taran_2024` Resting-State Connectivity):** **BLOCKED_PENDING_PERMISSION.** Guarded stub preserved.
- **Legacy `model/` (`Confused-EEG`):** Preserved untouched.

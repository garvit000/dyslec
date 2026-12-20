# Project Status

**Repository:** `https://github.com/garvit000/dyslec`  
**Updated:** 2026-12-20  
**Research Title:** *Advancing Early Detection of Dyslexia by Leveraging AI and Neuroimaging for Enhanced Diagnosis*

---

## 1. Three-Track Status Summary

- **Track A (`ETDD70` Complementary Child Eye-Tracking):** **FROZEN & VALIDATED (Prompts 7A, 8A, 8B, 8C Complete).** `E4` nested model selection `0.8345 ± 0.1517` Bal. Acc (`0.8286` pooled, `0.9050` fold-mean ROC-AUC); fixed `E4` `LogisticRegression` `0.8762 ± 0.0877`; `T4` primary contributor (`38.1–38.9%` SHAP share); `20`-perm pilot `p=0.0476` (confirmatory `1,000` perms deferred to HPC/cloud).
- **Track B (`ds003126` Primary Child Neuroimaging):** **Prompt 9E Antigravity Execution Controller, API Clients & BOLD-ROI Masking Bridge Complete (`64 / 64` Tests Pass); Live Cloud Jobs `AUTHENTICATION_REQUIRED` / `EXTERNAL_APPROVAL_REQUIRED`.**
  - Implemented `src/dyslec/automation/` (`AntigravityExecutionController`, `GitHubSyncClient`, `KaggleAPIClient`, `NSGRestClient`) + CLI (`scripts/antigravity_controller.py` `doctor` & `verify-etdd70`: **`VERIFIED_AND_WORKING`**).
  - Implemented missing BOLD-to-ROI masking & `S2` GM probability bridges (`src/dyslec/features/mri_roi_masker.py`) integrated into `TaskFMRIFeatureExtractor`.
  - **Zero unapproved remote jobs or downloads executed;** awaiting explicit `git push origin main` approval plus local Kaggle API & NSG-R environment credentials before live pilot dispatch.
- **Track C (`taran_2024` & Prompt 9D Third Dataset Audit):** **`taran_2024` remains `BLOCKED_PENDING_PERMISSION`.** Prompt 9D API verification evaluated `10` candidates: identified `OpenNeuro ds005577` (`70` adults, `CC0`, `42.853 GB`) as primary adult MRI benchmark and `ds004786` (`40` adults, `CC0`, `31.683 GB`) as backup, while recommending **proceeding primarily with existing pediatric cohorts (`ETDD70` + `ds003126`)** because all verified open third candidates are adult or lack valid controls/labels/licences (`THIRD_DATASET_VERIFICATION_REPORT.md`).
- **Legacy `model/` (`Confused-EEG`):** Preserved untouched.

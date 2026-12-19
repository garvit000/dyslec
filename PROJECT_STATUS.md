# Project Status

**Repository:** `https://github.com/garvit000/dyslec`  
**Updated:** 2026-12-19  
**Research Title:** *Advancing Early Detection of Dyslexia by Leveraging AI and Neuroimaging for Enhanced Diagnosis*

---

## 1. Three-Track Status Summary

- **Track A (`ETDD70` Complementary Child Eye-Tracking):** **FROZEN & VALIDATED (Prompts 7A, 8A, 8B, 8C Complete).** `E4` nested model selection `0.8345 ± 0.1517` Bal. Acc (`0.8286` pooled, `0.9050` fold-mean ROC-AUC); fixed `E4` `LogisticRegression` `0.8762 ± 0.0877`; `T4` primary contributor (`38.1–38.9%` SHAP share); `20`-perm pilot `p=0.0476` (confirmatory `1,000` perms deferred to HPC/cloud).
- **Track B (`ds003126` Primary Child Neuroimaging):** **Prompt 9A Verification, Backend Audit & Execution Planning COMPLETE; Awaiting Approved HPC / Cloud Environment for Prompt 9B Pilot.**
  - Local clone lacks `data/raw/ds003126/`, `FreeSurfer`, `fMRIPrep`, and sufficient disk (`11.78 GB` free).
  - Backend runners (`fmriprep_runner.py`, `StorageManager`, `ds003126.py`), preprocessing/feature/experimental designs, and multimodal independence audit (`0` participant correspondence with `ETDD70`) are verified and tested (`48 / 48` tests pass).
- **Track C (`taran_2024` Resting-State Connectivity):** **BLOCKED_PENDING_PERMISSION.** Guarded stub preserved.
- **Legacy `model/` (`Confused-EEG`):** Preserved untouched.

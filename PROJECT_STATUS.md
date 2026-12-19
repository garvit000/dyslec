# Project Status

**Repository:** `https://github.com/garvit000/dyslec`  
**Updated:** 2026-12-19  
**Research Title:** *Advancing Early Detection of Dyslexia by Leveraging AI and Neuroimaging for Enhanced Diagnosis*

---

## 1. Three-Track Status Summary

- **Track A (`ETDD70` Complementary Child Eye-Tracking):** **FROZEN & VALIDATED (Prompts 7A, 8A, 8B, 8C Complete).** `E4` nested model selection `0.8345 ± 0.1517` Bal. Acc (`0.8286` pooled, `0.9050` fold-mean ROC-AUC); fixed `E4` `LogisticRegression` `0.8762 ± 0.0877`; `T4` primary contributor (`38.1–38.9%` SHAP share); `20`-perm pilot `p=0.0476` (confirmatory `1,000` perms deferred to HPC/cloud).
- **Track B (`ds003126` Primary Child Neuroimaging):** **Prompt 9A & 9B Workspace, Gates & Readiness Audit COMPLETE; Live Container Pilot `BLOCKED` on Unprivileged Colab / Local Windows (Awaiting Approved Container-Capable Linux VM or HPC).**
  - Built 15-section Colab notebook ([notebooks/mri/DS003126_Colab_Environment_and_Preprocessing_Pilot.ipynb](file:///C:/Users/Alankriti%20Rastogi/Desktop/dyslexia/dyslec/notebooks/mri/DS003126_Colab_Environment_and_Preprocessing_Pilot.ipynb)), tested Colab/MRI preflight & pilot validation module (`src/dyslec/preprocessing/colab_mri.py`), and added explicit `confirm_download` / Colab path CLI support to `scripts/acquire_ds003126.py` and `scripts/audit_ds003126_cohort.py`.
  - Backend runners, gates, and regression tests verified (`54 / 54` tests pass in `pytest -q`); live raw `ds003126` validation & `fMRIPrep` pilot remain `NOT RUN` / `BLOCKED` locally (`11.62 GB` free disk, `Docker` daemon inaccessible, `apptainer` absent; standard Colab lacks Docker/Apptainer daemon).
- **Track C (`taran_2024` Resting-State Connectivity):** **BLOCKED_PENDING_PERMISSION.** Guarded stub preserved.
- **Legacy `model/` (`Confused-EEG`):** Preserved untouched.

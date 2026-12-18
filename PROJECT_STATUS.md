# Project Status

**Repository:** `https://github.com/garvit000/dyslec`  
**Updated:** 2026-12-18  
**Research Title:** *Advancing Early Detection of Dyslexia by Leveraging AI and Neuroimaging for Enhanced Diagnosis*

---

## 1. Three-Track Status Summary

- **Track A (`ETDD70` Complementary Child Eye-Tracking):**
  - **Prompt 7A Model Training & Nested CV COMPLETE** (`E4` nested model selection: `0.8345 ± 0.1517` balanced accuracy, `0.9050` ROC-AUC; `E4` `LogisticRegression`: `0.8762 ± 0.0877`).
  - **Prompt 8B Advanced Evaluation COMPLETE** (`Exp A` simple baselines `0.827–0.879`; `Exp B` 7-way task ablation showing `T4` as primary driver; `Exp C` fold-local feature reduction `K=5–25` + stability; `Exp D` sensitivity, learning curves & calibration; `2,000`-resample bootstrap CIs & Holm–Bonferroni paired tests).
  - **Prompt 8A (SHAP explainability & participant-level label permutation testing):** **Pending / Not Yet Executed.**
- **Track B (`ds003126` Primary Child Neuroimaging):** **Awaiting HPC / Cloud Environment.** Portable Docker/Apptainer pilot (`sub-047EPKL011005`) and batch runners ready (`41` task-fMRI, `42` sMRI, `16` exploratory `SpD`). No Docker or FreeSurfer installed locally.
- **Track C (`taran_2024` Resting-State Connectivity):** **BLOCKED_PENDING_PERMISSION.** Guarded stub preserved.
- **Legacy `model/` (`Confused-EEG`):** Preserved untouched.

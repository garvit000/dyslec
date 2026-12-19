# Project Status

**Repository:** `https://github.com/garvit000/dyslec`  
**Updated:** 2026-12-19  
**Research Title:** *Advancing Early Detection of Dyslexia by Leveraging AI and Neuroimaging for Enhanced Diagnosis*

---

## 1. Three-Track Status Summary

- **Track A (`ETDD70` Complementary Child Eye-Tracking):**
  - **Prompt 7A Model Training & Nested CV COMPLETE** (`E4` nested model selection: `0.8345 ± 0.1517` balanced accuracy, `0.9050` ROC-AUC; `E4` `LogisticRegression`: `0.8762 ± 0.0877`).
  - **Prompt 8B Advanced Evaluation COMPLETE** (Simple baselines `0.827–0.879`, 7-way task ablation, fold-local feature reduction, robustness/calibration, bootstrap CIs & Holm–Bonferroni paired tests, final audit passed).
  - **Prompt 8A Explainability, Stability & Label Permutation Pilot COMPLETE** (`Exp A` SHAP: `T4` largest share `0.3808–0.3889`; `Exp B` cross-fold stability & held-out permutation importance `ρ=0.5044–0.6788`; `Exp C` `20`-permutation full nested pilot `0/20` ≥ `0.8345`, null mean `0.4830 ± 0.0599`, pilot `p=0.0476`; `1,000`-permutation confirmatory scaling deferred to HPC/cloud).
- **Track B (`ds003126` Primary Child Neuroimaging):** **Awaiting HPC / Cloud Environment.** Portable Docker/Apptainer pilot (`sub-047EPKL011005`) and batch runners ready (`41` task-fMRI, `42` sMRI, `16` exploratory `SpD`). No Docker or FreeSurfer installed locally.
- **Track C (`taran_2024` Resting-State Connectivity):** **BLOCKED_PENDING_PERMISSION.** Guarded stub preserved.
- **Legacy `model/` (`Confused-EEG`):** Preserved untouched.

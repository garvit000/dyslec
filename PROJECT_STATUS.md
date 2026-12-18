# Project Status

**Repository:** `https://github.com/garvit000/dyslec`  
**Updated:** 2026-12-18  
**Research Title:** *Advancing Early Detection of Dyslexia by Leveraging AI and Neuroimaging for Enhanced Diagnosis*

---

## 1. Three-Track Status Summary

- **Track A (`ETDD70` Complementary Child Eye-Tracking):** **Prompt 7A Model Training, Nested CV & Hyperparameter Optimisation COMPLETE.** Executed `30` fixed configurations (`E1`–`E5` × `6` models) + `E4` nested model selection (`5×3` `StratifiedGroupKFold`, `70` participants: `35` dyslexic / `35` non-dyslexic). Prespecified `E4` nested model selection achieved `0.8345 ± 0.1517` outer balanced accuracy (`0.8759` pooled ROC-AUC); `E4` `logistic_regression` achieved `0.8762 ± 0.0877` (`0.9184` pooled ROC-AUC). Awaiting approval for **Prompt 8A** (SHAP, label permutation testing, final synthesis).
- **Track B (`ds003126` Primary Child Neuroimaging):** **Awaiting HPC / Cloud Environment.** Portable Docker/Apptainer pilot (`sub-047EPKL011005`) and batch runners ready (`41` task-fMRI, `42` sMRI, `16` exploratory `SpD`). No Docker or FreeSurfer installed locally.
- **Track C (`taran_2024` Resting-State Connectivity):** **BLOCKED_PENDING_PERMISSION.** Guarded stub preserved.
- **Legacy `model/` (`Confused-EEG`):** Preserved untouched.

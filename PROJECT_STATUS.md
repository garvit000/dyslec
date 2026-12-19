# Project Status

**Repository:** `https://github.com/garvit000/dyslec`  
**Updated:** 2026-12-19  
**Research Title:** *Advancing Early Detection of Dyslexia by Leveraging AI and Neuroimaging for Enhanced Diagnosis*

---

## 1. Three-Track Status Summary

- **Track A (`ETDD70` Complementary Child Eye-Tracking):** **ALL STAGES THROUGH PROMPT 8C COMPLETE & AUDITED.**
  - **Prompt 7A:** `E4` nested model selection `0.8345 ± 0.1517` Bal. Acc (`0.8286` pooled, `0.9050` fold-mean ROC-AUC); `E4` fixed `LogisticRegression` `0.8762 ± 0.0877` (`0.9384` fold-mean / `0.9184` pooled ROC-AUC).
  - **Prompt 8B:** Simple baselines (`0.827–0.879`), `7`-way task ablation (`T4` primary driver), fold-local feature reduction, robustness/calibration, `2,000`-resample bootstrap CIs & Holm–Bonferroni tests (`p=0.0081` vs. dummy).
  - **Prompt 8A:** Held-out SHAP (`T4` share `38.1–38.9%`), `30`-repeat permutation importance & stability, `20`-permutation full nested pilot (`0/20` ≥ `0.8345`, null mean `0.4830 ± 0.0599`, pilot `p=0.0476`; `1,000` perms deferred to HPC/cloud).
  - **Prompt 8C:** Full architecture, dependency (`pyarrow>=14.0` added to `pyproject.toml`), artifact immutability, ROC-AUC reconciliation, and `46 / 46` regression test audit **PASSED**.
- **Track B (`ds003126` Primary Child Neuroimaging):** **Awaiting HPC / Cloud Environment.** Portable Docker/Apptainer pilot (`sub-047EPKL011005`) and batch runners verified ready (`dry_run` tested). No Docker or FreeSurfer installed locally.
- **Track C (`taran_2024` Resting-State Connectivity):** **BLOCKED_PENDING_PERMISSION.** Guarded stub preserved.
- **Legacy `model/` (`Confused-EEG`):** Preserved untouched.

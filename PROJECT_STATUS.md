# Project Status

**Repository:** `https://github.com/garvit000/dyslec`  
**Updated:** 2026-12-20  
**Research Title:** *Advancing Early Detection of Dyslexia by Leveraging AI and Neuroimaging for Enhanced Diagnosis*

---

## 1. Three-Track Status Summary

- **Track A (`ETDD70` Complementary Child Eye-Tracking):** **FROZEN & VALIDATED (Prompts 7A, 8A, 8B, 8C Complete).** `E4` nested model selection `0.8345 ± 0.1517` Bal. Acc (`0.8286` pooled, `0.9050` fold-mean ROC-AUC); fixed `E4` `LogisticRegression` `0.8762 ± 0.0877`; `T4` primary contributor (`38.1–38.9%` SHAP share); `20`-perm pilot `p=0.0476` (confirmatory `1,000` perms deferred to HPC/cloud).
- **Track B (`ds003126` Primary Child Neuroimaging):** **Prompt 10A Auth & Compute Readiness Audit Complete (`72 / 72` Tests Pass); Pilot Execution Paused Safely (`AUTHENTICATION_REQUIRED`).**
  - Live API probes confirmed: `NSG-R` `/tool` (`23` public REST tools) currently omits `FREESURF_EXPANSE`/`FMRIPREP`, whereas **Brainlife.io** (`200 OK`, zero-cost NIH/NSF academic cloud, local `npm` present) hosts containerized **`app-fmriprep`** and **`app-freesurfer`** (`BrainlifeClient` added to `src/dyslec/automation/clients.py`).
  - Live `ds003126 v1.4.0` manifest (`MRI_PARTICIPANT_MANIFEST.csv`: `58` subjects, `42` sMRI, `41` task-fMRI, `0` fmaps, `SliceTiming` absent) is committed; real pilot (`sub-047EPKL011005`) awaits external Brainlife/Kaggle/GitHub user credentials (`PROMPT_10A_READINESS_AND_AUTH_REPORT.md`).
- **Track C (`taran_2024` & Prompt 9D Third Dataset Audit):** **`taran_2024` remains `BLOCKED_PENDING_PERMISSION`.** Prompt 9D API verification evaluated `10` candidates: identified `OpenNeuro ds005577` (`70` adults, `CC0`, `42.853 GB`) as primary adult MRI benchmark and `ds004786` (`40` adults, `CC0`, `31.683 GB`) as backup, while recommending **proceeding primarily with existing pediatric cohorts (`ETDD70` + `ds003126`)** because all verified open third candidates are adult or lack valid controls/labels/licences (`THIRD_DATASET_VERIFICATION_REPORT.md`).
- **Legacy `model/` (`Confused-EEG`):** Preserved untouched.

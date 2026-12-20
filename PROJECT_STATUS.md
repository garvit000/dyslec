# Project Status

**Repository:** `https://github.com/garvit000/dyslec`  
**Updated:** 2026-12-20  
**Research Title:** *Advancing Early Detection of Dyslexia by Leveraging AI and Neuroimaging for Enhanced Diagnosis*

---

## 1. Three-Track Status Summary

- **Track A (`ETDD70` Complementary Child Eye-Tracking):** **FROZEN & VALIDATED (Prompts 7A, 8A, 8B, 8C Complete).** `E4` nested model selection `0.8345 ± 0.1517` Bal. Acc (`0.8286` pooled, `0.9050` fold-mean ROC-AUC); fixed `E4` `LogisticRegression` `0.8762 ± 0.0877`; `T4` primary contributor (`38.1–38.9%` SHAP share); `20`-perm pilot `p=0.0476` (confirmatory `1,000` perms deferred to HPC/cloud).
- **Track B (`ds003126` Primary Child Neuroimaging):** **Prompt 10B Live Brainlife & Pilot Readiness Complete; GitHub Synced (`7f264b5`); Pilot Execution Paused Safely (`BLOCKED` — Brainlife Auth & Upload Approval Required).**
  - Synchronized local `main` to `origin/main` via `HTTP/1.1` (`ahead=0, behind=0`).
  - Verified live Brainlife Warehouse metadata + `app-fmriprep` script: `5c61c69f14027a01b14adcb3` (`fMRIPrep - Volume Output`, `nipreps/fmriprep:24.1.1` on `quartz @ IU`/`slurm147`, `aroma=False` enforced) and `5fe1056057aacd480f2f8e48` (`Freesurfer 7.1.1`, replacing deprecated `58c56d92e13a50849b258801`).
  - Re-verified `ds003126 v1.4.0` (`58` subjects, `42` sMRI, `41` task-fMRI, pilot `sub-047EPKL011005` `11` files / `68.36 MB`, `0` fmaps, `SliceTiming` absent). Real preprocessing remains **`NOT_EXECUTED`** (`0` subjects processed, `0` derivatives) pending `npm install -g brainlife` + `bl login` and user upload/job approval ([PROMPT_10B_FINAL_EXECUTION_REPORT.md](file:///C:/Users/Alankriti%20Rastogi/Desktop/dyslexia/dyslec/PROMPT_10B_FINAL_EXECUTION_REPORT.md)).
- **Track C (`taran_2024` & Prompt 9D Third Dataset Audit):** **`taran_2024` remains `BLOCKED_PENDING_PERMISSION`.** Prompt 9D API verification evaluated `10` candidates: identified `OpenNeuro ds005577` (`70` adults, `CC0`, `42.853 GB`) as primary adult MRI benchmark and `ds004786` (`40` adults, `CC0`, `31.683 GB`) as backup, while recommending **proceeding primarily with existing pediatric cohorts (`ETDD70` + `ds003126`)** because all verified open third candidates are adult or lack valid controls/labels/licences (`THIRD_DATASET_VERIFICATION_REPORT.md`).
- **Legacy `model/` (`Confused-EEG`):** Preserved untouched.

# Project Status

**Repository:** `https://github.com/garvit000/dyslec`  
**Updated:** 2026-12-20  
**Research Title:** *Advancing Early Detection of Dyslexia by Leveraging AI and Neuroimaging for Enhanced Diagnosis*

---

## 1. Three-Track Status Summary

- **Track A (`ETDD70` Complementary Child Eye-Tracking):** **FROZEN & VALIDATED (Prompts 7A, 8A, 8B, 8C Complete).** `E4` nested model selection `0.8345 ± 0.1517` Bal. Acc (`0.8286` pooled, `0.9050` fold-mean ROC-AUC); fixed `E4` `LogisticRegression` `0.8762 ± 0.0877`; `T4` primary contributor (`38.1–38.9%` SHAP share); `20`-perm pilot `p=0.0476` (confirmatory `1,000` perms deferred to HPC/cloud).
- **Track B (`ds003126` Primary Child Neuroimaging):** **Prompt 10C Pilot Authorization & Pre-Flight Verification Complete (`BLOCKED` at Brainlife Auth & Explicit Upload/Submit Gate).**
  - Re-verified live Brainlife `app-fmriprep` (`5c61c69f14027a01b14adcb3`, `nipreps/fmriprep:24.1.1`, `aroma=False`) and OpenNeuro `ds003126 v1.4.0` pilot `sub-047EPKL011005` (`11` expected files, `68.36 MB`, `12.79 GB` free local disk, `storage_ok=True`).
  - Added `BrainlifeClient.inspect_account_eligibility()`, `prompt10c_mri.py`, and `scripts/run_prompt10c_pilot.py`; real pilot execution remains **`NOT_EXECUTED`** (`0` participants processed, `0` derivatives generated, `cohort_scaleup_authorized=False`) awaiting `npm install -g brainlife` + `bl login --ttl 7`, `--project-id`, and explicit upload/job confirmations ([PROMPT_10C_PILOT_EXECUTION_REPORT.md](file:///C:/Users/Alankriti%20Rastogi/Desktop/dyslexia/dyslec/PROMPT_10C_PILOT_EXECUTION_REPORT.md)).
- **Track C (`taran_2024` & Prompt 9D Third Dataset Audit):** **`taran_2024` remains `BLOCKED_PENDING_PERMISSION`.** Prompt 9D API verification evaluated `10` candidates: identified `OpenNeuro ds005577` (`70` adults, `CC0`, `42.853 GB`) as primary adult MRI benchmark and `ds004786` (`40` adults, `CC0`, `31.683 GB`) as backup, while recommending **proceeding primarily with existing pediatric cohorts (`ETDD70` + `ds003126`)** because all verified open third candidates are adult or lack valid controls/labels/licences (`THIRD_DATASET_VERIFICATION_REPORT.md`).
- **Legacy `model/` (`Confused-EEG`):** Preserved untouched.

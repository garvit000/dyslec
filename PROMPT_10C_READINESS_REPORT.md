# Prompt 10C Readiness Report (Post-Migration)

**Research Title:** *Advancing Early Detection of Dyslexia by Leveraging AI and Neuroimaging for Enhanced Diagnosis*  
**Date:** 2026-12-22 | **Latest Stage:** Prompt 10C Preflight & Auth Gate (`59ccb55`)

---

## 1. Original Objectives of Prompt 10C (Recovered from `PROMPT_10C_PILOT_EXECUTION_REPORT.md` & `prompt10c_mri.py`)

1. Verify Brainlife CLI (`bl`) and live JWT token (`bl login --ttl 7`).
2. Verify authenticated Brainlife account compute eligibility, accessible projects, and quotas (`inspect_account_eligibility()`).
3. Verify live Brainlife `app-fmriprep` (`5c61c69f14027a01b14adcb3`, `nipreps/fmriprep:24.1.1`, `aroma=False`) and OpenNeuro `ds003126 v1.4.0` pilot `sub-047EPKL011005` (`11` files, `68.36 MB`).
4. Require explicit user confirmations (`--confirm-external-upload`, `--confirm-job-submit`, `--project-id`) before uploading `sub-047EPKL011005` or submitting the single-subject `fMRIPrep` job.
5. Poll Brainlife job completion, download derivatives, run `MRIQualityController` (`mean FD <= 0.5 mm`, outliers `<= 25%`), and enforce `cohort_scaleup_authorized` lock until pilot QC passes.

---

## 2. Post-Migration Validation Results

| Check | Command / Scope | Outcome | Details |
| :--- | :--- | :---: | :--- |
| **Python Compile** | `.\.venv\Scripts\python.exe -m compileall -q src scripts tests` | **PASS** | Exit code `0` |
| **Unit Regression (Initial `.venv`)** | `.\.venv\Scripts\python.exe -m pytest tests/unit -v` | **73 passed, 2 skipped, 3 failed** | Failed due to `scikit-learn 1.10.0` (`penalty=` removed) and `nilearn 0.14.1` (`NiftiLabelsMasker.labels_` background `0`) |
| **Unit Regression (Restored `.venv`)** | After pinning `scikit-learn==1.7.2` + `nilearn==0.13.1` in `.venv` | **75 passed, 2 skipped, 1 failed** | `2` skips = absent old-laptop `outputs/experiments/`; `1` failure = `test_bold_mask_atlas_bridge_and_s2_gm_fallback` (`mri_roi_masker.py:63` assumes `masker.labels_` omits `0` on `nilearn 0.13.1`) |
| **`verify-etdd70`** | `.\.venv\Scripts\python.exe scripts/antigravity_controller.py verify-etdd70` | **FAIL (`0/6`)** | Gitignored `outputs/experiments/etdd70_prompt{7a,8a,8b}/` files must be transferred from old laptop |
| **Raw Dataset Checksums** | `etdd70` (`6/6`), `ds003126` pilot (`11/11`) | **PASS** | All SHA-256 checksums match `data/manifests/` |
| **Git Diff & Secrets** | `git status -s` & `git diff` | **PASS** | Clean working tree relative to `59ccb55`; zero credentials tracked |

---

## 3. Readiness Verdict for Prompt 10C: **`BLOCKED / USER_ACTION_REQUIRED`**

The local Python environment (`.venv`), GitHub sync (`59ccb55`), `ds003126 v1.4.0` raw files (`642` files, `sub-047EPKL011005` `11/11` verified), and `63.24 GB` free disk are **ready**, but Prompt 10C cannot execute yet until the user:
1. Installs Brainlife CLI (`npm install -g brainlife`), runs `bl login --ttl 7`, and provides `--project-id` + explicit upload/submit confirmation.
2. Transfers `outputs/experiments/` from the old laptop to restore `6/6` frozen `ETDD70` SHA-256 checksums.
3. Approves fixing the 1-line `nilearn 0.13+` `background_label` filter in `src/dyslec/features/mri_roi_masker.py:62` (if `nilearn` is used downstream).

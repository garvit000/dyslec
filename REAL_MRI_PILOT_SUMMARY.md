# Real MRI Pilot Summary (`sub-047EPKL011005` — Prompt 10)

**Date:** 2026-12-20 | **Selected Pilot Participant:** `sub-047EPKL011005` (`DL`, age `9.0`, sex `M`)

---

## 1. Stage 5 Pilot Execution Status: `BLOCKED_MISSING_AUTH_AND_CONTAINER_RUNTIME`

- **Live Source Verification (`PASS` via OpenNeuro CRN API):**
  - `1` T1w structural scan + `3` valid `task-read` BOLD runs (`ses-2`) + `3` `_events.tsv` files (`11` subject files total, **`68.36 MB`**).
  - Verified `_events.tsv` trial types directly from OpenNeuro: **`["fixation", "pseudohomophone", "word"]`** (supporting prespecified GLM contrasts `word - fixation`, `pseudohomophone - fixation`, `pseudohomophone - word`).
  - `eligible_primary_smri = True`, `eligible_primary_task_fmri = True`.
- **Single-Subject Preprocessing & Preliminary Feature Extraction (`BLOCKED`):**
  - Neither Stage 3/4 preprocessing (`fMRIPrep 24.1.1` / `FreeSurfer`) nor preliminary real MRI feature extraction executed because:
    1. `Kaggle` API auth (`KAGGLE_USERNAME`/`KAGGLE_KEY` or `~/.kaggle/kaggle.json`) is unconfigured (`AUTHENTICATION_REQUIRED`).
    2. `NSG-R` REST credentials (`NSG_USERNAME`, `NSG_PASSWORD`, `NSG_APP_KEY`) and academic FreeSurfer `license.txt` are unconfigured (`AUTHENTICATION_REQUIRED`).
    3. Local Docker daemon is inaccessible and `Apptainer`/`fMRIPrep`/`FreeSurfer`/`ANTs`/`nilearn` are absent (`BLOCKED`, `13.77 GB` free disk).
- **Stage 6 Scale-Up Status:** Held safely at gate until pilot executes and passes prespecified QC. **Zero MRI models trained and zero synthetic data reported as real.**

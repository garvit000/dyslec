# Real MRI Pilot Summary (`sub-047EPKL011005` — Prompts 10–10C)

**Updated:** 2026-12-20 | **Selected Pilot Participant:** `sub-047EPKL011005` (`DL`, age `9.0`, sex `M`) | **Prompt 10C Gate:** [prompt10c_execution.jsonl](file:///C:/Users/Alankriti%20Rastogi/Desktop/dyslexia/dyslec/MRI_PROCESSING_LOGS/prompt10c_execution.jsonl)

---

## 1. Pilot Execution Status: `BLOCKED` (`bl` CLI + Brainlife Auth + Explicit Upload/Submit Confirmation Required)

- **Live Source Reverification (`VERIFIED` via OpenNeuro CRN API in Prompt 10C):**
  - `1` T1w structural scan + `3` valid `task-read` BOLD runs (`ses-2`) + `3` `_events.tsv` files (`11` subject files total, **`68.36 MB`**).
  - Verified `_events.tsv` trial types directly from OpenNeuro: **`["fixation", "pseudohomophone", "word"]`** (supporting prespecified GLM contrasts `word - fixation`, `pseudohomophone - fixation`, `pseudohomophone - word`).
  - Local disk storage verified at **`12.79 GB` free** (`storage_ok = True`); `eligible_primary_smri = True`, `eligible_primary_task_fmri = True`.
- **Brainlife `app-fmriprep` Readiness (`VERIFIED` App / `BLOCKED` Execution):**
  - `5c61c69f14027a01b14adcb3` (`fMRIPrep - Volume Output`, `nipreps/fmriprep:24.1.1`) verified active on `quartz @ IU` / `slurm147`; safe default config recorded (`space="MNI152NLin2009cAsym"`, `resolution="2mm"`, `skipbidsvalidation=False`, `aroma=False`).
  - Single-subject preprocessing remains **`NOT_EXECUTED`** (`BLOCKED`) because:
    1. Brainlife CLI (`bl`) is not installed (`npm` is installed) and no JWT token exists (`~/.config/brainlife.io/.jwt` / `BRAINLIFE_JWT`), so `inspect_account_eligibility()` returned `AUTHENTICATION_REQUIRED`.
    2. Explicit user confirmation is required before uploading external participant data (`confirm_external_upload=False`) and submitting a Brainlife job (`confirm_job_submit=False`), plus `--project-id`.
    3. Legacy fallback blockers remain unchanged (`Kaggle` & `NSG-R` credentials unconfigured; local Docker daemon inaccessible).
- **Cohort Scale-Up Status:** Locked at **`cohort_scaleup_authorized = False`** until the pilot executes and passes prespecified QC (`mean FD <= 0.5 mm`, outliers `<= 25.0%`). **0 real participants processed, 0 derivatives generated, 0 MRI models trained.**

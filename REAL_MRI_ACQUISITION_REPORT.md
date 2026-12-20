# Real MRI Acquisition Report (`ds003126` v1.4.0 — Prompt 10)

**Research Title:** *Advancing Early Detection of Dyslexia by Leveraging AI and Neuroimaging for Enhanced Diagnosis*  
**Date:** 2026-12-20 | **Execution Script:** [run_prompt10_pipeline.py](file:///C:/Users/Alankriti%20Rastogi/Desktop/dyslexia/dyslec/scripts/run_prompt10_pipeline.py) | **Audit Logs:** `MRI_PROCESSING_LOGS/`

---

## 1. Stage 1 Infrastructure & Stage 2 Live OpenNeuro Verification

| Stage / Item | Status | Verified Facts Recorded on `2026-12-20` |
| :--- | :---: | :--- |
| **Stage 1: Remote Execution Auth (`Kaggle` & `NSG-R`)** | **`AUTHENTICATION_REQUIRED`** | `antigravity_controller.py doctor` confirmed `kaggle` & `nsg` credentials unconfigured (`kaggle_json=False`, `KAGGLE_USERNAME/KEY` unset, `NSG_USERNAME/PASSWORD/APP_KEY` unset) and `colab_automation=BLOCKED`. |
| **Stage 1: Local Container Runtime (`Docker`/`Apptainer`)** | **`BLOCKED`** | `Docker 28.4.0` daemon inaccessible (`Access is denied`), `apptainer`/`singularity`/`fmriprep`/`FreeSurfer`/`ANTs`/`nilearn` absent, `13.77 GB` local free disk. |
| **Stage 2: Live OpenNeuro `ds003126` API Inspection** | **`VERIFIED_AND_WORKING`** | Queried OpenNeuro CRN GraphQL + `dataset_description.json` + `participants.tsv` + `task-read_bold.json` + all `58` subject trees (`MRI_PROCESSING_LOGS/prompt10_ds003126_live_audit.json`). |
| **Stage 2: Bulk / Pilot `.nii.gz` File Download** | **`BLOCKED / NOT_EXECUTED`** | Intentionally paused via `confirm_download=False` (`acquire_ds003126_pilot_subset`) because Stage 1 lacks an authenticated preprocessing target and local Windows disk has only `13.77 GB` free. |

---

## 2. Live Verified `ds003126 v1.4.0` Cohort & BIDS Metadata
- **Dataset & Licence:** OpenNeuro `ds003126` **`v1.4.0`** (`doi:10.18112/openneuro.ds003126.v1.4.0`), **`CC0`**, `639` total files, **`3.839 GB`**.
- **Exact Participant Manifest ([MRI_PARTICIPANT_MANIFEST.csv](file:///C:/Users/Alankriti%20Rastogi/Desktop/dyslexia/dyslec/MRI_PARTICIPANT_MANIFEST.csv)):** `58` unique participants (`22 TD`, `20 DL`, `16 SpD`), `58` T1w volumes, `174` BOLD runs (`ses-2`), `168` `_events.tsv` files, `0` `fmap/` directories.
  - **Primary Structural MRI (`TD` vs `DL`):** **`N = 42`**
  - **Primary Task-fMRI (`TD` vs `DL`, `>=1` event-backed BOLD run):** **`N = 41`** (`sub-047EPKL012071` excluded at fMRI level, retained for sMRI)
  - **Exploratory `SpD`:** **`N = 16`**
- **Verified Acquisition Sidecar (`task-read_bold.json`):** `3T Siemens Skyra` (`Graz`), `RepetitionTime = 2.34 s`, `EchoTime = 0.033 s`, `PhaseEncodingDirection = "j-"`, `TotalReadoutTime = 0.0409508 s`, `EffectiveEchoSpacing = 0.000650012 s`, **`SliceTiming` = ABSENT**.
- **Pilot Subset Ready (`sub-047EPKL011005`):** `11` BIDS files (`68.36 MB`), verified trial types `["fixation", "pseudohomophone", "word"]`.

# Real MRI Acquisition Report (`ds003126` v1.4.0 — Prompts 10–10C)

**Research Title:** *Advancing Early Detection of Dyslexia by Leveraging AI and Neuroimaging for Enhanced Diagnosis*  
**Updated:** 2026-12-20 | **Execution Scripts:** [run_prompt10_pipeline.py](file:///C:/Users/Alankriti%20Rastogi/Desktop/dyslexia/dyslec/scripts/run_prompt10_pipeline.py), [run_prompt10c_pilot.py](file:///C:/Users/Alankriti%20Rastogi/Desktop/dyslexia/dyslec/scripts/run_prompt10c_pilot.py) | **Audit Logs:** `MRI_PROCESSING_LOGS/`

---

## 1. Live Infrastructure & OpenNeuro Verification (Updated Prompt 10C)

| Stage / Item | Status | Verified Facts Recorded on `2026-12-20` |
| :--- | :---: | :--- |
| **GitHub Synchronization (`origin/main`)** | **`EXECUTED`** | Synchronized local history through `7f264b5` to `origin/main` via `HTTP/1.1` push; `b52c2d4` and Prompt 10C work verified locally on `main`. |
| **Brainlife Auth, Quota & Compute (`app-fmriprep`)** | **`BLOCKED`** | Live app `5c61c69f14027a01b14adcb3` (`nipreps/fmriprep:24.1.1`) verified active, but `bl` CLI is not installed (`npm` present), JWT is absent, and authenticated account eligibility returned `AUTHENTICATION_REQUIRED`. |
| **Storage & Transfer Headroom** | **`VERIFIED`** | Local disk free space confirmed at **`12.79 GB`** (`storage_ok=True`) vs `68.36 MB` (`11` files) for pilot `sub-047EPKL011005`. |
| **Live OpenNeuro `ds003126` Metadata & File-Tree Revalidation** | **`VERIFIED`** | Re-verified in Prompt 10C (`prompt10c_execution.jsonl`): CRN GraphQL + `dataset_description.json` + `participants.tsv` + `task-read_bold.json` + all `58` subject trees (`MRI_PARTICIPANT_MANIFEST.csv`). |
| **Bulk / Pilot `.nii.gz` File Download & External Upload** | **`NOT_EXECUTED`** | Held cleanly at `confirm_external_upload=False` (and `confirm_job_submit=False`) awaiting Brainlife login and explicit user confirmation. **0 files transferred.** |

---

## 2. Live Verified `ds003126 v1.4.0` Cohort & BIDS Metadata
- **Dataset & Licence:** OpenNeuro `ds003126` **`v1.4.0`** (`doi:10.18112/openneuro.ds003126.v1.4.0`), **`CC0`**, `639` total files, **`3.839 GB`**.
- **Exact Participant Manifest ([MRI_PARTICIPANT_MANIFEST.csv](file:///C:/Users/Alankriti%20Rastogi/Desktop/dyslexia/dyslec/MRI_PARTICIPANT_MANIFEST.csv)):** `58` unique participants (`22 TD`, `20 DL`, `16 SpD`), `58` T1w volumes, `174` BOLD runs (`ses-2`), `168` `_events.tsv` files, `0` `fmap/` directories.
  - **Primary Structural MRI (`TD` vs `DL`):** **`N = 42`**
  - **Primary Task-fMRI (`TD` vs `DL`, `>=1` event-backed BOLD run):** **`N = 41`** (`sub-047EPKL012071` excluded at fMRI level, retained for sMRI)
  - **Exploratory `SpD`:** **`N = 16`**
- **Verified Acquisition Sidecar (`task-read_bold.json`):** `3T Siemens Skyra` (`Graz`), `RepetitionTime = 2.34 s`, `EchoTime = 0.033 s`, `PhaseEncodingDirection = "j-"`, `TotalReadoutTime = 0.0409508 s`, `EffectiveEchoSpacing = 0.000650012 s`, **`SliceTiming` = ABSENT**.
- **Pilot Subset Ready (`sub-047EPKL011005`):** `11` BIDS files (`68.36 MB`), verified trial types `["fixation", "pseudohomophone", "word"]`.

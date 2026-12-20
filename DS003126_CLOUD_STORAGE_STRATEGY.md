# ds003126 Zero-Budget Cloud Storage Strategy (Revised Prompt 9C)

**Config:** [kaggle.yaml](file:///C:/Users/Alankriti%20Rastogi/Desktop/dyslexia/dyslec/configs/environments/kaggle.yaml) | **Helper:** `build_kaggle_workspace_paths`, `assess_kaggle_storage_budget` (`IMPLEMENTED_AND_TESTED_LOCALLY`)  
**Google Drive Requirement:** **None** (removed as mandatory dependency; local Windows disk protected from raw MRI downloads)

---

## 1. Four-Tier Zero-Budget Storage Architecture

| Tier | Platform / Path | Stored Artifacts | Retention & Privacy Guard |
| :--- | :--- | :--- | :--- |
| **A. Code & Configs** | GitHub (`garvit000/dyslec`) | `src/`, `configs/`, `notebooks/mri/`, `tests/` (`SYNTHETIC_TEST_ONLY` fixtures only), documentation | **Never** commit raw MRI scans, FreeSurfer licences, or participant-level predictions. |
| **B. Canonical Raw Source** | OpenNeuro (`ds003126 v1.4.0`, `CC0`) | Authoritative BIDS release (`~3.84 GB`, `58` T1w + `174` BOLD + `_events.tsv`) | Downloaded into cloud runtime **only** after explicit `CONFIRM_OPENNEURO_DOWNLOAD = True` & disk check. |
| **C. Ephemeral Cloud Scratch** | Kaggle `/kaggle/tmp/dyslec/` | Working copy of `ds003126/raw`, `work/` temp preprocessing files, `templateflow/` cache | Ephemeral: wiped at session end (`12h` cap); checked against required peak before runs. |
| **D. Persistent Cloud Output** | Kaggle `/kaggle/working/dyslec/` (**`20 GB` cap**) -> Private Kaggle Dataset versions | Validated minimal derivatives, participant-level feature Parquets, QC CSV/JSON/MD reports, logs, `batch_recovery_state.json` | Set notebook output/dataset **Private** (`allow_cloud_upload: false` guard against unapproved public sharing); never rely on a single transient notebook session as sole copy. |

---

## 2. Kaggle `20 GB` Output Cap Management
- `assess_kaggle_storage_budget()` enforces both ephemeral `/kaggle/tmp` free GB AND `/kaggle/working <= 20.0 GB`.
- If full cohort derivatives (`~12–20 GB` with `FreeSurfer` across `58` participants) approach Kaggle's `20 GB` output ceiling, `ResumableCohortBatchManager` slices batches (`BATCH_SIZE = 5`–`10`) so validated outputs are saved incrementally as versioned private outputs without truncation.

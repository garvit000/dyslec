# Raw Data Validation Report (Prompt 4)

**Date:** 2026-12-17

---

## 1. `ETDD70` Raw Validation

- **Source Files Verified:** All 6 Zenodo files (`data.zip`, `fixation_images.zip`, `rois.zip`, `tasks_stimuli.zip`, `dyslexia_class_label.csv`, `README.md`) passed MD5 verification; all 4 `.zip` archives passed `ZipFile.testzip()` with zero corrupted entries.
- **Extracted Contents (`data/raw/etdd70/data/`):** `1,681` total files comprising **`840` real participant CSVs** (`70` participants × `3` tasks [`T1_Syllables`, `T4_Meaningful_Text`, `T5_Pseudo_Text`] × `4` file types [`raw`, `fixations`, `saccades`, `metrics`]) plus `841` macOS AppleDouble (`._*`) resource-fork files that must be filtered out during preprocessing.
- **Participants & Labels:** `70` unique participants (`35 dyslexic`, `35 non-dyslexic`), zero duplicates, zero missing task files. Precomputed `*_metrics.csv` provides 35 trial-level columns (fixation counts/durations, dwell time, saccade durations/amplitudes, between-line and within-line regressions).

---

## 2. `ds003126` v1.4.0 Raw Validation

- **BIDS Structure:** `check_bids_structure` passed (`is_valid=True`, `58` `sub-*` directories, `0` errors; warning: no `derivatives/` directory present).
- **NIfTI Integrity:** All **`232` `.nii.gz` files** (`58` T1w structural + `174` task-`read` BOLD runs) loaded cleanly via `nibabel.load` with **0 corrupted images**.
- **Participants & Labels (`participants.tsv`):** `58` unique children (`22 TD`, `20 DL` [dyslexia], `16 SpD` [isolated spelling deficit]), age 8–13 years.
- **Missing Event Files & Unsuitable BOLD Runs (6 of 174 runs):**
  - `sub-047EPKL011041` (`read_run-01`): missing `_events.tsv`
  - `sub-047EPKL011049` (`read_run-02`): missing `_events.tsv`
  - `sub-047EPKL012017` (`read_run-02`): missing `_events.tsv` (documented aborted run)
  - `sub-047EPKL012071` (`read_run-01`, `read_run-02`, `read_run-03`): missing all 3 `_events.tsv` files (`DL` participant retains usable T1w sMRI, but has **0** event-backed BOLD runs)
- **Raw Data Preservation:** No raw files were deleted; unsuitable runs are flagged in `data/manifests/ds003126_participant_manifest.csv` (`availability_status=missing`, `quality_control_status=fail`, `exclusion_reason=missing_events_tsv_aborted_run`).

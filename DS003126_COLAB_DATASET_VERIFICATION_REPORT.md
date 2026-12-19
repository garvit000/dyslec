# ds003126 Google Colab Dataset Verification Report (Prompt 9B)

**Research Title:** *Advancing Early Detection of Dyslexia by Leveraging AI and Neuroimaging for Enhanced Diagnosis*  
**Date:** 2026-12-20 | **Target Dataset:** OpenNeuro `ds003126` (`v1.4.0`, `CC0`)

---

## 1. Local & Live Dataset Verification Status

- **Live Raw `ds003126` Files on Disk:** **NOT PRESENT LOCALLY** (`data/raw/ds003126/` and `data/manifests/ds003126_*.csv` are absent in this local clone; `NOT RUN` for live file/checksum verification).
- **Controlled Download Gate Implemented & Tested (`PASS` on Gate Logic):**
  - Updated [acquire_ds003126.py](file:///C:/Users/Alankriti%20Rastogi/Desktop/dyslexia/dyslec/scripts/acquire_ds003126.py) and [audit_ds003126_cohort.py](file:///C:/Users/Alankriti%20Rastogi/Desktop/dyslexia/dyslec/scripts/audit_ds003126_cohort.py) with Colab-compatible `--raw-dir`, `--manifest-dir`, `--dry-run`, and explicit `confirm_download` / `CONFIRM_DATASET_DOWNLOAD = False` enforcement (`PermissionError` when `False`, `ValueError` if version `!= "1.4.0"`).
  - Implemented `discover_ds003126_dataset`, `verify_ds003126_checksums`, and `audit_ds003126_missing_events_and_metadata` in [colab_mri.py](file:///C:/Users/Alankriti%20Rastogi/Desktop/dyslexia/dyslec/src/dyslec/preprocessing/colab_mri.py), verified on a synthetic BIDS test fixture (`tests/unit/test_colab_mri_pilot.py`). *Synthetic tests verify software logic only, not raw dataset contents.*

---

## 2. Historical Records Requiring Live Revalidation in Section 6 & 8 of Notebook

All cohort figures below remain **historical records** until live `ds003126 v1.4.0` files are verified:

| Group / Metric | Historical Record (Stage 4/5) | Revalidation Method in Notebook |
| :--- | :---: | :--- |
| **Total Participants** | `58` (`22 TD`, `20 DL`, `16 SpD`) | Dynamic recount from `participants.tsv` (`value_counts()`, never hardcoded) |
| **Primary Structural MRI (`TD` vs `DL`)** | `N = 42` | `build_ds003126_eligibility_manifests(..., modality="smri")` |
| **Primary Task-fMRI (`TD` vs `DL`, `>=1` event BOLD)** | `N = 41` (`22 TD`, `19 DL`) | `build_ds003126_eligibility_manifests(..., modality="task_fmri")` |
| **Exploratory `SpD`** | `N = 16` | Segregated in `eligible_exploratory_spd_*` columns only |
| **Historically Missing `_events.tsv` BOLD Runs (`6`)** | `011041 run-01`, `011049 run-02`, `012017 run-02` (aborted), `012071 run-01/02/03` | `audit_ds003126_missing_events_and_metadata` checks BOLD, JSON, events, volume count, TR, remaining valid runs |

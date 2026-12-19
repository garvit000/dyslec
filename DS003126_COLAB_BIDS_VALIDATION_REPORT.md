# ds003126 Google Colab BIDS Validation Report (Prompt 9B)

**Research Title:** *Advancing Early Detection of Dyslexia by Leveraging AI and Neuroimaging for Enhanced Diagnosis*  
**Date:** 2026-12-20 | **Validator Integration:** `dyslec.datasets.check_bids_structure`, `run_bids_validator_subprocess`, `audit_ds003126_missing_events_and_metadata`

---

## 1. Execution Status

| Validation Component | Verdict | Details |
| :--- | :---: | :--- |
| **Live Raw `ds003126` BIDS Validation** | **NOT RUN** | `data/raw/ds003126/` is not present locally, and live Colab execution has not yet been triggered by the user. |
| **Local `bids-validator` CLI Probe** | **NOT AVAILABLE** | `run_bids_validator_subprocess("data/raw/ds003126")` confirmed `bids-validator` CLI is not installed (`NOT_AVAILABLE`). |
| **Synthetic BIDS & 6-Missing-Run Fixture Checks** | **PASS (Software Logic)** | `check_bids_structure` and `audit_ds003126_missing_events_and_metadata` passed on synthetic BIDS data (`tests/unit/test_colab_mri_pilot.py`). |

---

## 2. Classification Criteria Enforced in Section 7 & 8 of Colab Notebook

Once `ds003126 v1.4.0` is mounted or downloaded with explicit confirmation, Sections 6–8 capture without modifying any raw BIDS file:
1. **Critical Errors (Block Pilot if Affecting Subject):** Missing `dataset_description.json`, `participants.tsv`, malformed/empty NIfTI headers, or invalid pilot subject files.
2. **Expected Acquisition-Level Exclusions (Historical):** `6` BOLD runs lacking `_events.tsv` (`011041 run-01`, `011049 run-02`, `012017 run-02`, `012071 run-01/02/03`) must remain excluded from task-GLM analysis; `sub-047EPKL012071` stays eligible for **sMRI (`N=42` historical)** and excluded from **task-fMRI (`N=41` historical)**.
3. **Non-Critical / Optional Metadata Checks:** Presence vs. absence of `fmap/`, `SliceTiming`, `PhaseEncodingDirection`, `EchoTime`, and `derivatives/` (which directly governs safe `fMRIPrep` flags rather than failing BIDS ingest).

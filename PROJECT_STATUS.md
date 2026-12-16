# Project Status

**Repository:** `https://github.com/garvit000/dyslec`  
**Updated:** 2026-12-17  
**Research Title:** *Advancing Early Detection of Dyslexia by Leveraging AI and Neuroimaging for Enhanced Diagnosis*

---

## 1. Current Phase & Test Summary

- **Prompt 4 (Controlled Dataset Acquisition & Validation):** Complete & committed.
- **Remaining Free Storage:** **56.78 GB** / 475.65 GB.
- **Test Results (`python -m pytest tests/unit model/test_model.py -v`):** **19 passed, 3 skipped**.

---

## 2. Dataset Status

| Dataset | Status | Actual Size | Validated Counts |
| :--- | :--- | :--- | :--- |
| **`etdd70`** | **Acquired & Validated** | **0.665 GB** (zips + extracted `data/`) | **70** (`35 dyslexic`, `35 non-dyslexic`), `840` real CSVs, `0` corrupted |
| **`ds003126` v1.4.0** | **Acquired & Validated** | **3.839 GB** (642 files) | **58** (`22 TD`, `20 DL`, `16 SpD`), `232` NIfTI OK, `6` BOLD runs missing `_events.tsv` |
| **`taran_2024`** | **BLOCKED_PENDING_PERMISSION** | 0 GB | Draft author email ready in `DATASET_LICENSE_AUDIT.md` |
| **Legacy `model/`** | **Preserved Untouched** | — | Separate legacy EEG baseline |

# Project Status

**Repository:** `https://github.com/garvit000/dyslec`  
**Updated:** 2026-12-17  
**Research Title:** *Advancing Early Detection of Dyslexia by Leveraging AI and Neuroimaging for Enhanced Diagnosis*

---

## 1. Current Phase & Test Summary

- **Prompt 3 (Final Dataset Verification & Acquisition Readiness):** Complete & committed.
- **Test Results (`python -m pytest tests/unit model/test_model.py -v`):** **19 passed, 3 skipped in 8.66s**.

---

## 2. Active Dataset Readiness Matrix

| Dataset | Role | Raw Size | Participants & Labels | Licence Status | Readiness |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `ds003126` (`v1.4.0`) | Primary Child MRI (fMRI + T1w) | **3.84 GB** | 58 (`20 dyslexia`, `22 TD`, `16 SpD`) | `CC0` | **Ready for download** (needs Docker/WSL2 for `fMRIPrep`) |
| `taran_2024` (`5e189f7`) | Secondary Child MRI (rs-fMRI connectivity) | **~37.6 MB** | Reported 117; `.sav`/`.txt` alignment pending approval | **Unspecified (`License: None`)** | **BLOCKED pending author clarification** |
| `etdd70` (`zenodo-17513247`) | Complementary Child Eye-Tracking | **148.69 MB** | 70 (`35 dyslexic`, `35 non-dyslexic`) | `cc-by-4.0` | **Ready for download** |
| Legacy `model/` (`Confused-EEG`) | Separate Legacy Baseline | — | — | — | **Preserved untouched** |

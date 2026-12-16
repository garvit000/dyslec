# Project Status

**Repository:** `https://github.com/garvit000/dyslec`  
**Updated:** 2026-12-17  
**Research Title:** *Advancing Early Detection of Dyslexia by Leveraging AI and Neuroimaging for Enhanced Diagnosis*

---

## 1. Current Phase & Test Summary

- **Completed:** Scientific direction (`0c75484`), repository audit (`82a6e08`), foundation & 5×3 nested CV (`0730faa`, `0e2de14`, `2bcabb4`), Stage 3 verification & planning (`20f7058`, `37eccca`), and revised 3-dataset audit.
- **Test Results (`python -m pytest tests/unit model/test_model.py -v`):** **18 passed, 3 skipped** (the 3 skips in `model/test_model.py` are expected when `features.json` and `Confused-EEG` CSVs are absent).

---

## 2. Finalised 3-Dataset Status

| Dataset | Role | Status | Raw Size | Storage Feasibility (59.59 GB Free) |
| :--- | :--- | :--- | :--- | :--- |
| `ds003126` (`v1.4.0`) | Primary Child MRI (fMRI + T1w) | **Verified** (Stage 3 reused) | 3.84 GB | **Feasible** (~24 GB peak with `fMRIPrep` scratch) |
| `taran_2024` (`ml-dyslexia-cortex`) | Secondary MRI (Resting-State Connectivity) | **API Metadata Checked; Participant/Licence Verification Pending** | ~37.6 MB | **Feasible** (precomputed connectivity `.txt`/`.zip`) |
| `etdd70` (`zenodo-17513247`) | Complementary Child Eye-Tracking | **Verified** (Stage 3 reused) | 0.15 GB | **Feasible** |
| Legacy `model/` (`Confused-EEG`) | Preserved Legacy Baseline | **Preserved Separate** | — | — |

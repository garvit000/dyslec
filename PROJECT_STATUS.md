# Project Status

**Repository:** `https://github.com/garvit000/dyslec`  
**Updated:** 2026-12-18  
**Research Title:** *Advancing Early Detection of Dyslexia by Leveraging AI and Neuroimaging for Enhanced Diagnosis*

---

## 1. Stage 5 Summary

- **ETDD70 Preprocessing (Executed Locally):** **70 / 70** participants eligible (`35 dyslexic`, `35 non-dyslexic`); `840` real CSVs processed into `12` per-task Parquet files (`125.35 MB`); `841` AppleDouble (`._*`) artifacts verified & excluded; `0` duplicates, `0` invalid rows, `0.0%` missing gaze.
- **ds003126 Eligibility Audit (Metadata Only):** **42** primary sMRI (`22 TD`, `20 DL`), **41** primary task-fMRI (`22 TD`, `19 DL`), **16** exploratory `SpD`, **168 / 174** eligible BOLD runs (`6` missing `_events.tsv`).
- **Taran et al. (2024):** Maintained as `BLOCKED_PENDING_PERMISSION` (guarded stub implemented).
- **Remaining Windows Free Storage:** **51.53 GB** / 475.65 GB.
- **MRI Pilot & Preprocessing:** Planned (`configs/experiments/mri_pilot.yaml`, `sub-047EPKL011005`); awaiting environment selection (HPC vs. WSL2+Docker) and explicit approval before installing Docker/FreeSurfer or executing pilot.

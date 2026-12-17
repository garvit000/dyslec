# Development Log

**Repository:** `https://github.com/garvit000/dyslec`

---

## 1. Git History Summary

- `81759a2` – `b74856e`: Legacy EEG confusion-classification pipeline and `view_fmri.py`.
- `0c75484` – `ca700d0`: Scientific direction, repository audit, 8-layer architecture, 3-dataset alignment.
- `1aee730` & `19beb3b`: Prompt 3 dataset verification, licence audit, and MRI readiness.
- `371483c` & `555b8dd`: Prompt 4 acquisition and raw validation of `ETDD70` and `ds003126 v1.4.0`.

---

## 2. Current Session Log (2026-12-18) — Prompt 5: Preprocessing, QC, MRI Readiness & Hybrid Architecture

- **Stage 5A & 5F (Foundation & Storage Safety):** Implemented `src/dyslec/preprocessing/{base,storage,etdd70,ds003126,taran_2024}.py`, `ExecutionEnvironmentConfig` in `src/dyslec/config.py`, and hybrid configs under `configs/environments/{local_windows,colab,hpc}.yaml`, `configs/preprocessing/{etdd70,ds003126}.yaml`, and `configs/experiments/mri_pilot.yaml`.
- **Stage 5B (ETDD70 Executed):** Verified and excluded all `841` AppleDouble (`._*`, `0x00051607`) artifacts; processed all `840` real CSVs across `70` participants × `3` tasks (`T1_Syllables`, `T4_Meaningful_Text`, `T5_Pseudo_Text`); `70/70` eligible; saved `125.35 MB` Parquet outputs + QC reports.
- **Stage 5C, 5D, 5E (MRI Readiness & Eligibility):** Inspected WSL2 (`0` distros installed, Docker absent, `15.70 GB` RAM, `51.53 GB` free); verified `ds003126` primary sMRI (`42`), primary task-fMRI (`41`), exploratory `SpD` (`16`), and `168/174` eligible BOLD runs; created single-participant pilot plan (`sub-047EPKL011005`).
- **Stage 5G (`taran_2024`):** Kept `BLOCKED_PENDING_PERMISSION`.
- **Deliverables:** `PREPROCESSING_ARCHITECTURE.md`, `ETDD70_PREPROCESSING_REPORT.md`, `MRI_ENVIRONMENT_READINESS.md`, `MRI_PILOT_PLAN.md`, `MRI_QUALITY_CONTROL_PLAN.md`, `STORAGE_AND_CLEANUP_POLICY.md`, updated `PROJECT_STATUS.md` and `DEVELOPMENT_LOG.md`.
- Stopped before installing large MRI packages or executing the MRI pilot; awaiting approval.

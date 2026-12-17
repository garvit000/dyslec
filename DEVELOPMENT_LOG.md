# Development Log

**Repository:** `https://github.com/garvit000/dyslec`

---

## 1. Git History Summary

- `81759a2` – `b74856e`: Legacy EEG confusion-classification pipeline and `view_fmri.py`.
- `0c75484` – `ca700d0`: Scientific direction, repository audit, 8-layer architecture, 3-dataset alignment.
- `1aee730` & `19beb3b`: Prompt 3 dataset verification, licence audit, and MRI readiness.
- `371483c` & `555b8dd`: Prompt 4 acquisition and raw validation of `ETDD70` and `ds003126 v1.4.0`.
- `95b8c54` & `6ed2680`: Prompt 5 `ETDD70` preprocessing, `ds003126` eligibility audit, storage safety, hybrid configs.

---

## 2. Current Session Log (2026-12-18) — Prompt 5.1: Parallel Execution & Resource Planning

- **MRI Execution Decision:** Local `fMRIPrep` rejected due to host constraints (`15.70 GB` RAM, `51.53 GB` free, no Docker/Linux distro). Prioritised HPC/Apptainer (`hpc.yaml`) and dedicated Cloud Linux VM (`cloud_vm.yaml`).
- **Portable MRI Runners:** Implemented `src/dyslec/preprocessing/fmriprep_runner.py`, `scripts/run_fmriprep_pilot.py`, `scripts/run_fmriprep_batch.py`, `configs/environments/cloud_vm.yaml`.
- **Colab Readiness:** Added `scripts/colab_setup.py` and thin notebook wrapper `notebooks/dyslec_colab_runner.ipynb` (zero duplicated logic, `allow_cloud_upload: false`).
- **ETDD70 Parquet Audit:** Audited all 12 Parquet files; discovered `ETDD70` encodes blinks/tracking loss as `0.0` coordinates (max `4.61%`–`6.79%` both-eye zero-gaze across subjects); updated `ETDD70Preprocessor` to track `zero_gaze_both_pct`; documented leakage exclusions and participant aggregation in `ETDD70_FEATURE_EXTRACTION_PLAN.md`.
- **Docs & Tests:** Created `HPC_EXECUTION_GUIDE.md`, `CLOUD_EXECUTION_GUIDE.md`, `COLAB_EXECUTION_GUIDE.md`, `ETDD70_FEATURE_EXTRACTION_PLAN.md`, updated `MRI_PILOT_PLAN.md`, `PROJECT_STATUS.md`, `DEVELOPMENT_LOG.md`.
- Stopped without installing Docker/FreeSurfer, uploading data, provisioning paid cloud resources, extracting final features, or training models.

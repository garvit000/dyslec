# Dyslec MRI Backend Integration Audit (Prompt 9A)

**Research Title:** *Advancing Early Detection of Dyslexia by Leveraging AI and Neuroimaging for Enhanced Diagnosis*  
**Date:** 2026-12-19 | **Base Revision:** `e85f229` → `beca358`

---

## 1. End-to-End MRI Backend Flow Assessment (Phase 5)

| Pipeline Stage | Existing Module / Script | Integration Status | Notes |
| :--- | :--- | :---: | :--- |
| **Raw BIDS Acquisition** | `scripts/acquire_ds003126.py`, `dyslec.datasets.{downloader,manifest}` | **PASS** | Enforces exact OpenNeuro CRN `v1.4.0` snapshot, resumable MD5/SHA-256 verification, and 14-column manifest schema. |
| **BIDS & NIfTI Audit** | `dyslec.datasets.validator.check_bids_structure`, `dyslec.preprocessing.ds003126`, `scripts/audit_ds003126_cohort.py` | **PASS** | Generates `ds003126_participant_eligibility.csv` and `ds003126_run_eligibility.csv`; keeps `TD`/`DL` separate from `SpD`. |
| **MRI Preprocessing Config & Runners** | `configs/preprocessing/ds003126.yaml`, `configs/environments/{hpc,cloud_vm,local_windows,colab}.yaml`, `dyslec.preprocessing.fmriprep_runner`, `scripts/run_fmriprep_{pilot,batch}.py` | **PASS** | Portable Docker & Apptainer `fMRIPrep 24.1.1` runners, resumable `fmriprep_status.json`, HTML+dir output validation, raw `/data:ro` immutability. |
| **Storage Safety Guard** | `dyslec.preprocessing.storage.StorageManager` | **PASS (Fixed in `beca358`)** | Protected-path and allowed-temp-dir enforcement, JSONL audit log, and safe ancestor disk check for fresh scratch directories. |
| **MRI Feature Extraction** | *(Future Prompt 9B/10)* `src/dyslec/features/` | **NOT YET IMPLEMENTED** | Planned cleanly in `DS003126_FEATURE_EXTRACTION_PLAN.md`; separate from `src/dyslec/features/etdd70.py`. |
| **Downstream ML / CV / Tracking** | `dyslec.experiments.{splits,tracker,models,metrics}` | **PASS (Ready for Reuse)** | `ParticipantSplitManager` (`5×3`), `ExperimentTracker`, and leakage-safe pipelines are dataset-agnostic and ready for MRI feature tables. |

---

## 2. Targeted Fixes Made in Prompt 9A (`beca358`)

1. **`StorageManager.get_free_disk_gb` (`src/dyslec/preprocessing/storage.py`):** Previously called `shutil.disk_usage(Path(path))` directly, which raised `FileNotFoundError` when `PortableFMRIPrepBatchRunner.run_batch` checked `self.spec.work_dir.parent` on an uncreated HPC scratch directory. Now resolves the nearest existing ancestor directory first.
2. **`select_eligible_participants` (`src/dyslec/preprocessing/fmriprep_runner.py`):** Added optional backward-compatible `modality: Literal["smri", "task_fmri"] = "smri"` parameter so downstream task-fMRI selection cleanly targets `eligible_primary_task_fmri` (`N=41`) while sMRI targets `eligible_primary_smri` (`N=42`).

## 3. Preservation Guarantees Verified
- `ETDD70` feature extractor, training/8A/8B modules, configs, and all `outputs/experiments/etdd70_*` artifacts remain untouched.
- `Taran2024Preprocessor` remains strictly blocked (`PermissionError: BLOCKED_PENDING_PERMISSION`).
- All `4` environment YAMLs preserve `allow_cloud_upload: false`.

# ds003126 Prompt 9A Validation Report

**Research Title:** *Advancing Early Detection of Dyslexia by Leveraging AI and Neuroimaging for Enhanced Diagnosis*  
**Date:** 2026-12-19 | **Branch:** `main` | **Pre-Modification HEAD:** `e85f229`

---

## 1. Validation Summary Matrix

| Audit / Validation Component | Verdict | Details |
| :--- | :---: | :--- |
| **Git History & ETDD70 Preservation** | **PASS** | Commits `f03db67`, `6b6a3e3`, `e85f229` and all Prompt 7A/8A/8B commits intact; ETDD70 SHA-256 digests (`7A_results=ced438a7efbd80ef`, `7A_splits=8d307d66bce9949c`, `8A_perm=b2e4bc3aa3f12d1e`, `8A_shap=f45d2b93e810d3c3`, `8B_boot=1299b647716258a8`, `8B_paired=73db5abbd389fb92`) verified bit-identical. |
| **MRI Backend Modules & Configs** | **PASS** | `ds003126.yaml`, `preprocessing/ds003126.yaml`, `mri_pilot.yaml`, `environments/*.yaml`, `fmriprep_runner.py`, `storage.py`, and `ds003126.py` audited; `StorageManager` scratch-path check & `select_eligible_participants` modality filter strengthened (`beca358`). |
| **Project Regression Suite (`pytest`)** | **PASS** | **`48 / 48`** unit/integration tests pass (including `2` new tests in `tests/unit/test_ds003126_readiness.py`). |
| **Local `ds003126` Raw Data Availability** | **NOT RUN (Absent Locally)** | `data/raw/ds003126/` and `data/manifests/ds003126_*.csv` are absent in this local clone; historical `v1.4.0` records (`642` files, `58` subjects, `6` excluded BOLD runs) cannot be re-verified on local disk without mounting/acquiring raw BIDS data. |
| **Local `fMRIPrep` / BIDS Validator Execution** | **NOT RUN (Blocked Locally)** | `11.78 GB` free disk (`C:`), `Docker`/`WSL2` inaccessible (`Access is denied`), and `fmriprep`, `freesurfer`, `fsl`, `antsRegistration`, `mriqc`, `bids-validator`, `nilearn`, `pybids`, `dipy` unavailable locally. |

---

## 2. Remaining Blockers Before Prompt 9B (`fMRIPrep` Pilot)
1. Provision an approved Linux HPC (`Slurm + Apptainer`, `>=50–100 GB` scratch, `>=32–48 GB` RAM) or Ubuntu Cloud VM (`Docker`, `>=120 GB` SSD, `32 GB` RAM).
2. Register and mount a valid academic FreeSurfer `license.txt`.
3. Mount or re-acquire `ds003126 v1.4.0` (`3.839 GB`) and execute `scripts/audit_ds003126_cohort.py` + `bids/validator` before running the `sub-047EPKL011005` single-participant pilot (`scripts/run_fmriprep_pilot.py`).

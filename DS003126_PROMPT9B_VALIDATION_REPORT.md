# ds003126 Prompt 9B Validation Report

**Research Title:** *Advancing Early Detection of Dyslexia by Leveraging AI and Neuroimaging for Enhanced Diagnosis*  
**Date:** 2026-12-20 | **Branch:** `main` | **Pre-9B HEAD:** `1823ced` | **Code Commit:** `19a4e0d`

---

## 1. Comprehensive Validation Summary Matrix

| Validation Item | Status | Evidence / Exact Scope |
| :--- | :---: | :--- |
| **Previous Commits & ETDD70 Preservation** | **PASS** | Prompt 8C (`f03db67`, `6b6a3e3`, `e85f229`) and Prompt 9A (`beca358`, `1823ced`) intact; ETDD70 SHA-256 prefixes bit-identical (`7A_results=ced438a7efbd80ef`, `7A_splits=8d307d66bce9949c`, `8A_perm=b2e4bc3aa3f12d1e`, `8A_shap=f45d2b93e810d3c3`, `8B_boot=1299b647716258a8`, `8B_paired=73db5abbd389fb92`). |
| **Colab MRI Helper & Acquisition/Cohort Gate Code** | **PASS** | Implemented [colab_mri.py](file:///C:/Users/Alankriti%20Rastogi/Desktop/dyslexia/dyslec/src/dyslec/preprocessing/colab_mri.py) (`582` lines) and added Colab path/confirmation gates to [acquire_ds003126.py](file:///C:/Users/Alankriti%20Rastogi/Desktop/dyslexia/dyslec/scripts/acquire_ds003126.py) & [audit_ds003126_cohort.py](file:///C:/Users/Alankriti%20Rastogi/Desktop/dyslexia/dyslec/scripts/audit_ds003126_cohort.py) (`19a4e0d`). |
| **Colab Pilot Notebook (`15` Sections)** | **PASS (Syntax & Gates)** | [DS003126_Colab_Environment_and_Preprocessing_Pilot.ipynb](file:///C:/Users/Alankriti%20Rastogi/Desktop/dyslexia/dyslec/notebooks/mri/DS003126_Colab_Environment_and_Preprocessing_Pilot.ipynb) passes nbformat-4 JSON, `ast.parse` on all 15 code cells, and default-false gate checks. |
| **Full Project Regression Suite (`pytest -q`)** | **PASS** | **`54 passed in 68.19s`** (`0` failures, `0` skipped; includes `6` new unit/synthetic integration tests in [test_colab_mri_pilot.py](file:///C:/Users/Alankriti%20Rastogi/Desktop/dyslexia/dyslec/tests/unit/test_colab_mri_pilot.py)). |
| **Local Container Runtime Gate (`nipreps/fmriprep:24.1.1`)** | **BLOCKED (FAIL)** | Local probe returned `status="BLOCKED"`: `Docker 28.4.0` daemon inaccessible (`Access is denied` / pipe missing); `apptainer`/`singularity` absent; `11.62 GB` local disk free. |
| **Live Google Colab Runtime Execution** | **NOT RUN** | Requires interactive Google Colab VM session & Drive authorization by user; standard Colab is expected to hit `BLOCKED` at Section 9 unless Docker/Apptainer is supported. |
| **Raw `ds003126` Acquisition / Checksums / `fMRIPrep` Pilot** | **NOT RUN** | Intentionally not downloaded (`CONFIRM_DATASET_DOWNLOAD = False`) and not executed locally (`CONFIRM_FMRIPREP_PILOT = False`); zero raw MRI data added to repo. |
| **Legacy `model/test_model.py` (`Confused-EEG`)** | **NOT RUN** | Excluded optional `tensorflow` dependency absent in active Python 3.10.6 environment. |

---

## 2. Explicit Scope Distinction
- **Verified Software & Synthetic Fixtures:** All gates, storage calculations, missing-run audits, blocked/ready container probes, license validation without secret leakage, and synthetic derivative validation passed cleanly under `pytest -q` (`54 passed`).
- **Real `ds003126` & Container Execution:** Not claimed as verified or executed because raw `ds003126` is absent locally and no working `fMRIPrep` container runtime exists here or on unprivileged standard Colab.

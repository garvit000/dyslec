# New Laptop Setup & Environment Restoration Report (Prompt 10C-PRE)

**Research Title:** *Advancing Early Detection of Dyslexia by Leveraging AI and Neuroimaging for Enhanced Diagnosis*  
**Migration Audit Date:** 2026-12-22  
**Repository Commit:** `59ccb55` (`main`, synced `0` ahead / `0` behind `origin/main`)

---

## 1. Host Hardware & System Specifications (`VERIFIED`)

| Component | Measured Value | Status |
| :--- | :--- | :---: |
| **Operating System** | `Windows-11-10.0.26300-SP0` (`AMD64`) | `VERIFIED` |
| **CPU** | Intel64 Family 6 Model 186 Stepping 2 (`12` logical CPUs) | `VERIFIED` |
| **RAM** | `15.70 GB` total (`5.55 GB` available at audit) | `VERIFIED` |
| **GPU / VRAM** | `NVIDIA GeForce RTX 4050 Laptop GPU` (`6,141 MiB`) | `VERIFIED` |
| **Disk Storage** | `63.24 GB` free / `475.65 GB` total | `VERIFIED` |
| **Git** | `git version 2.53.0.windows.2` (`C:\Program Files\Git\cmd\git.EXE`) + `gh` CLI | `VERIFIED` |
| **Python** | `Python 3.13.12` (`C:\Users\Garvit\miniconda3\python.exe`) | `VERIFIED` |
| **Node.js / npm** | `C:\Program Files\nodejs\npm.CMD` (`node.EXE` present; `bl` CLI not installed) | `VERIFIED` |

---

## 2. Virtual Environment Restoration & Package Compatibility (`RESTORED`)

- **Virtual Environment Created:** `.venv` (`C:\Users\Garvit\Projects\dyslec\.venv`, gitignored) via `python -m venv .venv`, with editable package installation `pip install -e ".[ml,dev]" nibabel nilearn requests`.
- **Restored Packages in `.venv`:** `dyslec 0.2.0` (editable), `numpy 2.5.5`, `pandas 3.1.2`, `scipy 1.18.1`, `scikit-learn 1.7.2`, `pyarrow 27.0.0`, `lightgbm 4.7.0`, `xgboost 3.5.0`, `imbalanced-learn 0.14.2`, `optuna 5.1.0`, `shap 0.54.1`, `matplotlib 3.11.2`, `seaborn 0.13.2`, `nibabel 5.5.0`, `nilearn 0.13.1`, `requests 2.34.2`, `pytest 9.2.0`, `ruff 0.17.8`.
- **Optional Packages Not Installed (Not Required for Prompt 10C Brainlife Execution):** `pybids`, `dipy`, `pymovements`; `tensorflow 2.21.0` remains available in system `miniconda3` `base` for legacy `model/`.
- **Compatibility Audit Findings:**
  1. **`scikit-learn 1.10.0` incompatibility (Resolved in `.venv`):** Unbounded `pyproject.toml` initially pulled `scikit-learn 1.10.0`, which removed `LogisticRegression(penalty=...)` and broke `experiment_c.py` and `etdd70_runner.py`. Downgrading `.venv` to **`scikit-learn==1.7.2`** resolved both failures cleanly without altering source code.
  2. **`nilearn 0.13.1` / `0.14.1` `NiftiLabelsMasker` bug (Observed in 1 test):** `src/dyslec/features/mri_roi_masker.py:63` assumes `masker.labels_` excludes background label `0`, causing `IndexError` in `test_bold_mask_atlas_bridge_and_s2_gm_fallback` when `nilearn` is installed (the old laptop lacked `nilearn`, so tests exercised the NumPy fallback). Preserved `src/` untouched pending approval.
- **Path Portability Audit:** Scanned `src/**/*.py`, `configs/**/*.yaml`, and `scripts/*.py` — **0** hardcoded old-laptop absolute paths (`Alankriti Rastogi` / `C:\Users`) found in code or configs (old paths appear only in historical `.md` reports).

---

## 3. Neuroimaging Environment Status (`BLOCKED` Locally / `NOT_REQUIRED` for Brainlife Pilot)

- **Local Containers & Binaries:** `docker` not installed; `WSL2` has no installed Linux distributions; `apptainer`, `singularity`, `fmriprep`, `recon-all`, `antsRegistration`, `bet`, `bids-validator` absent (`BLOCKED` for local MRI preprocessing).
- **Previously Selected Zero-Budget Strategy (Prompt 10B/10C):** Remote execution via **Brainlife.io** (`app-fmriprep` `5c61c69f14027a01b14adcb3`, `nipreps/fmriprep:24.1.1` on `quartz @ IU` / `slurm147`). Local Docker/Apptainer/FreeSurfer installation is **`NOT_REQUIRED`** on this laptop for the Brainlife pilot, preserving the zero-budget constraint and avoiding large duplicate installations.
- **FreeSurfer Licence:** `FS_LICENSE` unset and `environments/freesurfer_license.txt` absent (`USER_ACTION_REQUIRED` if running local/custom containers; Brainlife `app-fmriprep` uses cluster `$FREESURFER_LICENSE` when `fsin` is omitted).

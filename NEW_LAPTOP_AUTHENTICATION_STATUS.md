# New Laptop External Authentication Status (Prompt 10C-PRE)

**Date:** 2026-12-22  
**Security Policy:** Zero credentials, tokens, passwords, or keys were printed, stored in repo files, or committed.

---

## 1. Authentication Status Matrix

| Service | Status | Evidence Observed | Required Action |
| :--- | :---: | :--- | :--- |
| **GitHub (`origin/main`)** | **`VERIFIED`** | `gh auth status`: logged in as `garvit000` (keyring); `git ls-remote origin HEAD` -> `59ccb55b...` (`ahead=0, behind=0`) | None |
| **Brainlife.io (`app-fmriprep`)** | **`USER_ACTION_REQUIRED`** | `npm.CMD` available; `bl` CLI absent (`None`); `BRAINLIFE_JWT` unset; `~/.config/brainlife.io/.jwt` absent | Install `bl` CLI (`npm install -g brainlife`) and run `bl login --ttl 7` |
| **Kaggle CLI / API** | **`USER_ACTION_REQUIRED`** | `kaggle 1.7.4.5` (`kaggle.EXE`) installed; `~/.kaggle/kaggle.json` and `KAGGLE_USERNAME`/`KAGGLE_KEY`/`KAGGLE_API_TOKEN` absent | Place `kaggle.json` in `C:\Users\Garvit\.kaggle\kaggle.json` (or set env vars) |
| **NSG-R (CIPRES REST)** | **`USER_ACTION_REQUIRED`** | `NSG_USERNAME`, `NSG_PASSWORD`, `NSG_APP_KEY`, `NSGR_APP_KEY` all unset | Only needed if using NSG-R fallback (note: active NSG-R `/tool` registry lacks `fMRIPrep`) |
| **FreeSurfer Licence** | **`USER_ACTION_REQUIRED`** | `FS_LICENSE` unset; `environments/freesurfer_license.txt` & `license.txt` absent | Register free academic licence if running local/custom MRI containers |

---

## 2. Exact Manual Commands for the User (Run Outside Git)

### A. Brainlife.io (Primary Zero-Budget MRI Backend for Prompt 10C)
```powershell
npm install -g brainlife
bl login --ttl 7
bl profile
bl project query
```
*(After login, provide your target Brainlife `--project-id` and explicit confirmation for uploading `sub-047EPKL011005` and submitting `app-fmriprep`.)*

### B. Kaggle (Optional for Downstream Extraction Notebooks)
1. Sign in to `https://www.kaggle.com/settings` -> **API** -> **Create New Token** to download `kaggle.json`.
2. Save it to `C:\Users\Garvit\.kaggle\kaggle.json` (never inside the repository).

### C. NSG-R (Optional Fallback Only)
If NSG-R is ever used, register at `https://www.nsgr.sdsc.edu/` and set `NSG_USERNAME`, `NSG_PASSWORD`, and `NSG_APP_KEY` in your user environment (never inside the repo).

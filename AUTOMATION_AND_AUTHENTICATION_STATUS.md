# Automation & Authentication Status (Prompt 9E)

**Audit Source:** `python scripts/antigravity_controller.py doctor` (**`VERIFIED_AND_WORKING`**)  
**Security Policy:** Zero tokens, passwords, OTPs, or FreeSurfer licence contents are stored in repository files or printed in logs.

---

## 1. Exact Credential & Tool Probe Results

| System | Binary / Client | Credential Check | Required User Authorization | Status |
| :--- | :--- | :--- | :--- | :---: |
| **Local Git / GitHub** | `C:\Program Files\Git\cmd\git.EXE` (`gh`: `None`) | Branch `main` tracking `origin/main` (`ahead 18+`) | Explicit approval for `git push origin main` (`push-github --confirm-push`) | **`VERIFIED_AND_WORKING`** (`EXTERNAL_APPROVAL_REQUIRED` to push) |
| **Kaggle API** | `requests 2.33.1` REST client (`kaggle` CLI: `None`) | `KAGGLE_USERNAME`/`KAGGLE_KEY` & `~/.kaggle/kaggle.json`: **`False`** | User supplies `kaggle.json` / env vars + completes Kaggle phone verification once | **`AUTHENTICATION_REQUIRED`** |
| **NSG-R REST API** | `requests 2.33.1` + XML parser (`NSGRestClient`) | `NSG_USERNAME`, `NSG_PASSWORD`, `NSG_APP_KEY`: **`False`** | User registers academic NSG-R account & sets env vars locally inside environment | **`AUTHENTICATION_REQUIRED`** |
| **FreeSurfer Licence** | `validate_freesurfer_license()` | Absent locally | User provides private academic `license.txt` outside Git before `recon-all` | **`AUTHENTICATION_REQUIRED`** |
| **Local Container (`docker`/`apptainer`)** | `docker.EXE` (`28.4.0`), `apptainer`: `None` | Docker daemon pipe inaccessible (`Access is denied`) | Not usable locally (`12.07 GB` free disk) | **`BLOCKED`** |
| **ETDD70 Checksums** | `verify_etdd70_hashes()` | All `6` digests verified exact match (`True`) | None (frozen & protected) | **`VERIFIED_AND_WORKING`** |

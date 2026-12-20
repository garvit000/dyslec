# ds003126 Kaggle Runtime Feasibility Report (Revised Prompt 9C)

**Research Title:** *Advancing Early Detection of Dyslexia by Leveraging AI and Neuroimaging for Enhanced Diagnosis*  
**Date:** 2026-12-20 | **Primary Diagnostic Notebook:** [Kaggle_Runtime_Diagnostics.ipynb](file:///C:/Users/Alankriti%20Rastogi/Desktop/dyslexia/dyslec/notebooks/mri/Kaggle_Runtime_Diagnostics.ipynb)  
**Helper Module:** [kaggle_mri.py](file:///C:/Users/Alankriti%20Rastogi/Desktop/dyslexia/dyslec/src/dyslec/preprocessing/kaggle_mri.py) (`IMPLEMENTED_AND_TESTED_LOCALLY`)

---

## 1. Documented Platform Specifications vs. Live Execution Status

| Environment | Documented Specs (Verified via Official Docs / Web Search) | Container / `fMRIPrep 24.1.1` Feasibility | Live Account Status |
| :--- | :--- | :---: | :--- |
| **Primary: Kaggle Notebooks** | `4` vCPUs, `~29–30 GB` RAM, **`20 GB` `/kaggle/working` persistent output limit**, larger ephemeral `/kaggle/tmp`, **`12h` max session** (`20m` idle timeout), internet requires **phone verification** | **`BLOCKED_BY_EXTERNAL_DEPENDENCY`** for nested Docker/Apptainer inside standard Kaggle containers (unprivileged container lacks `docker.sock` and Apptainer user namespaces) | **`IMPLEMENTED_AND_TESTED_LOCALLY`** (`run_kaggle_runtime_diagnostics` ready; live Kaggle execution awaiting user push + phone-verified run) |
| **Backup 1: Neuroscience Gateway (`nsgportal.org`)** | Free for academic/student/non-profit neuroscience users (`NSF ACCESS`/`NIH`); HPC/XSEDE/OSG backend (`SDSC Expanse` etc.); Singularity container support; native **`FreeSurfer` (e.g., `7.1.1` / `FREESURF_EXPANSE`)** & REST API (`nsgr.sdsc.edu`) | **Highest zero-budget probability for real FreeSurfer + HPC preprocessing** | Account access **unconfirmed** until user registers academic/student NSG account |
| **Backup 2: Google Colab Free** | `~12.7 GB` RAM, `~60–100 GB` ephemeral disk, up to `12h` session, **no Google Drive required** | **`BLOCKED_BY_EXTERNAL_DEPENDENCY`** (Docker unsupported/prohibited in Colab runtimes; low RAM relative to `~12+ GB` fMRIPrep + FreeSurfer peak) | Fallback only for BIDS inspection / lightweight feature ML if Kaggle unavailable |

---

## 2. What Kaggle Can vs. Cannot Run Safely
- **Feasible in Kaggle (`ZERO_BUDGET`):** Live OpenNeuro `ds003126 v1.4.0` (`~3.84 GB`) download to `/kaggle/tmp`, SHA-256 checksum audit, BIDS/missing-events eligibility audit, `nilearn` downstream task-fMRI GLM & ROI extraction (once preprocessed derivatives are mounted as a private Kaggle Dataset / URL), central MRI QC, and `5×3` nested-CV ML (`ETDD70` / real MRI tables).
- **Not Guaranteed Inside Kaggle:** Full containerized `nipreps/fmriprep:24.1.1` execution without host Docker daemon / Apptainer runtime (`Kaggle_Runtime_Diagnostics.ipynb` tests `check_container_runtime_feasibility` live first and refuses to pretend unsupported software works).

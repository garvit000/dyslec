# ds003126 Google Colab Execution Guide (Prompt 9B)

**Research Title:** *Advancing Early Detection of Dyslexia by Leveraging AI and Neuroimaging for Enhanced Diagnosis*  
**Notebook:** [DS003126_Colab_Environment_and_Preprocessing_Pilot.ipynb](file:///C:/Users/Alankriti%20Rastogi/Desktop/dyslexia/dyslec/notebooks/mri/DS003126_Colab_Environment_and_Preprocessing_Pilot.ipynb)  
**Supporting Modules:** [colab_mri.py](file:///C:/Users/Alankriti%20Rastogi/Desktop/dyslexia/dyslec/src/dyslec/preprocessing/colab_mri.py), [acquire_ds003126.py](file:///C:/Users/Alankriti%20Rastogi/Desktop/dyslexia/dyslec/scripts/acquire_ds003126.py), [audit_ds003126_cohort.py](file:///C:/Users/Alankriti%20Rastogi/Desktop/dyslexia/dyslec/scripts/audit_ds003126_cohort.py)

---

## 1. Step-by-Step Usage Instructions

1. **Select a CPU-Sufficient Colab Runtime (GPU Not Required):** Clone `dyslec` into `/content/dyslec` and install dependencies (`pip install -e .`). Open [DS003126_Colab_Environment_and_Preprocessing_Pilot.ipynb](file:///C:/Users/Alankriti%20Rastogi/Desktop/dyslexia/dyslec/notebooks/mri/DS003126_Colab_Environment_and_Preprocessing_Pilot.ipynb).
2. **Run Sections 1–4 (`Runtime Audit`, `Drive Mount`, `Storage Gate`, `Discovery`):**
   - Set `MOUNT_GOOGLE_DRIVE = True` only inside interactive Colab when authorising Drive (`/content/drive`).
   - Verify local `/content` scratch (`>= 42.5 GB` peak upper estimate) and Drive persistent space (`>= 21–25 GB`) pass `assess_mri_storage_budget`.
3. **Dataset Acquisition Gate (`Section 5`):**
   - Leave `CONFIRM_DATASET_DOWNLOAD = False` if `ds003126 v1.4.0` already exists on Drive.
   - Change `CONFIRM_DATASET_DOWNLOAD = True` explicitly only after verifying destination paths and storage to run `acquire_ds003126(..., expected_version="1.4.0")`.
4. **Integrity, BIDS Validation & Cohort Recalculation (`Sections 6–8`):**
   - Runs SHA-256 verification, `check_bids_structure`, `bids-validator` (if present), `build_ds003126_eligibility_manifests`, and `audit_ds003126_missing_events_and_metadata`.
5. **Container Runtime Feasibility & FreeSurfer Gate (`Sections 9–10`):**
   - If `check_container_runtime_feasibility("24.1.1")` prints **`BLOCKED`** (expected on standard Colab lacking Docker daemon / Apptainer), **STOP**. Transfer execution to Linux HPC (`configs/environments/hpc.yaml`) or Ubuntu Cloud VM (`configs/environments/cloud_vm.yaml`).
   - If container execution is verified `READY`, upload your personal registered `freesurfer_license.txt` to `/content/drive/MyDrive/Dyslec_MRI/secrets/freesurfer_license.txt` (never commit to Git) and run Section 10.
6. **Single-Subject Pilot & QC (`Sections 11–15`):**
   - Inspect dry-run command first; set `CONFIRM_FMRIPREP_PILOT = True` only for `sub-047EPKL011005`; validate outputs (`validate_fmriprep_pilot_outputs`) and manually inspect `sub-047EPKL011005.html` before marking `VISUAL_QC_APPROVED = True`.

---

## 2. Scientific Preservation Reminders
- **ETDD70 (`N=70`)** is frozen; **never** merge `ETDD70` and `ds003126` into paired participant observations.
- Keep `taran_2024` blocked (`BLOCKED_PENDING_PERMISSION`).
- Do **not** run batch processing (`58` participants), feature extraction, model training, or `1,000`-permutation runs inside Colab without checkpointing and verified runtime capacity.

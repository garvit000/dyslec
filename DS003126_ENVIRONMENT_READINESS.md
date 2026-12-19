# ds003126 Environment Readiness & HPC/Cloud Execution Plan (Prompt 9A)

**Research Title:** *Advancing Early Detection of Dyslexia by Leveraging AI and Neuroimaging for Enhanced Diagnosis*  
**Date:** 2026-12-19 | **Target Workload:** OpenNeuro `ds003126` (`58` participants: `42` primary + `16` exploratory `SpD`)

---

## 1. Verified Local Environment Inventory (Facts)

| Component | Observed Local Status | Verdict |
| :--- | :--- | :---: |
| **OS / Python** | `Windows-10-10.0.26200-SP0` / Python `3.10.6` | **PASS** (for lightweight orchestration/ETDD70) |
| **CPUs Visible to Python** | `4` (`os.cpu_count()`) | **WARNING** (insufficient for batch fMRIPrep) |
| **Free Disk Space (`C:`)** | **`11.78 GB` / `236.98 GB`** | **FAIL** (below `15.0 GB` reserve in `local_windows.yaml` and far below `~30–50 GB` MRI peak) |
| **Docker CLI** | `Docker version 28.4.0` binary present, **`Access is denied` loading `.docker/config.json`** | **NOT USABLE IN SANDBOX / UNVERIFIED DAEMON** |
| **WSL2** | `wsl.exe` present, **`Wsl/E_ACCESSDENIED`** | **UNAVAILABLE / UNVERIFIED** |
| **Apptainer / Singularity** | `NOT_FOUND` | **NOT AVAILABLE LOCALLY** |
| **Native Neuroimaging Tools** | `fmriprep`, `freesurfer`, `recon-all`, `fsl`, `antsRegistration`, `mriqc`, `bids-validator`: **all `NOT_FOUND`** | **NOT AVAILABLE LOCALLY** |
| **Python Neuroimaging Libraries** | `nibabel 5.4.2` installed; `nilearn`, `pybids`, `dipy`, `nipype`, `fmriprep`, `mriqc`: **`NOT_INSTALLED`** | **INSUFFICIENT FOR MRI FEATURE EXTRACTION LOCALLY** |

**Local Readiness Verdict:** **LOCAL FULL-SCALE `fMRIPrep` EXECUTION IS INFEASIBLE (`FAIL` on disk `11.78 GB` & missing Linux container runtime).**

---

## 2. Conservative Resource Estimates (Assumptions Clearly Marked)

Based on `3.839 GB` raw `ds003126` (`58` T1w + `174` BOLD runs):
- **Container Image (`nipreps/fmriprep:24.1.1`):** `~12–15 GB` (Docker/Apptainer SIF).
- **TemplateFlow Cache (`MNI152NLin2009cAsym:res-2`, fsaverage):** `~1.5–2.5 GB`.
- **Per-Subject Scratch (`work/`):** `~4–8 GB` per participant (`~10–25 GB` peak for 1–3 concurrent subjects).
- **Permanent Derivatives (`58` participants):**
  - *With FreeSurfer `recon-all`:* `~12–20 GB` (`~200–350 MB`/subject including `sourcedata/freesurfer`).
  - *With `--fs-no-reconall` (volume-only fallback):* `~6–10 GB`.
- **Compute & RAM:** `>= 16–32 GB` RAM (`--mem-mb 12000`–`24000` per subject, `8–16` CPUs, `~2–6 hours`/subject with `recon-all`, `~30–60 min`/subject with `--fs-no-reconall`).
- **Minimum Target Host Storage:** `>= 60–100 GB` free scratch/storage (consistent with `configs/environments/hpc.yaml` `min_free_disk_gb: 50.0` and `cloud_vm.yaml`).

---

## 3. Generic Portable HPC / Cloud Execution Strategy (Do Not Execute Until Approved)

Both **Linux HPC (Slurm + Apptainer/Singularity)** and **Cloud Linux VM (Ubuntu 22.04 + Docker)** are already supported by `configs/environments/{hpc,cloud_vm}.yaml`, `scripts/run_fmriprep_pilot.py`, and `scripts/run_fmriprep_batch.py`:

1. **Software & Pinned Container:** `nipreps/fmriprep:24.1.1` (pinned tag; never `latest`) + registered academic FreeSurfer `license.txt` (`https://surfer.nmr.mgh.harvard.edu/registration.html`).
2. **Data Policy (`allow_cloud_upload: false`):** Preserve `ds003126` `CC0` provenance; never upload or mix `taran_2024` (blocked) or `ETDD70` without explicit approval.
3. **Directory Layout:**
   - Raw BIDS (read-only mount `/data:ro`): `<env.raw_data_dir>/ds003126`
   - Derivatives (`/out`): `<env.processed_data_dir>/ds003126/fmriprep`
   - Scratch (`/work`): `<env.temp_work_dir>/fmriprep_pilot` or `fmriprep_batch`
   - TemplateFlow (`TEMPLATEFLOW_HOME=/templateflow`): `<data_root>/templateflow`
4. **Resumability, Validation & Cleanup:** `PortableFMRIPrepBatchRunner` checkpoints each subject in `outputs/preprocessing/ds003126/fmriprep_status.json`, checks `StorageManager.ensure_disk_reserve()`, verifies `sub-*.html` + derivative directory before marking `completed`, and cleans per-subject `work/` only after validation passes.
5. **Template Commands (Dry-Run First, Pilot Before Batch):**
   ```bash
   # Step 1: Acquire/verify ds003126 v1.4.0 & eligibility manifests on target Linux host
   PYTHONPATH=src python scripts/acquire_ds003126.py
   PYTHONPATH=src python scripts/audit_ds003126_cohort.py

   # Step 2: Dry-run single-participant pilot (sub-047EPKL011005)
   PYTHONPATH=src python scripts/run_fmriprep_pilot.py --env configs/environments/hpc.yaml --runtime apptainer

   # Step 3 (Only after approval + FreeSurfer license.txt placed): Execute pilot
   PYTHONPATH=src python scripts/run_fmriprep_pilot.py --env configs/environments/hpc.yaml --runtime apptainer --execute

   # Step 4 (After pilot QC passes): Resumable primary batch (limit 10/job)
   PYTHONPATH=src python scripts/run_fmriprep_batch.py --env configs/environments/hpc.yaml --runtime apptainer --limit 10 --execute
   ```

## 4. Unresolved Questions
1. Which external environment (institutional Slurm HPC vs. dedicated Cloud Linux VM) will be provisioned for Prompt 9B/10?
2. Is a FreeSurfer academic `license.txt` already registered by the research team?

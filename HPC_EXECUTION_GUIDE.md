# HPC Execution Guide (`ds003126` MRI Preprocessing)

**Target Workload:** OpenNeuro `ds003126` v1.4.0 (`58` children, `3.839 GB` raw, `fMRIPrep 24.1.1`)  
**Recommended Primary Environment:** Institutional HPC (Linux + Slurm + Apptainer/Singularity)  
**Portable Config & Scripts:** `configs/environments/hpc.yaml`, `scripts/run_fmriprep_pilot.py`, `scripts/run_fmriprep_batch.py`

---

## 1. Resource & Permission Requirements

- **Compute:** `16` CPU cores, `48 GB` RAM per single-subject/small-batch job (supports full FreeSurfer cortical surface reconstruction + `fMRIPrep` without swap pressure).
- **Storage:** `>= 50 GB` scratch space (`temp_work_dir`) + `~10–12 GB` permanent derivatives + `~15 GB` SIF container & TemplateFlow cache.
- **Credentials / Licences:** FreeSurfer `license.txt` (`https://surfer.nmr.mgh.harvard.edu/registration.html`). Dataset `ds003126` is `CC0` (public domain).

---

## 2. Exact Setup & Execution Commands (Do Not Run Until Approved)

```bash
# 1. Build pinned Apptainer/Singularity image once
mkdir -p containers data/templateflow
apptainer build containers/fmriprep-24.1.1.sif docker://nipreps/fmriprep:24.1.1

# 2. Dry-run single-participant pilot command (sub-047EPKL011005)
PYTHONPATH=src python scripts/run_fmriprep_pilot.py --env configs/environments/hpc.yaml --runtime apptainer

# 3. Execute single-participant pilot (after approval)
PYTHONPATH=src python scripts/run_fmriprep_pilot.py --env configs/environments/hpc.yaml --runtime apptainer --execute

# 4. Execute resumable cohort batching (42 primary + optional 16 exploratory SpD)
PYTHONPATH=src python scripts/run_fmriprep_batch.py --env configs/environments/hpc.yaml --runtime apptainer --limit 10 --execute
```

## 3. Resumability, QC & Derivative Transfer

- `PortableFMRIPrepBatchRunner` checkpoints per-subject completion in `outputs/preprocessing/ds003126/fmriprep_status.json`, verifies `sub-*.html` + derivative directory existence, enforces `StorageManager.ensure_disk_reserve()`, and cleans per-subject `work/` directories only after validation passes.
- Only verified `derivatives/fmriprep/` BIDS outputs, HTML QC reports, and extracted ROI/GLM tables need to be transferred back locally.

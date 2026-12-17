# MRI Environment & Storage Readiness Report (Stage 5C)

**Target Dataset:** OpenNeuro `ds003126` v1.4.0 (`3.839 GB` raw, `58` children, no `derivatives/`)  
**Audit Date:** 2026-12-18

---

## 1. Inspected Host & WSL2 Environment

- **OS:** Windows 11 (`10.0.26300`)
- **CPU / RAM / GPU:** `12` logical CPUs, **`15.70 GB` RAM**, RTX 4050 (6 GB VRAM — does not accelerate standard CPU `fMRIPrep` / `FreeSurfer`)
- **Windows Free Storage:** **`51.53 GB` free** / `475.65 GB` total
- **WSL2 Status:** WSL2 enabled (`Default Version: 2`), **0 Linux distributions currently installed** (`Windows Subsystem for Linux has no installed distributions`)
- **Docker Status:** **Not installed** (`FileNotFoundError`)

---

## 2. Container, Licence & Storage Requirements (`nipreps/fmriprep:24.1.1`)

| Component | Estimated / Documented Requirement | Notes |
| :--- | :--- | :--- |
| **Pinned `fMRIPrep` Image** | `nipreps/fmriprep:24.1.1` (~10–15 GB pulled + extracted) | Requires Docker Desktop + WSL2 Ubuntu (or Apptainer/Singularity on HPC) |
| **FreeSurfer Licence** | Free academic `license.txt` (~100 bytes) | Mandatory for `fMRIPrep`; register at `https://surfer.nmr.mgh.harvard.edu/registration.html` |
| **TemplateFlow (`MNI152NLin2009cAsym`)** | ~1–2 GB | Cached across runs; mounted into container |
| **Permanent Derivatives (`58` subjects)** | ~6–10 GB (Est.) | Stored under `data/processed/ds003126/fmriprep/` |
| **Temporary `work/` (1–3 subjects/batch)** | ~10–18 GB (Est.) | Cleaned per batch after QC verification |
| **WSL2 `ext4.vhdx` Overhead + Reserve** | >=15 GB Windows free reserve | Total local Docker + `work/` peak (~30–35 GB) leaves very tight margin on **51.53 GB free** |

---

## 3. Comparison of Feasible Preprocessing Options

| Option | Scientific Validity | Hardware Feasibility on Host | Verdict |
| :--- | :--- | :--- | :--- |
| **A. `fMRIPrep` via Docker + WSL2 (Local)** | **Gold standard** (motion, susceptibility/registration, CompCor/confounds, BIDS derivatives) | **Tight:** 15.70 GB RAM & 51.53 GB free require 1-subject batching (`--mem-mb 10000`–`12000`), `--fs-no-reconall` or careful swap, and strict `work/` cleanup | **Feasible Locally with Strict Limits** (Pilot Required First) |
| **B. `fMRIPrep` via HPC / Cloud Linux VM** | **Gold standard** (full `FreeSurfer` recon-all + `fMRIPrep` without compromise) | **Optimal:** >=32–64 GB RAM, >=100 GB scratch, zero Windows/WSL2 virtual-disk bloat | **Recommended Primary Option** (if HPC/cloud VM is available) |
| **C. Established FSL + ANTs + Nilearn GLM** | Valid if full motion (`MCFLIRT`), registration (`ANTs`), & confound pipelines are built; **Nilearn alone is NOT sufficient** | Moderate RAM; lacks standardised `fMRIPrep` QC/surface pipelines | **Fallback Only** if neither Option B nor Option A can run |

---

## 4. Exact Installation Instructions (Do NOT Execute Until Approved)

### For Option B (Recommended HPC / Linux VM with Apptainer/Singularity):
```bash
apptainer build fmriprep-24.1.1.sif docker://nipreps/fmriprep:24.1.1
```

### For Option A (Local Windows 11 + WSL2 + Docker Desktop):
1. Install WSL2 Ubuntu distribution (from an elevated PowerShell):
   ```powershell
   wsl --install -d Ubuntu-22.04
   ```
2. Configure `C:\Users\Garvit\.wslconfig` to cap WSL2 RAM (leaving headroom for Windows 11):
   ```ini
   [wsl2]
   memory=11GB
   processors=6
   swap=8GB
   ```
3. Install Docker Desktop for Windows (selecting **Use WSL 2 based engine**), then pull the pinned image:
   ```powershell
   docker pull nipreps/fmriprep:24.1.1
   ```
4. Register for a free FreeSurfer `license.txt` and place it at `environments/freesurfer_license.txt` (gitignored if personal, or outside repo).

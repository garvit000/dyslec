# MRI Preprocessing Readiness (`ds003126` v1.4.0)

**Target Dataset:** OpenNeuro `ds003126` v1.4.0 (58 children, 3.84 GB raw, no `derivatives/`).  
**Host Hardware:** Windows 11, 12 logical CPUs, **15.70 GB RAM**, **59.59 GB free disk**, **WSL2 available**, **Docker not installed**.

---

## 1. Environment & Container Requirements

- **Docker + WSL2:** `fMRIPrep` and `FreeSurfer` do not run natively on Windows. Docker Desktop (configured with the WSL2 backend and memory limit set to **12 GB** in `.wslconfig`) is required for containerised `nipreps/fmriprep`.
- **FreeSurfer Licence:** `fMRIPrep` requires a free academic `license.txt` from FreeSurfer (`https://surfer.nmr.mgh.harvard.edu/registration.html`), mounted into the container (`-v /path/to/license.txt:/opt/freesurfer/license.txt:ro`).

---

## 2. Resource Allocation & Execution Strategy

- **Single-Participant Pilot First:** Run `fMRIPrep` on 1 participant (`sub-047EPKL011005`) with `--participant-label 047EPKL011005 --nthreads 4 --omp-nthreads 2 --mem-mb 12000 --fs-no-reconall` (initially, or full recon-all if sMRI morphometry is included) to benchmark actual wall-clock time, RAM peak, and scratch size.
- **Single-Participant Batching:** Process 1–3 subjects per batch (rather than all 58 simultaneously) to stay within 15.70 GB RAM.
- **Scratch & Safe Cleanup:** Keep `work/` on local SSD, verify BIDS derivatives + HTML QC reports (`FD`, `DVARS`, registration alignment), then delete `work/` after each batch so peak disk usage stays ~25–32 GB (safely under 59.59 GB free).
- **Known `ds003126` v1.4.0 Exclusion:** Drop `sub-047EPKL012017` run 2 (aborted after 4 trials, no `_events.tsv`).

---

## 3. Scientifically Valid Alternatives if `fMRIPrep` is Infeasible Locally

1. **Cloud / Institutional HPC:** Run official `nipreps/fmriprep` Singularity/Apptainer container on HPC/Colab/cloud with >=32 GB RAM and import verified `derivatives/` back to `data/processed/ds003126/`.
2. **WSL2 FSL / ANTs / Nilearn Pipeline (Task-fMRI Only):** If full FreeSurfer surface reconstruction is infeasible on 15.70 GB RAM, perform validated slice-timing/motion correction (`MCFLIRT` / `FSL`), MNI registration (`ANTs` / `FLIRT`), CompCor/24-parameter confound regression, and first-level GLM (`nilearn.glm.first_level.FirstLevelModel`)—documenting clearly that cortical thickness/surface area (`sMRI`) is omitted rather than approximated.

# ds003126 fMRIPrep & Neuroimaging Software Compatibility Report (Revised Prompt 9C)

**Target Image:** `nipreps/fmriprep:24.1.1` (`MNI152NLin2009cAsym:res-2` + `FreeSurfer` cortical reconstruction)  
**Local & Standard Cloud Container Status:** **`BLOCKED_BY_EXTERNAL_DEPENDENCY`**

---

## 1. Compatibility Assessment
1. **Docker & Apptainer in Kaggle Notebooks & Colab Free:**
   - Standard Kaggle kernels execute inside an unprivileged container (`kaggle/python`) without access to `/var/run/docker.sock` or Linux user namespaces required by Apptainer/Singularity. Standard Colab Free likewise blocks nested Docker daemons.
   - Installing `pip install fmriprep` alone does **not** install `ANTs`, `FSL`, `AFNI`, `FreeSurfer`, or `connectome-workbench` binaries. `Kaggle_Runtime_Diagnostics.ipynb` and [colab_mri.py](file:///C:/Users/Alankriti%20Rastogi/Desktop/dyslexia/dyslec/src/dyslec/preprocessing/colab_mri.py) (`check_container_runtime_feasibility`) test the live runtime explicitly and refuse to pretend partial Python packages equal `fMRIPrep 24.1.1`.
2. **Backup 1 — Neuroscience Gateway (`nsgportal.org`):**
   - Verified free for academic/student/non-profit neuroscience users via NSF ACCESS/NIH-funded clusters (Singularity-backed HPC execution + REST API `nsgr.sdsc.edu`).
   - Hosts native **`FreeSurfer`** (`FREESURF_EXPANSE` — produces genuine `lh.aparc.stats`, `rh.aparc.stats`, `aseg.stats`, and `eTIV` directly ingested by [mri_structural.py](file:///C:/Users/Alankriti%20Rastogi/Desktop/dyslexia/dyslec/src/dyslec/features/mri_structural.py)!). Requires student/PI registration confirmation before job submission.

---

## 2. Scientific Trade-Offs of Any Alternative Non-fMRIPrep Preprocessing Workflow
If containerized `fMRIPrep 24.1.1` cannot run on an approved Singularity/Docker host and a non-fMRIPrep fallback (`FreeSurfer` on NSG for sMRI + `FSL`/`nilearn` for functional motion/coregistration) is ever considered:
- **Structural MRI (Minor Impact if NSG `FreeSurfer` Used):** Running identical `FreeSurfer recon-all` on NSG preserves exact cortical thickness, surface area, subcortical volume, and `eTIV` fidelity (`Family S1`). Replacing `FreeSurfer` with MNI tissue probability (`Family S2`) loses cortical surface thickness vs. surface area separation.
- **Task-fMRI (Substantial Methodological Difference):** Skipping `fMRIPrep 24.1.1` eliminates standardized `ANTs` SyN skull-stripping/nonlinear registration, `bbregister` boundary-based BOLD-to-T1w alignment, and `fMRIPrep`'s automatic `aCompCor` (`WM`/`CSF` eroded masks) + `tCompCor` + consistent `confounds_timeseries.tsv` schema.
- **Recommendation:** Keep **`fMRIPrep 24.1.1` + `FreeSurfer`** on NSG / Singularity HPC / OpenNeuro cloud as the primary scientific standard, using **Kaggle** for OpenNeuro acquisition verification, cohort BIDS audits, downstream feature extraction (`mri_structural.py` / `mri_task_fmri.py`), and leakage-safe nested-CV ML (`mri_interface.py`).

# ds003126 Scientifically Valid Preprocessing Plan (Prompt 9A)

**Research Title:** *Advancing Early Detection of Dyslexia by Leveraging AI and Neuroimaging for Enhanced Diagnosis*  
**Date:** 2026-12-19 | **Config:** `configs/preprocessing/ds003126.yaml`, `configs/experiments/mri_pilot.yaml`

---

## 1. Acquisition & Design Basis (Historical Records Requiring Pre-Run Check)
- **Dataset Modalities:** T1-weighted structural MRI (`58` participants, `(176, 224, 224)`, `1×1×1 mm`, `RAS`) + **Task-Based Functional MRI** (`task-read`, `174` runs across `58` participants, `(64, 64, 34, 123–130)`, `3×3×3.3 mm`, `TR = 2.34 s`, `LAS`).
- **Task vs. Resting-State Distinction:** `ds003126` BOLD scans are **task-based reading runs (`task-read`)**, *not* resting-state fMRI. `168 / 174` runs have `_events.tsv`; `6` runs lack `_events.tsv` (including all `3` runs of `sub-047EPKL012071`).

---

## 2. Structural MRI (`T1w`) Preprocessing Workflow
Executed via `nipreps/fmriprep:24.1.1` (full anatomical + surface pipeline recommended on HPC/Cloud; `--fs-no-reconall` only if RAM/storage strictly prohibits FreeSurfer):
1. **Validation & Reorientation:** BIDS check + NIfTI orientation standardization (`RAS` → canonical template space).
2. **Bias-Field Correction & Skull Stripping:** `N4BiasFieldCorrection` + `ANTs` brain extraction.
3. **Tissue Segmentation & Spatial Normalization:** `FAST` tissue probability maps (`GM`, `WM`, `CSF`) + nonlinear registration to `MNI152NLin2009cAsym:res-2`.
4. **Cortical Surface Reconstruction (Preferred on HPC/Cloud):** `FreeSurfer recon-all` (produces pial/white surfaces, regional cortical thickness, surface area, and subcortical volumes).
5. **QC Criteria:** Visual inspection of `sub-*.html` brain mask, T1-to-MNI alignment, and FreeSurfer pial/white boundaries.

---

## 3. Functional MRI (`task-read` BOLD) Preprocessing Workflow
1. **Head Motion Correction:** `MCFLIRT` 6-DOF rigid-body realignment + Framewise Displacement (`FD`) and `DVARS` estimation.
2. **Slice-Timing Correction (Conditional):** Apply **only if** `SliceTiming` metadata are verified present and consistent in `task-read_bold.json` on the target host (`TR = 2.34 s`); if `SliceTiming` is absent, pass `--ignore slicetiming` rather than guessing slice order.
3. **Susceptibility Distortion Correction (Conditional):** Verify on raw BIDS files whether `fmap/` fieldmaps or `PhaseEncodingDirection` exist; if absent, do not assume fieldmap SDC (document either no-SDC or explicitly evaluated `--use-syn-sdc` in the pilot).
4. **Coregistration & Normalization:** Boundary-based registration (`bbregister` / `FLIRT BBR`) to subject `T1w`, followed by single-step resampling to `MNI152NLin2009cAsym:res-2`.
5. **Confound Time-Series Extraction (`fMRIPrep` `desc-confounds_timeseries.tsv`):** Extract `24`-parameter Friston motion expansion (`6` params + derivatives + squares), `aCompCor` (`WM` + `CSF`), cosine high-pass drift terms, and `FD`/`DVARS` motion-outlier indicators (applied downstream inside first-level GLM, not baked destructively into preprocessed NIfTIs).
6. **Pre-Specified QC Thresholds (`configs/preprocessing/ds003126.yaml`):**
   - `mean_fd_mm <= 0.5` mm; motion-outlier volumes (`FD > 0.5 mm` or `DVARS > 1.5`) `<= 25.0%` per run; `min_valid_bold_runs >= 1` with `_events.tsv`.
7. **Handling Missing Runs & Non-Task Edge Case:**
   - **Never fabricate `_events.tsv`.**
   - Participants with `2/3` valid runs (`011041`, `011049`, `012017`) enter first-level fixed-effects contrast pooling across their valid runs.
   - `sub-047EPKL012071` (`0` event-backed runs) stays in **sMRI (`N=42`)** and is **excluded from task-GLM fMRI (`N=41`)**. (If exploratory task-regressed/resting-state connectivity is ever attempted on valid runs, background/intrinsic connectivity uses nuisance regression without task-timing assumptions, strictly separate from task GLM.)

---

## 4. Pilot-First Validation Gate (`sub-047EPKL011005`)
Run `scripts/run_fmriprep_pilot.py` on `sub-047EPKL011005` (`1` T1w + `3` valid BOLD runs) first to record actual wall-clock runtime, peak RAM, scratch `work/` size, derivative size, `mean FD`, and registration pass/fail before launching batch runs.

# Neurodesk Play Pilot Guide (`ds003126` v1.4.0 — `sub-047EPKL011005`)

**Status:** Ready for user login & execution (replaces Brainlife.io as zero-budget pilot backend)  
**Config:** [neurodesk_play.yaml](configs/environments/neurodesk_play.yaml)  
**Pilot Script:** [neurodesk_pilot_fmriprep.sh](scripts/neurodesk_pilot_fmriprep.sh)

---

## 1. One-Time Setup (Free, Outside Git)

1. **Sign in to Neurodesk Play** at https://play.neurodesk.org using your **GitHub account (`garvit000`)**. First-time registration approval typically takes up to ~24 hours.
2. **Get a free academic FreeSurfer `license.txt`** at https://surfer.nmr.mgh.harvard.edu/registration.html (required by `fMRIPrep` even with `--fs-no-reconall`). **Never commit `license.txt` to Git.**

---

## 2. Run the Single-Subject Pilot (`sub-047EPKL011005`)

1. Once approved, open **Neurodesk Play** in your browser and launch a **JupyterLab Terminal** or **Neurodesktop Terminal**.
2. Upload your `license.txt` to `~/license.txt` and upload `scripts/neurodesk_pilot_fmriprep.sh` to `~/` (or paste its contents into `~/neurodesk_pilot_fmriprep.sh`).
3. Run:
   ```bash
   chmod +x ~/neurodesk_pilot_fmriprep.sh
   bash ~/neurodesk_pilot_fmriprep.sh
   ```
   The script automatically:
   - Verifies/creates a writable FreeSurfer subjects directory (`~/freesurfer-subjects-dir`), exports `SUBJECTS_DIR`, and passes `--fs-subjects-dir`.
   - Reuses already-downloaded BIDS files in `~/dyslec_pilot/bids` and isolates outputs in version-scoped directories (`derivatives/fmriprep-25.2.8/` and `work/fmriprep-25.2.8/`) so incomplete `24.1.1` runs cannot mix with `25.2.8`.
   - Fetches any missing files from the **exact 11 pilot BIDS files (`~68.36 MB`) + root BIDS metadata** directly from OpenNeuro `ds003126` v1.4.0 (`CC0` public domain).
   - Loads **`fmriprep/25.2.8`** (LTS, unflagged) and refuses to silently fall back to flagged `24.1.1`.
   - Runs conservative volume-only `fMRIPrep` (`--fs-subjects-dir "${SUBJECTS_DIR}" --fs-no-reconall --output-spaces MNI152NLin2009cAsym:res-2 --nprocs 2 --omp-nthreads 2 --mem-mb 8000 --notrack --skip-bids-validation`) with **slice-timing correction enabled** (all three pilot BOLD run JSONs contain verified 34-slice descending `SliceTiming` arrays for `TR = 2.34 s`).
   - Verifies `sub-047EPKL011005.html` and packages outputs into `~/dyslec_pilot/sub-047EPKL011005_fmriprep-25.2.8_pilot.tar.gz`.

---

## 3. Bring Pilot Derivatives Back Locally

1. Download `~/dyslec_pilot/sub-047EPKL011005_fmriprep-25.2.8_pilot.tar.gz` from Neurodesk Play **before 30 days of inactivity** (Neurodesk purges inactive storage).
2. Extract it locally into `data/processed/ds003126/fmriprep_pilot/` (gitignored).
3. Tell Antigravity when it is downloaded so we can run the real quantitative `MRIQualityController` check (`mean FD <= 0.5 mm`, outliers `<= 25%`) and generate the real pilot QC report.

---

## 4. Scientific Notes & Limitations

- **Slice-timing correction is preserved** because all three `sub-047EPKL011005` BOLD run JSON sidecars (`run-01`, `run-02`, `run-03`) contain valid 34-slice descending `SliceTiming` arrays (`2.2525 s` down to `0 s`, `TR = 2.34 s`). Only the root `task-read_bold.json` omits `SliceTiming`.
- `--fs-no-reconall` produces genuine `fMRIPrep` **volume-space** derivatives (`MNI152NLin2009cAsym:res-2`) + real motion/confound regressors (`*_desc-confounds_timeseries.tsv`) within shared cloud limits, while skipping cortical surface reconstruction (`recon-all`). Surface-based morphometry (cortical thickness/area) would still require full FreeSurfer on an HPC or local WSL2+Docker environment.
- Single-subject pilot QC must pass before planning any cohort-scale processing.

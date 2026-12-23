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
   - Fetches the **exact 11 pilot BIDS files (`~68.36 MB`) + root BIDS metadata** directly from OpenNeuro `ds003126` v1.4.0 (`CC0` public domain) — no slow manual browser upload of `.nii.gz` files needed.
   - Loads `fmriprep/24.1.1` (or falls back to the available Neurodesk `fmriprep` module).
   - Runs conservative volume-only `fMRIPrep` (`--fs-no-reconall --output-spaces MNI152NLin2009cAsym:res-2 --ignore slicetiming --nprocs 2 --omp-nthreads 2 --mem-mb 8000`).
   - Verifies `sub-047EPKL011005.html` and packages outputs into `~/dyslec_pilot/sub-047EPKL011005_fmriprep_pilot.tar.gz`.

---

## 3. Bring Pilot Derivatives Back Locally

1. Download `~/dyslec_pilot/sub-047EPKL011005_fmriprep_pilot.tar.gz` from Neurodesk Play **before 30 days of inactivity** (Neurodesk purges inactive storage).
2. Extract it locally into `data/processed/ds003126/fmriprep_pilot/` (gitignored).
3. Tell Antigravity when it is downloaded so we can run the real quantitative `MRIQualityController` check (`mean FD <= 0.5 mm`, outliers `<= 25%`) and generate the real pilot QC report.

---

## 4. Scientific Notes & Limitations

- `--fs-no-reconall` produces genuine `fMRIPrep` **volume-space** derivatives (`MNI152NLin2009cAsym:res-2`) + real motion/confound regressors (`*_desc-confounds_timeseries.tsv`) within shared cloud limits, while skipping cortical surface reconstruction (`recon-all`). Surface-based morphometry (cortical thickness/area) would still require full FreeSurfer on an HPC or local WSL2+Docker environment.
- Single-subject pilot QC must pass before planning any cohort-scale processing.

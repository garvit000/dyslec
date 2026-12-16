# Final Dataset Verification

**Research Title:** *Advancing Early Detection of Dyslexia by Leveraging AI and Neuroimaging for Enhanced Diagnosis*  
**Date:** 2026-12-17

---

## 1. Summary of the Three Finalised Datasets

| Dataset ID | Source & Version / Commit | Modality & Role | Verified Raw Size | Verified Participants & Labels | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `ds003126` | [OpenNeuro v1.4.0](https://openneuro.org/datasets/ds003126/versions/1.4.0) (`doi:10.18112/openneuro.ds003126.v1.4.0`) | **Primary Child Neuroimaging:** 3T Task-fMRI (`task-read`) + T1w sMRI | **3.84 GB** (639 files; no `derivatives/`) | **58 children** (8–13 yrs, mean 9.05): **20 `dyslexia`**, **22 `TD`**, **16 `SpD`** | **Verified** |
| `taran_2024` | [GitHub `yastrip/ml-dyslexia-cortex`](https://github.com/yastrip/ml-dyslexia-cortex) (`5e189f714d1409ce5c8a9f9c5f570b31adf58a9d`) | **Secondary Child Neuroimaging:** Resting-state fMRI connectivity (Power-264 atlas, 7 networks) | **38,495 KB (~37.6 MB)** (uncompressed `.zip` size pending approval) | Reported 117 in *Cortex* 2024 paper; `.sav` & `.txt` alignment **pending download approval** | **BLOCKED (Licence / Data-Use Clarification)** |
| `etdd70` | [Zenodo 17513247](https://zenodo.org/records/17513247) | **Complementary Behavioural:** 250 Hz Child Eye-Tracking (3 tasks) | **148.69 MB** (0.15 GB across 6 files) | **70 children** (9–10 yrs): **35 `dyslexic`**, **35 `non-dyslexic`** | **Verified** |

---

## 2. Dataset-Specific Verification Details & Experimental Design

### 2.1 OpenNeuro `ds003126` v1.4.0 (Primary Child Neuroimaging)
- **Event Files & Missing Runs (v1.4.0):** Version `1.4.0` corrected the interleaved trial-schedule bugs present in `<=1.3.1` and fixed `sub-047EPKL014067`. Per dataset documentation, **`sub-047EPKL012017` (run 2)** was aborted after 4 trials (~213 s offset) and intentionally has **no `_events.tsv` file**; it must be excluded from task-fMRI GLM analyses.
- **Experimental Design:**
  - **Primary Binary Classification:** **`dyslexia` (20) vs. `TD` (22)** ($N = 42$).
  - **Secondary Exploratory Analysis:** **`SpD` (16)** isolated spelling-deficit participants are kept strictly separate and are **never** merged into `TD` or `dyslexia`.
  - **Structural MRI:** T1w scans evaluated independently if morphometric extraction is feasible.

### 2.2 Taran et al. (2024) (`yastrip/ml-dyslexia-cortex`)
- **Verified Structure (GitHub API at `5e189f7`):**
  - 14 within-network `.txt` files (`AUDITORY`, `CO`, `DAN`, `FP`, `SSM_hand`, `VAN`, `VISUAL` × `control`/`dyslexia`; ~7.52 MB total).
  - 2 between-network archives: `DAN_CO_auditory_btw_ntw.zip` (10.26 MB) and `visual_van_ssm_fp_btw_ntw.zip` (25.64 MB).
  - `behavioral_data_Sep24.sav` (3,783 bytes), `Dyslexia_Detection.py` (18,877 bytes), `nilearn_plot_connectome.py` (22,957 bytes), `README.md` (2,098 bytes).
- **Pending Verification (Requires User Approval + Author Permission):**
  - Exact matrix dimensions, row-to-participant mapping (whether the 117 participants reported in the paper match row counts without duplication), `behavioral_data_Sep24.sav` diagnostic/demographic variables, and whether supplied features contain any target-derived leakage.

### 2.3 `ETDD70` (Zenodo `17513247`)
- **Verified Structure:** 70 Czech children (35/35) across 3 tasks (syllables, meaningful text, pseudo-text); 250 Hz raw gaze (`data.zip`, 127.55 MB), precomputed fixations/saccades/metrics, ROIs (`rois.zip`), fixation images (`fixation_images.zip`, 21.07 MB), and `dyslexia_class_label.csv`.

---

## 3. Leakage-Prevention & Integrity Rules
- Independent experiments only for task-fMRI, sMRI, resting-state connectivity, and eye-tracking—never fusing unrelated participants.
- 5×3 nested `StratifiedGroupKFold` (`src/dyslec/experiments/splits.py`) with all preprocessing, feature selection, and tuning strictly inside training folds.
- No claims of prospective early detection or clinical diagnostic validity.

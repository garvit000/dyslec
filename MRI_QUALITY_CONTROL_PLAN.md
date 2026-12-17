# MRI Cohort & Quality-Control Plan (`ds003126` v1.4.0, Stage 5D)

**Dataset:** OpenNeuro `ds003126` v1.4.0 (`58` total participants, `58` T1w, `174` BOLD runs)  
**Generated Manifests (Gitignored):**
- `data/manifests/ds003126_participant_eligibility.csv` (`58` rows)
- `data/manifests/ds003126_run_eligibility.csv` (`174` rows)
- `outputs/preprocessing/ds003126/cohort_eligibility_summary.json`

---

## 1. Verified Cohort & Run Eligibility Counts

| Experiment / Cohort | Eligible $N$ | Class Breakdown | Exclusions / Notes |
| :--- | :--- | :--- | :--- |
| **Primary Task-fMRI (`DL` vs `TD`)** | **41 participants** | `22 TD`, `19 DL` | `sub-047EPKL012071` (`DL`) excluded (0 event-backed BOLD runs); 3 single runs (`011041` run-01, `011049` run-02, `012017` run-02) excluded at run level |
| **Primary Structural MRI (`DL` vs `TD`)** | **42 participants** | `22 TD`, `20 DL` | `sub-047EPKL012071` T1w retained even though functional runs lack events |
| **Secondary Exploratory (`SpD`)** | **16 participants** | `16 SpD` | `16` sMRI & `16` task-fMRI (`48` BOLD runs); kept strictly separate |
| **BOLD Run Eligibility** | **168 / 174 runs** | — | `6` BOLD runs excluded (`missing_events_tsv`); multiple runs per subject are **never** counted as independent participants |

---

## 2. Orientation, Metadata & Preprocessing QC Plan

- **Verified Image Orientations & Metadata:**
  - All `58` T1w volumes: shape `(176, 224, 224)`, `(1.0, 1.0, 1.0)` mm, orientation **`RAS`**.
  - All `174` BOLD volumes: `(64, 64, 34, 123–130)`, `(3.0, 3.0, 3.3)` mm, `TR = 2.34 s`, orientation **`LAS`**.
- **Planned QC Thresholds & Steps (Prior to Feature Extraction):**
  1. **BIDS & Orientation Verification:** Handled systematically during `fMRIPrep` (`RAS`/`LAS` harmonisation to `MNI152NLin2009cAsym`).
  2. **Motion Assessment:** Inspect Framewise Displacement (`FD`, threshold `mean FD <= 0.5 mm`, outlier volumes `<= 25%`) and `DVARS`.
  3. **Anatomical & Functional Registration:** Visual review of `fMRIPrep` HTML brain-mask, T1-to-MNI, and BOLD-to-T1 registration reports.
  4. **Confound Handling & GLM Alignment:** Include 24 motion parameters (6 rigid-body + derivatives + squares), aCompCor, and motion-scrubbing regressors; verify stimulus onset alignment in `*_events.tsv`.
  5. **Missing Runs Handling:** Participants with 1–2 valid runs (`sub-047EPKL011041`, `sub-047EPKL011049`, `sub-047EPKL012017`) undergo fixed-effects within-subject contrast pooling across their available runs (`2/3` runs) so each participant contributes exactly **one** participant-level feature vector.

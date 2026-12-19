# ds003126 MRI Dataset Audit Report (Prompt 9A)

**Research Title:** *Advancing Early Detection of Dyslexia by Leveraging AI and Neuroimaging for Enhanced Diagnosis*  
**Date:** 2026-12-19 | **Target Dataset:** OpenNeuro `ds003126` (`configs/datasets/ds003126.yaml`)

---

## 1. Verified Facts vs. Local Availability Status

| Item | Verification Status | Observed Fact in Current Workspace (`C:\Users\Alankriti Rastogi\Desktop\dyslexia\dyslec`) |
| :--- | :---: | :--- |
| **`data/raw/ds003126/` Directory** | **NOT PRESENT LOCALLY** | Absent in current local clone (`data/` contains only `etdd70` raw, manifests, and processed tables). |
| **`data/manifests/ds003126_*.csv`** | **NOT PRESENT LOCALLY** | `ds003126_checksums.csv`, `ds003126_participant_manifest.csv`, `ds003126_participant_eligibility.csv`, `ds003126_run_eligibility.csv` are absent locally (excluded via `.gitignore`). |
| **File-Level Checksums & BIDS Validation** | **NOT RUN** | Cannot execute on local disk without raw BIDS files; not marked `PASS`. |
| **Synthetic BIDS & Eligibility Logic** | **PASS** | Verified via `tests/unit/test_ds003126_readiness.py` and `tests/unit/test_manifest_and_downloader.py` against `build_ds003126_eligibility_manifests` and `check_bids_structure`. |

**Required Before Preprocessing:** Either mount/sync the previously acquired `ds003126 v1.4.0` BIDS directory into `raw_bids_dir` (`data/raw/ds003126` locally or `/scratch/dyslec/data/raw/ds003126` on HPC), OR re-run `PYTHONPATH=src python scripts/acquire_ds003126.py` and `PYTHONPATH=src python scripts/audit_ds003126_cohort.py` on the approved target host.

---

## 2. Historical Records (From Stage 4 & Stage 5 Repository Reports — Unverified Against Local Raw Files)

All figures below come strictly from existing repository reports ([DATASET_ACQUISITION_REPORT.md](file:///C:/Users/Alankriti%20Rastogi/Desktop/dyslexia/dyslec/DATASET_ACQUISITION_REPORT.md), [RAW_DATA_VALIDATION_REPORT.md](file:///C:/Users/Alankriti%20Rastogi/Desktop/dyslexia/dyslec/RAW_DATA_VALIDATION_REPORT.md), [PARTICIPANT_MANIFEST_REPORT.md](file:///C:/Users/Alankriti%20Rastogi/Desktop/dyslexia/dyslec/PARTICIPANT_MANIFEST_REPORT.md), [MRI_QUALITY_CONTROL_PLAN.md](file:///C:/Users/Alankriti%20Rastogi/Desktop/dyslexia/dyslec/MRI_QUALITY_CONTROL_PLAN.md), [FINAL_STORAGE_PLAN.md](file:///C:/Users/Alankriti%20Rastogi/Desktop/dyslexia/dyslec/FINAL_STORAGE_PLAN.md)) and require re-verification once `ds003126` is present on the target preprocessing host:

- **Dataset Version & Licence:** OpenNeuro `ds003126` `v1.4.0`, `CC0` (`https://openneuro.org/datasets/ds003126/versions/1.4.0`).
- **Historical File Inventory:** `642` BIDS files totaling `4,122,122,064` bytes (`3.839 GB`), including `232` `.nii.gz` volumes (`58` T1w structural + `174` task-`read` BOLD runs), `0` corrupted headers, and no `derivatives/` folder.
- **Historical Cohort Breakdown (`58` Participants):**
  - `TD` (Typically Developing): `22`
  - `DL` (Dyslexia): `20`
  - `SpD` (Isolated Spelling Deficit — **exploratory only**): `16`
  - **Primary Structural MRI (`TD` vs `DL`):** `N = 42` (`22 TD`, `20 DL`)
  - **Primary Task-fMRI (`TD` vs `DL`):** `N = 41` (`22 TD`, `19 DL`)
- **Historical Metadata & Orientations:**
  - T1w (`58` scans): shape `(176, 224, 224)`, voxel size `(1.0, 1.0, 1.0)` mm, orientation **`RAS`**.
  - BOLD (`174` runs): shape `(64, 64, 34, 123–130)`, voxel size `(3.0, 3.0, 3.3)` mm, **`TR = 2.34 s`**, orientation **`LAS`**.
- **Six Historically Excluded BOLD Runs (Missing `_events.tsv`):**
  1. `sub-047EPKL011041` `run-01` (retains 2 valid runs -> eligible for sMRI & task-fMRI via fixed-effects pooling).
  2. `sub-047EPKL011049` `run-02` (retains 2 valid runs -> eligible for sMRI & task-fMRI via fixed-effects pooling).
  3. `sub-047EPKL012017` `run-02` (documented aborted run after 4 trials; retains 2 valid runs -> eligible for sMRI & task-fMRI).
  4. `sub-047EPKL012071` `run-01`, `run-02`, `run-03` (`DL` participant with **0** event-backed BOLD runs -> **retained** for primary sMRI `N=42`, **excluded** from task-fMRI `N=41`).
  - *Policy:* Missing events are never fabricated; these 6 runs must not enter task-GLM modeling. Whether `sub-047EPKL012071`'s runs represent task recordings lacking sidecar logs or usable non-task signals cannot be verified without inspecting the raw files/README on the target host.

---

## 3. BIDS Validation Status & Future Command

- **Local `bids-validator` / `pybids` Availability:** `NOT_INSTALLED` locally.
- **Exact Future Validation Commands (Once `data/raw/ds003126` Is Mounted):**
  ```bash
  # Official BIDS Validator (via Docker/Node on target host)
  docker run --rm -v /path/to/data/raw/ds003126:/data:ro bids/validator /data

  # Dyslec deterministic BIDS/NIfTI header & eligibility manifest audit
  PYTHONPATH=src python scripts/audit_ds003126_cohort.py
  ```
- **Expected BIDS Warnings vs. Critical Errors (Historical):**
  - *Critical:* `6` BOLD runs missing `_events.tsv` (must be excluded from task GLM; `sub-047EPKL012071` excluded from task-fMRI).
  - *Non-critical / Optional:* Absence of `fmap/` fieldmaps (requires verification on raw BIDS files; dictates whether SDC uses fieldmaps vs. SyN/none) and `derivatives/` absence.

---

## 4. Unresolved Questions Requiring Raw-Data Inspection on Target Host
1. Are `SliceTiming`, `PhaseEncodingDirection`, `EchoTime`, and `TaskName` fields completely populated in `task-read_bold.json` (and per-run JSONs)?
2. Are any fieldmaps (`fmap/`) present in `ds003126 v1.4.0`?
3. Do `participants.tsv` covariates (`age`, `sex`, reading scores if any) show group imbalance between `TD` (`22`) and `DL` (`20`) that must be audited as confounds?

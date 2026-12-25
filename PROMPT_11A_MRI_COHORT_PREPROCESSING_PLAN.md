# Prompt 11A — `ds003126` MRI Cohort Preprocessing Plan

**Date:** 2026-12-25  
**Dataset:** OpenNeuro `ds003126` v1.4.0 (`CC0`, `58` children, `3.839 GB` raw BIDS)  
**Pinned Pipeline:** **Neurodesk Play + `fMRIPrep 25.2.8` (LTS, unflagged)**  
**Status:** **`PLAN_READY — AWAITING EXPLICIT AUTHORIZATION BEFORE BULK EXECUTION`**

---

## 1. Verified Cohort Inventory & Eligibility (`data/raw/ds003126/participants.tsv`)

| Group | Label Meaning | Total | sMRI Eligible (T1w ≥ 1) | Task-fMRI Eligible Pre-QC (T1w + ≥1 Event-Paired Run) | BOLD Runs | Event-Paired Runs | Missing Event Runs | `SliceTiming` Present |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| **`TD`** | Typical Readers (Primary) | `22` | `22` | `22` | `66` | `66` | `0` | **`66 / 66`** |
| **`DL`** | Dyslexic Readers (Primary) | `20` | `20` | `19` | `60` | `54` | `6` | **`60 / 60`** |
| **`SpD`** | Isolated Spelling Deficit (Secondary Exploratory) | `16` | `16` | `16` | `48` | `48` | `0` | **`48 / 48`** |
| **Total** | | **`58`** | **`58`** | **`57`** | **`174`** | **`168`** | **`6`** | **`174 / 174`** |

- **Raw per-subject size:** min `63.40 MB`, median `67.85 MB`, max `71.95 MB`, total **`3.839 GB`**.
- **Cohort-wide `SliceTiming` verified:** **`174 / 174` (100%)** BOLD JSON sidecars contain `SliceTiming`, so keeping **slice-timing correction enabled** is consistent across the entire cohort.
- **Generated local manifests (gitignored):**
  - `outputs/preprocessing/ds003126/cohort_preprocessing_manifest_11a.csv` (`58` rows)
  - `outputs/preprocessing/ds003126/cohort_exclusions_and_flags_11a.csv` (`5` flagged/excluded baseline rows)

---

## 2. Transparent Baseline Exclusions & Already-Completed Pilot

| Subject ID | Group | sMRI Eligible | Task-fMRI Pre-QC | Status / Transparent Reason |
|---|---|:---:|:---:|---|
| `sub-047EPKL011005` | `DL` | Yes | Yes | **`PILOT_DONE` — `fMRIPrep 25.2.8` COMPLETE, `MOTION_QC_FAIL` (`3/3` runs > `25%` FD > `0.5 mm`). Do NOT reprocess.** |
| `sub-047EPKL011041` | `DL` | Yes | Yes (`2` runs) | Missing `_events.tsv` for `run-01`; exclude `run-01` from task-GLM only. |
| `sub-047EPKL011049` | `DL` | Yes | Yes (`2` runs) | Missing `_events.tsv` for `run-02`; exclude `run-02` from task-GLM only. |
| `sub-047EPKL012017` | `DL` | Yes | Yes (`2` runs) | Missing `_events.tsv` for `run-02`; exclude `run-02` from task-GLM only. |
| `sub-047EPKL012071` | `DL` | Yes | **No (`0` runs)** | Missing `_events.tsv` for ALL 3 runs (`run-01`, `run-02`, `run-03`). **Exclude from primary task-fMRI; retain for sMRI.** |

**Remaining Processing Queues:**
- **Priority 1 — Primary Binary Cohort (`TD + DL`, task-fMRI eligible, excluding completed pilot):** **`40` participants** (`22 TD` + `18 DL`).
- **Priority 2 — Primary sMRI-only participant:** `1` participant (`sub-047EPKL012071`, `DL`).
- **Priority 3 — Secondary Exploratory Cohort (`SpD`):** `16` participants (processed separately; never mixed into `TD` vs `DL` binary labels).

---

## 3. Exact Verified Preprocessing Configuration (Locked to Pilot)

Identical to the verified `sub-047EPKL011005` pilot (`fMRIPrep 25.2.8`, implemented in [scripts/neurodesk_subject_fmriprep.sh](scripts/neurodesk_subject_fmriprep.sh)):
- `fMRIPrep`: **`25.2.8`** (LTS, unflagged; script exits if unavailable — zero version mixing!)
- `SUBJECTS_DIR` / `--fs-subjects-dir`: `/home/jovyan/freesurfer-subjects-dir` (write-probed)
- `--fs-no-reconall` (volume-based preprocessing; FreeSurfer cortical surface reconstruction not run)
- `--output-spaces MNI152NLin2009cAsym:res-2` (`2 × 2 × 2 mm`)
- **Slice-timing correction:** **ENABLED** (zero `--ignore slicetiming`)
- `--nprocs 2 --omp-nthreads 2 --mem-mb 8000 --notrack --skip-bids-validation`
- **Version-isolated directories:** `derivatives/fmriprep-25.2.8/` and `work/fmriprep-25.2.8/<subject_id>/`
- **Motion QC Gate (unchanged):** `mean FD <= 0.5 mm`, `FD > 0.5 mm` outliers `<= 25.0%`

---

## 4. Resource, Storage & Reality Check (Scaled from Measured Pilot)

| Metric | Measured Pilot (`1` subject) | Primary Queue (`40` subjects) | Full Cohort (`57` remaining + `1` pilot) |
|---|---:|---:|---:|
| Raw BIDS per subject | `68.36 MB` | `~2.67 GB` | `3.839 GB` |
| Compressed `.tar.gz` output | **`1.636 GiB`** | **`~65.4 GiB`** | **`~94.9 GiB`** |
| Uncompressed derivatives | **`1.645 GiB`** | **`~65.8 GiB`** | **`~95.4 GiB`** |
| Current Laptop Free Disk | — | **`46.67 GB`** (**insufficient for all 40 full archives simultaneously**) | **`46.67 GB`** |

> [!WARNING]
> **Critical Storage Constraint:** Your laptop currently has **`46.67 GB` free disk**, while **`40` full compressed `fMRIPrep 25.2.8` archives** require **`~65.4 GiB`**. Do **NOT** queue all 40 archives locally without a storage strategy!

**Recommended Storage & Backup Strategy (Zero Data Loss):**
1. **Per-subject verify-and-extract loop:** Run **1 subject** on Neurodesk Play → generate `.sha256` → download `.tar.gz` + `.sha256` → verify SHA-256 locally → extract to `data/processed/ds003126/fmriprep-25.2.8/` → run `MRIQualityController` & record status in `cohort_preprocessing_manifest_11a.csv` → **only after verification passes**, remove Neurodesk `work/fmriprep-25.2.8/<subject>` & temporary archive to keep Neurodesk quota clear.
2. **Long-term storage for bulky `desc-preproc_bold.nii.gz` (`~1.5 GiB/subject`):** Back up verified archives to an **external drive or institutional/cloud drive** before clearing local copies, **keeping `10 GB` minimum local free-disk reserve**, while retaining **all lightweight confounds TSVs, JSONs, HTML reports, SVGs, masks, T1w derivatives, and extracted ROI/GLM features** locally (`< 50 MB/subject`).
3. **Optional pre-screening optimization:** Pre-screen `OpenNeuroDerivatives/ds003126-mriqc` motion metrics first so we process low-motion primary (`TD`/`DL`) participants first (avoiding wasted cloud runs on unusable extreme-motion scans like `sub-047EPKL011005`).

---

## 5. Checkpoint, Recovery & Protection Guarantees

- **Idempotency:** [scripts/neurodesk_subject_fmriprep.sh](scripts/neurodesk_subject_fmriprep.sh) skips any subject with an existing archive + `.sha256`, and refuses to overwrite incomplete outputs without explicit inspection.
- **Version Isolation:** Never mixes `24.1.1` and `25.2.8` derivatives or `work/` directories.
- **Protected Assets:** All `6 / 6` frozen `ETDD70` checksums verified intact (`verify-etdd70`, exit `0`). Pilot `sub-047EPKL011005` archive and extracted derivatives remain untouched.
- **Bulk Execution Status:** **NOT STARTED.** Awaiting your explicit authorization (and choice of external storage vs. batch size / MRIQC pre-screening).

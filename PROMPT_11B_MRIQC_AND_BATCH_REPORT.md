# Prompt 11B — MRIQC Screening, GitHub Preservation & Controlled 2-Subject Batch Report

**Date:** 2026-12-25  
**Dataset:** OpenNeuro `ds003126` v1.4.0 (`CC0`, `58` children: `22 TD`, `20 DL`, `16 SpD`)  
**Backend / Version:** Neurodesk Play + **`fMRIPrep 25.2.8`** (LTS, unflagged)  
**Status:** **`BATCH_PREPARED — STOPPED BEFORE PREPROCESSING EXECUTION (AWAITING FINAL AUTHORIZATION)`**

---

## Part A — GitHub Preservation & Synchronization Report

- **Commit Pushed (fast-forward only):** **`b1d825b5173a1837ac5913c95396c9fb7453958f`** (`e18c7b3..b1d825b main -> main`)
- **Files Committed (`4` lightweight files only):**
  - `.gitignore` (added `*.tar.gz`, `*.tar.gz.sha256`, `*.sha256`)
  - `PROMPT_10G_MRI_PILOT_QC_REPORT.md`
  - `PROMPT_11A_MRI_COHORT_PREPROCESSING_PLAN.md`
  - `scripts/neurodesk_subject_fmriprep.sh`
- **Exclusion Check:** `git check-ignore sub-047EPKL011005_fmriprep-25.2.8_pilot.tar.gz` exited **`0`** (ignored). Zero raw MRI data, derivatives, large archives, FreeSurfer licences, or credentials committed.
- **Remote Sync Verified:** Local `HEAD` == `origin/main` (`b1d825b5173a1837ac5913c95396c9fb7453958f`).

---

## Part B — `OpenNeuroDerivatives/ds003126-mriqc` Screening Report

### Provenance & Checksums (Downloaded Lightweight Tables Only — Gitignored under `data/external/ds003126_mriqc/`)
- **Source Repository:** `OpenNeuroDerivatives/ds003126-mriqc` (`MRIQC 22.0.6`, Esteban et al., 2017, `doi:10.1371/journal.pone.0184661`)
- **Licence:** **`CC0`** (public domain)
- **Source Dataset Version:** **`ds003126 v1.1.0`** (`doi:10.18112/openneuro.ds003126.v1.1.0`) — **note provenance difference** vs. our acquired `v1.4.0` (e.g., pilot `sub-047EPKL011005` `run-02` reports `size_t = 127` in `v1.1.0` MRIQC vs. `130` volumes in `v1.4.0` `fMRIPrep 25.2.8`).
- **Files Downloaded & Verified:**
  - `dataset_description.json`: `566` bytes
  - `group_bold.tsv`: `123,210` bytes (`174` rows × `45` cols), SHA-256 `3605ed63c467306c8558ebd84dd5c012bc390a3d2da34ed1871714c74d3391d8`
  - `group_T1w.tsv`: `63,311` bytes (`58` rows × `69` cols), SHA-256 `69b63687d8125de532d280caf5ebf7bd2faf8b5090865f7f08ccf610cfc92ab4`
- **Participant Matching:** **`58 / 58` matched** on both BOLD and T1w (`0` missing, `0` extra).

### Cohort-Level MRIQC Proxy Summary (Triage Only — NOT Exclusion Criteria)

| Group | `n` | `fd_mean` Avg (mm) | `fd_mean` Median (mm) | `fd_mean` Range (mm) | `fd_perc` (`>0.2 mm`) Avg (%) | `tSNR` Avg | T1w `CNR` Avg | Proxy `>0.5 mm` Flag* |
|---|---:|---:|---:|---|---:|---:|---:|---:|
| **`DL`** | `20` | `0.664` | `0.604` | `0.338 – 1.203` | `85.28%` | `47.26` | `3.722` | `19 / 20` |
| **`SpD`** | `16` | `0.637` | `0.629` | `0.432 – 0.896` | `85.32%` | `48.19` | `3.945` | `15 / 16` |
| **`TD`** | `22` | `0.558` | `0.539` | `0.320 – 0.927` | `82.38%` | `51.48` | `3.869` | `18 / 22` |

*\*Flagged if participant mean OR max-run MRIQC `fd_mean > 0.5 mm`. Proxy triage ONLY — no participant is excluded solely on MRIQC scores.*

### Calibration Check: MRIQC `22.0.6` Proxy vs. Real `fMRIPrep 25.2.8` (`sub-047EPKL011005`)

| Run | MRIQC `fd_mean` (mm) | Real `fMRIPrep 25.2.8` Mean FD (mm) | MRIQC `fd_perc` (`>0.2 mm`) | Real `fMRIPrep` `>0.5 mm` (%) | Real `fMRIPrep` `>0.2 mm` (%) |
|---|---:|---:|---:|---:|---:|
| `run-01` | `0.504` | `0.4401` | `80.00%` | `31.01%` | `77.52%` |
| `run-02` | `0.735` (`size_t=127`) | `0.5749` (`130` vols) | `93.70%` | `48.06%` | `88.37%` |
| `run-03` | `0.689` | `0.6073` | `95.12%` | `52.46%` | `95.08%` |

**Key Distinction:** MRIQC `22.0.6` `fd_mean` tracks higher than `fMRIPrep 25.2.8` `mean FD` on this child subject, and MRIQC `fd_perc` uses a **`0.2 mm`** spike threshold rather than our prespecified **`0.5 mm`** cutoff. Only real `fMRIPrep 25.2.8` FD determines pass/fail.

**Saved Local Manifests (gitignored):**
- `outputs/preprocessing/ds003126/cohort_mriqc_screening_11b.csv` (`58` rows, original `TD`/`DL`/`SpD` labels preserved)
- `outputs/preprocessing/ds003126/batch_11b_selection.json`

---

## Part C — Proposed First Controlled Batch (`1 TD` + `1 DL`)

**Pre-specified Reproducible Selection Rule:** Primary group (`TD` or `DL`), `1` T1w scan, `3/3` event-paired BOLD runs, excluding completed pilot `sub-047EPKL011005`, lowest MRIQC `22.0.6` participant-average `fd_mean` (tie-break: lowest `fd_perc`, then lexicographical `subject_id`).

| Slot | Subject ID | Group | Raw Size | Local SHA-256 | MRIQC `fd_mean` Avg | MRIQC Max Run `fd_mean` | MRIQC `tSNR` | T1w `CNR` | Status |
|---:|---|---|---:|:---:|---:|---:|---:|---:|:---:|
| 1 | **`sub-047EPKL014062`** | **`TD`** | `67.76 MB` | **`11 / 11` PASS** | **`0.3201` mm** | `0.4114` mm | `65.62` | `3.800` | `READY (NOT STARTED)` |
| 2 | **`sub-047EPKL012074`** | **`DL`** | `69.80 MB` | **`11 / 11` PASS** | **`0.3378` mm** | `0.5612` mm | `62.08` | `4.353` | `READY (NOT STARTED)` |

### Verified Storage, Recovery & Resource Plan
- **Neurodesk config (exact match to verified pilot):** `fMRIPrep 25.2.8`, STC enabled, `--fs-no-reconall`, `--fs-subjects-dir /home/jovyan/freesurfer-subjects-dir`, `MNI152NLin2009cAsym:res-2`, `--nprocs 2 --omp-nthreads 2 --mem-mb 8000 --notrack --skip-bids-validation`.
- **Expected output size for 2 subjects:** `~3.27 GiB` compressed (`~1.64 GiB/subject`). Current laptop free disk: **`46.67 GB`** (plenty for this 2-subject batch!).
- **Sequential backup & recovery:** Run **one subject at a time** → verify `.sha256` sidecar → download `.tar.gz` + `.sha256` locally → verify SHA-256 → extract safely to `data/processed/ds003126/fmriprep-25.2.8/` → run `MRIQualityController` (`mean FD <= 0.5 mm`, `FD > 0.5 mm <= 25.0%`) → only then clear Neurodesk `work/` and start the second subject.

### Exact Neurodesk Play Execution Commands (DO NOT RUN UNTIL AUTHORIZED)
```bash
# Once in Neurodesk Play terminal with ~/license.txt present:
curl -fSL https://raw.githubusercontent.com/garvit000/dyslec/main/scripts/neurodesk_subject_fmriprep.sh -o ~/neurodesk_subject_fmriprep.sh

# 1. Run TD participant first:
bash ~/neurodesk_subject_fmriprep.sh sub-047EPKL014062

# 2. Download ~/dyslec_cohort/archives/sub-047EPKL014062_fmriprep-25.2.8.tar.gz + .sha256, verify locally, run QC.
# 3. Only after step 2 passes, run DL participant:
bash ~/neurodesk_subject_fmriprep.sh sub-047EPKL012074
```

---

## Part D — Quality Control & Research Integrity Verification

- **Motion Thresholds (unchanged):** `mean FD <= 0.5 mm`, `FD > 0.5 mm` outliers `<= 25.0%`.
- **Original Labels Preserved:** `TD=22`, `DL=20`, `SpD=16` untouched.
- **Pilot Excluded from New Queue:** `sub-047EPKL011005` (`PILOT_DONE_MOTION_QC_FAIL`) excluded.
- **Frozen `ETDD70` Checksums (`verify-etdd70`, exit `0`):** **`6 / 6` match unchanged** (`7A_results`, `7A_splits`, `8A_perm`, `8A_shap`, `8B_boot`, `8B_paired`).
- **Execution Constraints Honored:** Zero preprocessing jobs started, zero model training, zero deletions, zero fabricated metrics.

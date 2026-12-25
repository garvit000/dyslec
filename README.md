# Dyslec

**Umbrella Research Title:** *Advancing Early Detection of Dyslexia by Leveraging AI and Neuroimaging for Enhanced Diagnosis*

**Dyslec** is an open, modular, leakage-resistant 8-layer research framework (`src/dyslec/`) for evaluating pediatric dyslexia screening across **independent** eye-tracking and neuroimaging cohorts.

---

## Project Status (December 25, 2026)

| Component / Dataset | Status | Summary |
|---|---|---|
| **`ETDD70` Eye-Tracking (`n = 70`)** | **Completed & Frozen** | `5 × 3` nested CV across 6 model families, 20-perm full nested-selection null, SHAP/held-out permutation XAI, ablations, calibration, bootstrap CIs & Holm tests. `E4` Logistic Regression: **outer ROC-AUC `0.9384 ± 0.0806`**, pooled OOF AUC **`0.9184`**, accuracy **`0.8714`**, **preliminary** 20-perm **`p = 0.0476`**. Frozen mirror in [`results/etdd70_frozen/`](results/etdd70_frozen/). |
| **`ds003126 v1.4.0` MRI Pilot (`sub-047EPKL011005`)** | **Preprocessing Pass / Motion QC Fail** | Genuine Neurodesk Play **`fMRIPrep 25.2.8`** pilot completed (`No errors to report!`, slice-timing correction applied on `3/3` runs, `1.636 GiB`). Motion QC failed prespecified limits (`mean FD <= 0.5 mm`, `FD > 0.5 mm <= 25%`) on `3/3` runs (`31.01% / 48.06% / 52.46%` outliers). |
| **`ds003126` `MRIQC 22.0.6` Screening (`n = 58`)** | **Completed** | Public `OpenNeuroDerivatives/ds003126-mriqc` (`CC0`, `58/58` matched; `v1.1.0` proxy source). Mean `fd_mean`: `DL 0.664`, `SpD 0.637`, `TD 0.558 mm`. |
| **`Prompt 11C` (`sub-047EPKL014062`, `TD`)** | **Preflight Complete / Pending Execution** | `11/11` BIDS SHA-256 verified; `sub-047EPKL012074` (`DL`) queued after `TD` review. |
| **Full-Cohort `ds003126` ML & Multimodal Fusion** | **Not Completed** | `ds003126` is a preprocessing/QC feasibility component only. No participant-level fusion between `ETDD70`, `ds003126`, and handwriting has been completed. |
| **Handwriting Analysis** | **Proposed Future Work** | Placeholder stub only (`model/datasets/hand-writing/data.yaml`); no model trained. Audited synthetic dataset (`Zenodo 14852659`) uses character-level labels (`Normal`/`Reversal`/`Corrected`), not diagnosed child-level labels. See [HANDWRITING_COMPONENT_AUDIT.md](HANDWRITING_COMPONENT_AUDIT.md). |
| **`taran_2024` rs-fMRI Connectivity** | **Removed from Active Scope** | Historical `BLOCKED_PENDING_PERMISSION` & leakage audit retained for provenance ([PROMPT_12_TARAN_AUDIT_AND_DECISION.md](PROMPT_12_TARAN_AUDIT_AND_DECISION.md)); zero participant data downloaded. |
| **Legacy `model/` (`Confused-EEG`)** | **Preserved & Isolated** | Original adult cognitive-confusion Keras classifier (`SubjectID`/`VideoID` present); **not** a dyslexia biomarker. |

---

## Final Deliverables

- **Research Paper:** [FINAL_RESEARCH_PAPER.md](FINAL_RESEARCH_PAPER.md)
- **Results Summary & Figures:** [FINAL_RESULTS_SUMMARY.md](FINAL_RESULTS_SUMMARY.md)
- **Presentation Deck (Marp):** [FINAL_PRESENTATION.md](FINAL_PRESENTATION.md)
- **Reproducibility & Checklist:** [REPRODUCIBILITY_AND_SUBMISSION_CHECKLIST.md](REPRODUCIBILITY_AND_SUBMISSION_CHECKLIST.md)
- **Pilot & Cohort Reports:** [PROMPT_10G_MRI_PILOT_QC_REPORT.md](PROMPT_10G_MRI_PILOT_QC_REPORT.md), [PROMPT_11A_MRI_COHORT_PREPROCESSING_PLAN.md](PROMPT_11A_MRI_COHORT_PREPROCESSING_PLAN.md), [PROMPT_11B_MRIQC_AND_BATCH_REPORT.md](PROMPT_11B_MRIQC_AND_BATCH_REPORT.md)

---

## Quick Verification

```powershell
.\.venv\Scripts\python.exe scripts/antigravity_controller.py verify-etdd70
.\.venv\Scripts\python.exe -m compileall -q src scripts tests
.\.venv\Scripts\python.exe -m pytest tests/unit -q --tb=no
```

*(Raw datasets, MRI archives, FreeSurfer `license.txt`, and local `outputs/` are strictly gitignored. See [REPRODUCIBILITY_AND_SUBMISSION_CHECKLIST.md](REPRODUCIBILITY_AND_SUBMISSION_CHECKLIST.md) for full setup details.)*

---

## Repository Layout

```text
src/dyslec/        # 8-layer modular ML, QC, preprocessing, XAI, and reporting package
scripts/           # Controlled acquisition, Neurodesk fMRIPrep 25.2.8 runners, integrity controller
configs/           # Dataset, preprocessing, experiment, and environment YAML configs
results/etdd70_frozen/  # 97 SHA-256-verified frozen ETDD70 research artifacts + manifest
tests/             # Unit and integration tests
model/             # Preserved legacy Confused-EEG pipeline (separate from dyslexia experiments)
```

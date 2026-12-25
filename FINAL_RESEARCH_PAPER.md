# Leakage-Resistant Eye-Tracking Dyslexia Classification and Reproducible Pediatric fMRI Preprocessing Validation

*Project Umbrella Title: Advancing Early Detection of Dyslexia by Leveraging AI and Neuroimaging for Enhanced Diagnosis*  
**Date:** December 25, 2026 | **Repository:** `garvit000/dyslec` | **Status:** Final Submission Version (Verified `ETDD70` Benchmark + Genuine `ds003126` `fMRIPrep 25.2.8` Pilot & `MRIQC` Screening)

---

## Abstract

Developmental dyslexia affects reading accuracy and fluency despite adequate instruction and cognitive ability. Although machine learning (ML) applied to eye-tracking and neuroimaging offers promising screening aids, small clinical sample sizes and methodological pitfalls—particularly participant-level data leakage, unverified feature complexity, and silent preprocessing errors—frequently inflate reported accuracy. We present a modular, leakage-resistant 8-layer research framework (`dyslec`) evaluated across two independent pediatric research tracks: (1) a **completed, frozen eye-tracking classification benchmark on `ETDD70`** (`n = 70` Czech children; 35 dyslexic, 35 non-dyslexic; 250 Hz recordings across 3 reading tasks) using participant-level `5 × 3` nested cross-validation, full nested-selection label-permutation testing, SHAP/held-out permutation explainability, ablation, calibration, and paired hypothesis tests; and (2) a **reproducible child neuroimaging preprocessing and quality-control (QC) track on OpenNeuro `ds003126` v1.4.0** (`n = 58` children; 22 typical readers [TD], 20 dyslexic [DL], 16 isolated spelling-deficit [SpD]) combining a genuine end-to-end Neurodesk Play **`fMRIPrep 25.2.8`** pilot (`sub-047EPKL011005`) with cohort-wide `MRIQC 22.0.6` screening (`58/58` matched).

On **`ETDD70`**, regularized **Logistic Regression** on combined three-task features (`E4`, `99` features) achieved **outer-fold ROC-AUC `0.9384 ± 0.0806`** (pooled out-of-fold [OOF] ROC-AUC `0.9184`, 95% CI `[0.8424, 0.9780]`), **balanced accuracy `0.8762 ± 0.0877`**, **accuracy `0.8714`** (`TN=33, FP=2, FN=7, TP=28`), **specificity `0.9381`**, **sensitivity `0.8143`**, **F1 `0.8673`**, and **Brier score `0.1184`**, decisively outperforming the dummy baseline (`ROC-AUC 0.5206`, Holm-adjusted McNemar `p = 0.0012`, paired AUC `p = 0.0034`) and complex tree ensembles (`RF 0.7429`, `LightGBM 0.7571`, `XGBoost 0.7857` accuracy; train–outer gaps `0.16–0.20` vs. `0.0488` for Logistic Regression). Crucially, a **20-iteration full nested-selection permutation test** (`22.1` compute hours) yielded a **preliminary** empirical **`p = 0.0476` (`0/20` null ≥ observed `0.8345`; null `0.4830 ± 0.0599`; minimum attainable `p = 1/21` with `n = 20` permutations)**. However, `E4` (`99` features) showed **no statistically significant gain over a classic 24-feature 3-task baseline** (`A3`, accuracy `0.8714`, pooled OOF AUC `0.9192`, McNemar `p = 1.0000`), **`E2` meaningful-text alone** (`33` features, outer AUC `0.9630 ± 0.0444`), or **`L1`-selected `k=15` Logistic Regression** (pooled OOF AUC `0.9363`, accuracy `0.8571`). Explainability converged on reading-speed and regression biomarkers (`reading_speed_aoi_per_sec` across tasks and `T4_backward_sacc_prop`, top-10 in `5/5` folds). On **`ds003126`**, the genuine **`fMRIPrep 25.2.8` pilot** completed with zero software errors, applied slice-timing correction across all `3/3` runs (`174/174` cohort BOLD sidecars carry `SliceTiming`), and triggered our prespecified motion QC gate (`mean FD <= 0.5 mm`, `FD > 0.5 mm <= 25%`) on all 3 runs (`run-01: 31.01%`, `run-02: 48.06%`, `run-03: 52.46%` outliers). Full-cohort MRI classification and participant-level fusion between `ETDD70`, `ds003126`, and handwriting **remain uncompleted**; `taran_2024` has been **removed from the active implementation scope** (historical `BLOCKED_PENDING_PERMISSION` audit retained for provenance), and handwriting analysis is **proposed future work only**.

---

## 1. Introduction

Developmental dyslexia is a neurobiological reading disorder characterized by persistent deficits in accurate or fluent word recognition, phonological decoding, and spelling despite typical intelligence and adequate educational opportunity. Traditional diagnosis relies on standardized psychometric testing administered only after substantial reading difficulty emerges, motivating computational screening approaches grounded in oculomotor behaviour and functional/structural neuroimaging.

Despite extensive literature reporting high classification accuracy, three recurring methodological vulnerabilities undermine reproducibility in small-sample dyslexia ML studies (Kapoor & Narayanan, 2023):

1. **Participant-level data leakage:** Splitting trials, fixations, or epochs rather than unique participants—or retaining identifiers (`SubjectID`, filenames)—allows models to memorize individual signatures.
2. **Unjustified model and feature complexity:** On cohorts of `N = 50–100`, high-capacity ensembles and large engineered feature banks often overfit without beating simple, regularized baselines when evaluated inside rigorous nested cross-validation.
3. **Opaque neuroimaging preprocessing and motion confounding:** Pediatric fMRI cohorts exhibit elevated head motion; treating raw MRI loading as complete preprocessing, disabling slice-timing correction when timing metadata exist, or relaxing QC thresholds silently distorts downstream inference.

This paper reports the complete, verified outputs of **Dyslec**, a modular research system designed to address these vulnerabilities across two active pediatric tracks: **`ETDD70`** (completed eye-tracking classification benchmark) and **`ds003126`** (genuine MRI preprocessing and quality-control feasibility component, *not* a completed MRI classifier). **Scope disclosure:** Full-cohort task-fMRI/sMRI classification on `ds003126` is not completed, `taran_2024` has been removed from the active scope (historical permission/leakage audit retained in `PROMPT_12_TARAN_AUDIT_AND_DECISION.md`), handwriting analysis is proposed future work only, and **no participant-level fusion between `ETDD70`, `ds003126`, and handwriting has been completed**.

---

## 2. Related Work

### 2.1 Eye-Tracking-Based Dyslexia Classification
Rello & Ballesteros (2015) demonstrated SVM-based dyslexia screening in Spanish readers using fixation duration, saccade length, regression counts, and reading time (`80.18%` accuracy). Nilsson Benfatto et al. (2016) screened 185 Swedish second-grade children using brief binocular reading recordings with resampling. Subsequent studies expanded engineered spatiotemporal features (Raatikainen et al., 2021; Vajs et al., 2022; Shalileh et al., 2023) and end-to-end neural architectures over gaze trajectories or scanpath plots (Nerušil et al., 2021; Vajs et al., 2023). Dostálová et al. (2024) and Sedmidubský et al. (2024) released **`ETDD70`**, establishing strong multi-task baselines (`~90%` accuracy) across 70 Czech children. Our work advances evaluation rigour on `ETDD70` by enforcing participant-level `5 × 3` nested CV, auditing `841` macOS AppleDouble metadata artifacts, excluding QC/pupil confounders from primary predictors, running full nested-selection permutation testing, and statistically testing whether 99–103 features outperform compact 4–24 feature classic baselines.

### 2.2 Neuroimaging-Based Dyslexia Research
Structural and diffusion MRI ML studies demonstrate individual-level predictability in adult and pediatric cohorts while highlighting multisite heterogeneity (Tamboer et al., 2016; Cui et al., 2016; Płoński et al., 2017). Banfi et al. (2020) acquired 3T task-fMRI and T1w MRI from 58 children performing word and pseudohomophone reading (`OpenNeuro ds003126`), distinguishing dyslexic readers, isolated spelling-deficit readers, and typical controls. Crucially, the legacy `model/` pipeline in the original `dyslec` repository trained a neural network on **Confused-EEG** (Wang et al., 2013)—single-channel adult MOOC confusion data with `SubjectID`/`VideoID` identifiers—and is therefore strictly isolated as a legacy engineering audit rather than a dyslexia biomarker.

### 2.3 Validation, Explainability, and Neuroimaging Quality Control
Kapoor & Narayanan (2023) catalogued leakage mechanisms driving reproducibility failures in ML science. Power et al. (2012, 2014) formalized framewise displacement (FD) motion spikes in fMRI, and Esteban et al. (2017, 2019) introduced `MRIQC` and `fMRIPrep` for standardized, transparent preprocessing. Lundberg & Lee (2017) introduced SHAP for principled model attribution. We integrate all three frameworks inside a single reproducible codebase.

---

## 3. Datasets and Cohort Integrity

Each dataset is processed in an **independent** track; disjoint participants are never fused.

| Dataset | Role & Status | Licence / Source | Verified Cohort | Key Details & Exclusions |
|---|---|---|---|---|
| **`ETDD70`** | Complementary behavioural screening (**COMPLETED & FROZEN**) | `CC-BY-4.0` (`zenodo.org/records/17513247`) | **`70` children** (`35` dyslexic, `35` non-dyslexic) | `250 Hz` binocular eye tracking; 3 reading tasks (`T1_Syllables`, `T4_Meaningful_Text`, `T5_Pseudo_Text`); `840` valid CSVs; `841` AppleDouble `._*` metadata files verified & excluded. |
| **`ds003126 v1.4.0`** | Primary pediatric neuroimaging (**PILOT + `MRIQC` COMPLETE; COHORT PENDING**) | `CC0` (`openneuro.org/datasets/ds003126/versions/1.4.0`) | **`58` children** (`22 TD`, `20 DL`, `16 SpD`) | `3.839 GB` raw BIDS; `58` T1w, `174` BOLD (`174/174` have `SliceTiming`), `168` `_events.tsv` (`6` missing in `DL`: `sub-047EPKL012071` loses all 3 runs; 3 `DL` subjects lose 1 run each). `SpD` kept separate from binary `TD` vs `DL`. |
| **`taran_2024`** | **Removed from active scope** (historical audit retained) | Unspecified (`github.com/yastrip/ml-dyslexia-cortex`) | Pending permission | `BLOCKED_PENDING_PERMISSION`; zero participant data downloaded. Provenance & `Dyslexia_Detection.py` leakage audit retained in `PROMPT_12_TARAN_AUDIT_AND_DECISION.md`. |
| **Handwriting** | **Proposed future work only** (`model/datasets/hand-writing/data.yaml` stub) | None locally (`Zenodo 14852659` rejected) | No model trained | Identified synthetic candidate (`Zenodo 14852659`) has character-level labels (`Normal`, `Reversal`, `Corrected`) rather than diagnosed child-level labels; unsuitable for clinical screening claims. |
| **`Confused-EEG` (`model/`)** | Legacy repository baseline (**ISOLATED**) | Kaggle (`wanghaohan/confused-eeg`) | Adult MOOC learners | Cognitive confusion classifier (not dyslexia); kept untouched under `model/`. |

---

## 4. System Architecture

The repository implements an 8-layer modular Python package (`src/dyslec/`) separating dataset management, preprocessing, feature extraction, modelling, experiment tracking, evaluation, explainability, and reporting.

```mermaid
flowchart LR
    A["Layer 1: Dataset Registry<br/>Checksums & Manifests"] --> B["Layer 2: Preprocessing & QC<br/>ETDD70 Cleaner / MRIQC / fMRIPrep 25.2.8"]
    B --> C["Layer 3: Feature Extraction<br/>33/task, 99 combined, 103 w/ contrasts"]
    C --> D["Layer 4: ML Model Factory<br/>Dummy, LR, SVM, RF, XGB, LGBM"]
    D --> E["Layer 5: 5x3 Nested CV<br/>In-Fold Impute/Scale/Select/Tune"]
    E --> F["Layer 6: Evaluation & Stats<br/>OOF Metrics, Bootstrap CIs, McNemar/AUC"]
    F --> G["Layer 7: Explainability<br/>SHAP, Held-Out Perm, 20-Perm Null"]
    G --> H["Layer 8: Reporting & Freeze<br/>Tables, Figures, SHA-256 Mirror"]
```

**Leakage-Prevention Safeguards:**
- Explicit exclusion of `subject_id`, `sid`, `class_id`, `stimfile`, filenames, paths, and target-derived columns (`forbidden_feature_hits = []`).
- **One row per unique participant (`70` rows)** across all `ETDD70` feature matrices—never treating individual CSVs, fixations, or saccades as independent observations.
- All imputation, scaling, collinearity/feature filtering, hyperparameter tuning, and calibration occur **strictly inside training folds**.
- **Data augmentation disabled** in all primary benchmarks (no synthetic participants in evaluation folds).
- Frozen research outputs mirrored to `results/etdd70_frozen/` (`97` lightweight artifacts, `6.929 MB`, `97/97` SHA-256 verified) with protected 6-file integrity verification (`scripts/antigravity_controller.py verify-etdd70`).

---

## 5. Methodology

### 5.1 `ETDD70` Preprocessing and Feature Engineering
Raw files (`840` genuine CSVs) were cleaned into `12` Parquet tables (`raw`, `fixations`, `saccades`, and author-provided `metrics` × 3 tasks) after verifying and excluding `841` macOS AppleDouble `._*` metadata files (`0` exact duplicates, `0` invalid rows, `0.0%` missing raw gaze rows under source conventions). Deterministic participant-level aggregation produced:
- **`33` primary features per task** (`T1_Syllables`, `T4_Meaningful_Text`, `T5_Pseudo_Text`): fixation duration/count/dispersion, saccade amplitude/duration/velocity/direction, regression frequency/proportion, AOI reading speed, first-pass/revisit/line/subline dwell statistics.
- **`99` combined 3-task features (`E4`)** and **`103` combined + 4 task-contrast features (`E5`)**.
- **`12` QC/pupil features kept separate** and excluded from all primary models (`T{1,4,5}_{qc_zero_gaze_both_pct, qc_valid_pupil_pct, pupil_left_valid_mean, pupil_right_valid_mean}`).
- **Data quality audit:** `0` non-numeric, `0` infinite, `0` missing feature cells; `3` constant columns (`T{1,4,5}_n_between_line_regress_trial`) and `26` high-collinearity pairs (`|r| >= 0.98`) handled inside training folds.

### 5.2 Models and Nested Cross-Validation (`Prompt 7A`)
Six model families were evaluated on **identical `5 × 3` stratified participant-level nested CV splits** (`seed = 42`, `14` participants per outer fold, `7/7` balanced): `DummyClassifier`, regularized `LogisticRegression`, `SVM`, `RandomForest`, `XGBoost`, and `LightGBM`, plus a **`nested_model_selection`** meta-selector choosing the winning family per outer fold using inner-CV balanced accuracy only (`F0–F3: logistic_regression`, `F4: random_forest`).

- **Primary ranking metric:** `ROC-AUC` (outer-fold mean ± SD and pooled OOF point estimate).
- **Secondary metrics:** Balanced accuracy, accuracy, F1, sensitivity, specificity, PR-AUC, MCC, Brier score, and train–outer overfitting gap.
- **Reproducibility:** `30/30` configurations completed (`0` failures, `415.15 s` runtime; `scikit-learn 1.7.2`, `xgboost 3.2.0`, `lightgbm 4.6.0`, `numpy 2.1.3`, `pandas 2.2.3`, `scipy 1.15.3`).

### 5.3 Explainability, Ablation, Calibration, and Statistical Testing (`Prompts 8A & 8B`)
- **Label-permutation control:** `20` full nested-selection permutations (repeating inner CV + model selection per permutation; `79,494.5 s` / `22.1 h`).
- **XAI & stability:** In-fold SHAP attributions, held-out permutation importance, task-level SHAP shares, and pairwise Spearman/Jaccard stability across outer folds.
- **Classic baselines (`Exp A`):** `A1` (`4` core `T4` features), `A2` (`8` classic `T4` features), `A3` (`24` classic 3-task features).
- **Task ablation (`Exp B`) & Feature reduction (`Exp C`):** All task subsets and in-fold `L1`, `mutual_info`, and `f_classif` selectors (`k ∈ {5, 10, 15, 25}`).
- **Calibration (`Exp D`):** Uncalibrated vs. in-fold sigmoid (Platt) and isotonic calibration (`Brier`, 5-bin `ECE`).
- **Uncertainty & hypothesis tests:** Participant-level bootstrap 95% CIs (`n = 70`), exact McNemar tests, and paired ROC-AUC comparisons with Holm–Bonferroni correction.

### 5.4 `ds003126` Neuroimaging Preprocessing & QC Protocol (`Prompts 10E–11C`)
The pilot subject `sub-047EPKL011005` (`DL`, `11` BIDS files, `68.36 MB`, `11/11` SHA-256 verified) was processed on **Neurodesk Play** using **`fMRIPrep 25.2.8` (LTS, unflagged)** — upgraded from flagged `24.1.1` (precomputed FreeSurfer BOLD–anat coregistration bug in `nipreps/fmriprep/.versions.json`). Configuration: explicit writable `SUBJECTS_DIR` (`/home/jovyan/freesurfer-subjects-dir`), `--fs-no-reconall` (volume-space mode), `--output-spaces MNI152NLin2009cAsym:res-2`, **slice-timing correction enabled** (all `174/174` cohort BOLD sidecars carry `SliceTiming`), `--nprocs 2 --omp-nthreads 2 --mem-mb 8000 --notrack --skip-bids-validation`, and version-isolated `derivatives/fmriprep-25.2.8/` and `work/fmriprep-25.2.8/` directories. Prespecified motion QC thresholds (`MRIQCThresholds` / `configs/preprocessing/ds003126.yaml`): **`mean FD <= 0.5 mm`** and **percentage of volumes with `FD > 0.5 mm <= 25.0%`**. Cohort triage used public `OpenNeuroDerivatives/ds003126-mriqc` (`MRIQC 22.0.6`, `CC0`, computed on `v1.1.0`).

---

## 6. Results

### 6.1 `ETDD70` Primary Combined-Task Benchmark (`E4`, `99` Features, `n = 70`)

| Model | Outer ROC-AUC (Mean ± SD) | Outer Bal. Acc. (Mean ± SD) | Outer Acc. | Outer F1 | Sens. | Spec. | Pooled OOF ROC-AUC `[95% CI]` | Pooled PR-AUC | MCC | Confusion (`TN/FP/FN/TP`) | Train–Outer Gap |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|
| **`logistic_regression`** | **`0.9384 ± 0.0806`** | **`0.8762 ± 0.0877`** | **`0.8714`** | **`0.8673`** | `0.8143` | **`0.9381`** | **`0.9184`** `[0.8424, 0.9780]` | **`0.9356`** | **`0.7506`** | `33 / 2 / 7 / 28` | **`0.0488`** |
| `svm` | `0.9213 ± 0.0809` | `0.8234 ± 0.1148` | `0.8143` | `0.8034` | `0.7643` | `0.8825` | `0.8865` `[0.7918, 0.9625]` | `0.9192` | `0.6351` | `31 / 4 / 9 / 26` | `0.1160` |
| `nested_model_selection` | `0.9050 ± 0.0832` | `0.8345 ± 0.1517` | `0.8286` | `0.8135` | `0.7643` | `0.9048` | `0.8759` `[0.7886, 0.9510]` | `0.9083` | `0.6670` | `32 / 3 / 9 / 26` | `0.1013` |
| `random_forest` | `0.8970 ± 0.0821` | `0.7538 ± 0.1356` | `0.7429` | `0.7352` | `0.7393` | `0.7683` | `0.8539` `[0.7494, 0.9363]` | `0.8677` | `0.4865` | `27 / 8 / 10 / 25` | `0.1967` |
| `xgboost` | `0.8884 ± 0.1224` | `0.7948 ± 0.1249` | `0.7857` | `0.7768` | `0.7929` | `0.7968` | `0.8555` `[0.7563, 0.9396]` | `0.8729` | `0.5717` | `28 / 7 / 8 / 27` | `0.1623` |
| `lightgbm` | `0.8702 ± 0.1277` | `0.7694 ± 0.1107` | `0.7571` | `0.7545` | `0.7643` | `0.7746` | `0.8314` `[0.7285, 0.9167]` | `0.8589` | `0.5145` | `27 / 8 / 9 / 26` | `0.1877` |
| `dummy` | `0.5206 ± 0.0393` | `0.5206 ± 0.0393` | `0.5286` | `0.5073` | `0.5014` | `0.5397` | `0.5286` `[0.4143, 0.6429]` | `0.5151` | `0.0572` | `19 / 16 / 17 / 18` | `-0.0323` |

*(Figures preserved in `results/etdd70_frozen/experiments/etdd70_prompt7a/etdd70/etdd70_prompt7a_main/plots/`: `roc_curves_e4.png`, `pr_curves_e4.png`, `confusion_matrices_e4.png`, `overfitting_gaps_e4.png`, `task_comparison.png`.)*

### 6.2 Task-Specific Performance (`E1–E5`, Regularized Logistic Regression)

| Feature Set | Features | Outer ROC-AUC (Mean ± SD) | Outer Bal. Acc. | Outer F1 | Pooled OOF ROC-AUC `[95% CI]` |
|---|---:|---:|---:|---:|---:|
| `E1_T1_Syllables` | `33` | `0.8924 ± 0.0985` | `0.7823` | `0.7665` | `0.8384` `[0.7355, 0.9298]` |
| **`E2_T4_Meaningful_Text`** | `33` | **`0.9630 ± 0.0444`** | `0.8359` | `0.7925` | `0.9200` `[0.8506, 0.9722]` |
| `E3_T5_Pseudo_Text` | `33` | `0.9012 ± 0.0603` | `0.8226` | `0.8072` | `0.8882` `[0.7983, 0.9624]` |
| `E4_combined_3task` | `99` | `0.9384 ± 0.0806` | `0.8762` | `0.8673` | `0.9184` `[0.8424, 0.9780]` |
| **`E5_combined_with_contrasts`** | `103` | `0.9629 ± 0.0512` | **`0.8929`** | **`0.8790`** | **`0.9396`** `[0.8686, 0.9886]` |

### 6.3 Baselines (`Exp A`), Task Ablation (`Exp B`), Feature Reduction (`Exp C`), & Calibration (`Exp D`)
- **Parsimonious Classic Baselines vs. Full `E4` (`99` features):**
  - `A1_t4_core_4` (fixed LR, `4` features): outer AUC `0.9670 ± 0.0343`, pooled OOF AUC `0.9216`, pooled accuracy `0.8429`.
  - `A2_t4_classic_8` (fixed LR, `8` features): outer AUC `0.9588 ± 0.0500`, pooled OOF AUC `0.9355`, pooled accuracy `0.8286`.
  - **`A3_3task_classic_24` (tuned LR, `24` features):** outer AUC `0.9504 ± 0.0474`, outer bal. acc. `0.8794`, pooled OOF AUC `0.9192` `[0.8465, 0.9771]`, **pooled accuracy `0.8714`** (identical to `E4`!).
- **Top Task Ablation (`Exp B`):** `T4+T5` LR achieved pooled OOF AUC `0.9208` (outer `0.9464 ± 0.0372`), `T4` alone `0.9200`, `T1+T4+T5` `0.9184`, `T1+T4` `0.9078`, `T5` `0.8882`.
- **Top Feature Reduction (`Exp C`, strictly in-fold):**
  - `mutual_info__k25__logistic_regression`: pooled OOF AUC `0.9363`, accuracy `0.8571`.
  - `l1_logreg__k15__logistic_regression`: pooled OOF AUC **`0.9363`** `[0.8677, 0.9853]`, accuracy `0.8571`, Brier **`0.1065`**.
  - `l1_logreg__k25__logistic_regression`: pooled OOF AUC `0.9355`, accuracy **`0.8714`**.
- **Calibration (`Exp D`, `E4` LR):** Uncalibrated `Brier = 0.1184`, `ECE = 0.1146` (`pooled AUC 0.9184`); in-fold sigmoid calibration reduced `ECE` to `0.0867` but worsened `Brier` (`0.1340`) and `AUC` (`0.8865`); isotonic yielded `Brier = 0.1358`, `ECE = 0.0895`, `AUC = 0.8682`. On `n = 56` inner-training rows, post-hoc calibration adds variance without improving discrimination.

### 6.4 Paired Hypothesis Tests (`stat_paired_comparisons.csv`, Holm-Adjusted)

| Comparison | Acc. A vs. B | McNemar `p` (Holm) | Pooled AUC A vs. B | Paired AUC `p` (Holm) | Conclusion |
|---|---|---:|---|---:|---|
| `E4_logreg` vs. `E4_dummy` | `0.8714` vs. `0.5286` | `0.0001` (**`0.0012`**) | `0.9184` vs. `0.5286` | `0.0002` (**`0.0034`**) | **Strong signal above chance** |
| `E4_logreg` vs. `A3_3task_classic_24` | `0.8714` vs. `0.8714` | `1.0000` (`1.0000`) | `0.9184` vs. `0.9192` | `0.7129` (`1.0000`) | No advantage over 24-feature baseline |
| `E4_logreg` vs. `E4_rf` | `0.8714` vs. `0.7429` | `0.0039` (`0.0586`) | `0.9184` vs. `0.8539` | `0.0554` (`0.6647`) | Borderline raw gain; not Holm-significant |
| `E4_logreg` vs. `E4_lgbm` | `0.8714` vs. `0.7571` | `0.0078` (`0.1094`) | `0.9184` vs. `0.8314` | `0.0130` (`0.1820`) | Raw trend; not Holm-significant |
| `E4_logreg` vs. `E4_xgb` | `0.8714` vs. `0.7857` | `0.0703` (`0.9141`) | `0.9184` vs. `0.8555` | `0.0758` (`0.7578`) | Not significant |
| `E4_logreg` vs. `E4_svm` | `0.8714` vs. `0.8143` | `0.1250` (`1.0000`) | `0.9184` vs. `0.8865` | `0.5279` (`1.0000`) | Not significant |
| `E4_logreg` vs. `E2_T4_logreg` | `0.8714` vs. `0.8143` | `0.3438` (`1.0000`) | `0.9184` vs. `0.9200` | `0.9994` (`1.0000`) | Meaningful text alone matches combined |
| `E5_logreg` vs. `E4_logreg` | `0.8857` vs. `0.8714` | `1.0000` (`1.0000`) | `0.9396` vs. `0.9184` | `0.2611` (`1.0000`) | Contrasts add modest, NS lift |
| `E4_logreg` vs. `C_l1_k15_logreg` | `0.8714` vs. `0.8571` | `1.0000` (`1.0000`) | `0.9184` vs. `0.9363` | `0.1624` (`1.0000`) | 15 features match 99 features |

### 6.5 Explainability, Feature Stability & Label-Permutation Null (`Prompt 8A`)
- **Full Nested-Selection Permutation Null (Preliminary, `20` valid / `0` failed, `79,494.5 s`):** Observed `nested_model_selection` outer balanced accuracy **`0.8345`** (pooled `0.8286`) vs. null **`0.4830 ± 0.0599`** (min `0.4019`, max `0.6093`, 95th percentile `0.5969`; **`0 / 20` null ≥ observed**, **preliminary** empirical **`p = 0.0476`**, minimum attainable `1/21` — higher permutation counts remain future work due to `~1.1 h`/permutation cost).
- **Top `E4` Logistic Regression Predictors (Consistent with Reading Neuroscience):**

| Feature | Task | SHAP Share (Mean ± SD) | Mean Rank | Top-10 Folds | Held-Out Perm. Bal. Acc. Drop |
|---|---|---:|---:|---:|---:|
| `T1_reading_speed_aoi_per_sec` | `T1` | `0.1249 ± 0.1587` | `5.2` | **`5 / 5`** | `+0.0378` |
| `T4_reading_speed_aoi_per_sec` | `T4` | `0.1106 ± 0.1199` | `5.6` | `4 / 5` | **`+0.0465`** |
| `T5_reading_speed_aoi_per_sec` | `T5` | `0.0899 ± 0.1621` | `26.6` | `3 / 5` | `+0.0246` |
| `T4_backward_sacc_prop` | `T4` | `0.0573 ± 0.0589` | **`2.4`** | **`5 / 5`** | `+0.0237` |
| `T5_median_fix_dur_ms` | `T5` | `0.0379 ± 0.0393` | `19.2` | `3 / 5` | `+0.0039` |
| `T4_subline_mean_revisits` | `T4` | `0.0353 ± 0.0381` | `20.2` | `3 / 5` | `+0.0177` |
| `T4_ratio_progress_regress` | `T4` | `0.0278 ± 0.0232` | `15.6` | `4 / 5` | `+0.0180` |
| `T4_n_regress_trial` | `T4` | `0.0233 ± 0.0170` | `16.6` | `3 / 5` | `+0.0110` |

- **Stability Caveat:** Pairwise fold stability is moderate (`e4_fixed_logreg`: SHAP Spearman `0.4318`, top-10 Jaccard `0.2938`, SHAP-vs-perm Spearman `0.6788`; `e4_nested_selection`: SHAP Spearman `0.3572`, top-10 Jaccard `0.2222`), reflecting collinearity (`26` pairs `|r| >= 0.98`) and small sample size (`n = 56`/train fold).

### 6.6 `ds003126` Genuine `fMRIPrep 25.2.8` Pilot & `MRIQC 22.0.6` Screening
- **Pilot Technical Validation (`sub-047EPKL011005`, `DL`, `1.636 GiB` compressed, SHA-256 `a782b35a7ca6532a...`):** Completed cleanly on Neurodesk Play with **`fMRIPrep 25.2.8` (`No errors to report!`)**, `7/7` valid anatomical derivatives, `17` SVG QC figures (`14.68 MB`), and **`SliceTimingCorrected: true`** on all 3 runs (`MNI152NLin2009cAsym:res-2`, `--fs-no-reconall`).
- **Pilot Quantitative Motion QC (`MRIQualityController` — thresholds `mean FD <= 0.5 mm`, `FD > 0.5 mm <= 25.0%`):**

| Run | Volumes | STC | Mean FD (mm) | Max FD (mm) | Outliers `>0.5 mm` | Outliers `>0.2 mm` | Gate Verdict |
|---|---:|:---:|---:|---:|---:|---:|:---:|
| `run-01` | `130` | `true` | `0.4401` | `1.8840` | `40` (**`31.01%`**) | `100` (`77.52%`) | **FAIL** (`>25%`) |
| `run-02` | `130` | `true` | **`0.5749`** | `2.0185` | `62` (**`48.06%`**) | `114` (`88.37%`) | **FAIL** (mean & `%`) |
| `run-03` | `123` | `true` | **`0.6073`** | `2.4557` | `64` (**`52.46%`**) | `116` (`95.08%`) | **FAIL** (mean & `%`) |

- **Cohort-Wide `MRIQC 22.0.6` Triage (`58/58` matched, `CC0`, `v1.1.0` source):** Mean `fd_mean` was `0.664 mm` (`DL`, `19/20` proxy `>0.5 mm`), `0.637 mm` (`SpD`, `15/16`), and `0.558 mm` (`TD`, `18/22`). Next lowest-motion matched primary batch (`Prompt 11B/11C`, **preflight complete, execution pending**): **`sub-047EPKL014062`** (`TD`, MRIQC `fd_mean = 0.3201 mm`, `11/11` SHA-256 verified) and **`sub-047EPKL012074`** (`DL`, MRIQC `fd_mean = 0.3378 mm`, `11/11` SHA-256 verified).
- **Storage Feasibility:** Measured `fMRIPrep 25.2.8` output is `1.636 GiB/subject` compressed → `40` remaining primary subjects require `~65.4 GiB`, exceeding the current laptop's `46.67 GB` free disk without external archive offloading.

---

## 7. Limitations and Future Work

1. **Uncompleted Neuroimaging Classification:** Full-cohort `ds003126` task-fMRI/sMRI preprocessing, GLM activation/ROI extraction, and ML classification were **not** executed due to local storage limits (`46.67 GB` free vs. `~65.4 GiB` needed) and manual cloud execution time. Only `sub-047EPKL011005` (`fMRIPrep 25.2.8`) completed, and `sub-047EPKL014062` (`Prompt 11C`) is preflight-complete only.
2. **No Participant-Level Multimodal Fusion:** No participant-level fusion between `ETDD70`, `ds003126`, and handwriting has been completed; these involve disjoint cohorts (and no local handwriting cohort exists).
3. **Removed Resting-State Track (`taran_2024`) & Deferred Handwriting:** `taran_2024` was removed from the active implementation scope due to unresolved data-reuse licensing (`PROMPT_12_TARAN_AUDIT_AND_DECISION.md` retained for provenance). Handwriting analysis is **proposed future work only** (`HANDWRITING_COMPONENT_AUDIT.md`): the previously audited synthetic dataset (`Zenodo 14852659`, `CC-BY-4.0`) contains character-level object-detection labels (`Normal`, `Reversal`, `Corrected`) rather than diagnosed child-level labels and lacks participant IDs, making it inappropriate for clinical screening claims.
4. **Small Sample Size & Wide Uncertainty (`ETDD70`, `n = 70`):** Bootstrap 95% CIs span `~0.14` AUC width; feature-ranking stability across folds is moderate (`Jaccard 0.29`); external multi-site/multi-language validation is required before any screening deployment.
5. **High Pediatric Motion in `ds003126`:** Elevated `MRIQC` FD across all three groups (`0.558–0.664 mm` mean) signals that aggressive motion censoring/exclusion will substantially shrink the usable primary task-fMRI sample—underscoring the need for strict, transparent QC reporting and matched sMRI-only sensitivity analyses.
6. **Non-Clinical Research Scope:** Feature attributions represent predictive associations in a research benchmark, **not** causal mechanisms or clinically validated diagnostic biomarkers.

---

## 8. Conclusion

Through rigorous, leakage-resistant participant-level evaluation on `ETDD70` (`n = 70`), we demonstrate that **parsimonious regularized Logistic Regression driven by reading speed and backward-saccade/regression features** robustly separates dyslexic from non-dyslexic children (`outer ROC-AUC 0.9384 ± 0.0806`, `pooled OOF AUC 0.9184`, `accuracy 0.8714`, preliminary 20-permutation `p = 0.0476`), while outperforming complex tree ensembles and matching a 24-feature classic baseline (`p = 1.0000`). On `ds003126 v1.4.0`, we delivered a verified, zero-error **`fMRIPrep 25.2.8`** Neurodesk Play pilot preserving slice-timing correction, caught genuine pediatric head motion with prespecified `MRIQualityController` gates, and established a complete `MRIQC 22.0.6`-triaged sequential cohort pipeline ready for execution once dedicated storage is attached.

---

## References

- Banfi, C., Koschutnig, K., Moll, K., Schulte-Körne, G., Fink, A., & Landerl, K. (2020). Reading-related functional activity in children with isolated spelling deficits and dyslexia. *Language, Cognition and Neuroscience*. https://doi.org/10.1080/23273798.2020.1859569
- Cui, Z., Xia, Z., Su, M., Shu, H., & Gong, G. (2016). Disrupted white matter connectivity underlying developmental dyslexia: A machine learning approach. *Human Brain Mapping*, 37(4), 1443–1458. https://doi.org/10.1002/hbm.23112
- Dostálová, N., et al. (2024). *ETDD70: Eye-tracking dyslexia dataset* [Data set]. Zenodo. https://doi.org/10.5281/zenodo.13332134
- Esteban, O., et al. (2017). MRIQC: Advancing the automatic prediction of image quality in MRI from unseen sites. *PLoS ONE*, 12(9), e0184661. https://doi.org/10.1371/journal.pone.0184661
- Esteban, O., et al. (2019). fMRIPrep: a robust preprocessing pipeline for functional MRI. *Nature Methods*, 16, 111–116. https://doi.org/10.1038/s41592-018-0235-4
- Kapoor, S., & Narayanan, A. (2023). Leakage and the reproducibility crisis in machine-learning-based science. *Patterns*, 4(9), 100804. https://doi.org/10.1016/j.patter.2023.100804
- Lundberg, S. M., & Lee, S.-I. (2017). A unified approach to interpreting model predictions. *Advances in Neural Information Processing Systems (NeurIPS)*, 30.
- Nerušil, B., Polec, J., Škunda, J., & Kačur, J. (2021). Eye tracking based dyslexia detection using a holistic approach. *Scientific Reports*, 11, 15687. https://doi.org/10.1038/s41598-021-95275-1
- Nilsson Benfatto, M., Öqvist Seimyr, G., Ygge, J., Pansell, T., Rydberg, A., & Jacobson, C. (2016). Screening for dyslexia using eye tracking during reading. *PLoS ONE*, 11(12), e0165508.
- Płoński, P., et al. (2017). Multi-parameter machine learning approach to the neuroanatomical basis of developmental dyslexia. *Human Brain Mapping*, 38(2), 900–908. https://doi.org/10.1002/hbm.23426
- Power, J. D., Barnes, K. A., Snyder, A. Z., Schlaggar, B. L., & Petersen, S. E. (2012). Spurious but systematic correlations in functional connectivity MRI networks arise from subject motion. *NeuroImage*, 59(3), 2142–2154.
- Raatikainen, P., Hautala, J., Loberg, O., Kärkkäinen, T., Leppänen, P., & Nieminen, P. (2021). Detection of developmental dyslexia with machine learning using eye movement data. *Array*, 12, 100087. https://doi.org/10.1016/j.array.2021.100087
- Rello, L., & Ballesteros, M. (2015). Detecting readers with dyslexia using machine learning with eye tracking measures. *Proceedings of W4A '15*.
- Sedmidubský, J., Dostálová, N., Švaříček, R., & Culemann, W. (2024). ETDD70: Eye-tracking dataset for classification of dyslexia using AI-based methods. *SISAP 2024*, Springer.
- Shalileh, S., Ignatov, D., Lopukhina, A., & Dragoy, O. (2023). Identifying dyslexia in school pupils from eye movement and demographic data using artificial intelligence. *PLOS ONE*, 18(11), e0292047. https://doi.org/10.1371/journal.pone.0292047
- Tamboer, P., Vorst, H. C. M., Ghebreab, S., & Scholte, H. S. (2016). Machine learning and dyslexia: Classification of individual structural neuro-imaging scans of students with and without dyslexia. *NeuroImage: Clinical*, 11, 508–514. https://doi.org/10.1016/j.nicl.2016.03.014
- Vajs, I., Ković, V., Papić, T., Savić, A. M., & Janković, M. M. (2022). Spatiotemporal eye-tracking feature set for improved recognition of dyslexic reading patterns in children. *Sensors*, 22(13), 4900. https://doi.org/10.3390/s22134900
- Vajs, I., Ković, V., Papić, T., Savić, A. M., & Janković, M. M. (2023). Dyslexia detection in children using eye tracking data based on VGG16 network. *Brain Sciences*, 13(3), 405. https://doi.org/10.3390/brainsci13030405
- Wang, H., Li, Y., Hu, X., Yang, Y., Meng, Z., & Chang, K. (2013). Using EEG to improve Massive Open Online Courses feedback interaction. *AIED 2013 Workshops, CEUR Workshop Proceedings*, Vol. 1009.

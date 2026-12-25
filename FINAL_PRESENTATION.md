---
marp: true
theme: default
paginate: true
---

# Dyslec: Leakage-Resistant Dyslexia Screening & Pediatric fMRI Pipeline Validation

*Umbrella Title: Advancing Early Detection of Dyslexia by Leveraging AI and Neuroimaging for Enhanced Diagnosis*  
**Date:** December 25, 2026 | **Repository:** `garvit000/dyslec`

<!-- Speaker Notes: Emphasize scientific integrity—completed frozen ETDD70 eye-tracking benchmark plus genuine Neurodesk fMRIPrep 25.2.8 pilot & MRIQC screening on ds003126. Full-cohort MRI ML and multimodal fusion are explicitly marked as future work. -->

---

## 1. Motivation & Research Gaps

- Traditional dyslexia diagnosis happens late, after persistent reading failure.
- Small-sample ML studies (`N = 50–200`) frequently suffer from:
  1. **Participant-level data leakage** (row/trial splits or IDs like `SubjectID`).
  2. **Overfitting complexity** (high-capacity ensembles / huge feature banks beating baselines only under leaky CV).
  3. **Opaque neuroimaging preprocessing** (skipping STC, ignoring pediatric head motion).
- **Goal:** Build a leakage-resistant, reproducible, open-science framework with honest reporting.

---

## 2. Datasets & Scope Honesty

| Dataset | Status | Cohort | Notes |
|---|---|---|---|
| **`ETDD70`** (`CC-BY-4.0`) | **Completed & Validated** | `70` children (`35/35`) | Primary completed classification benchmark; `841` AppleDouble `._*` excluded |
| **`ds003126 v1.4.0`** (`CC0`) | **Preprocessing & QC Feasibility** | `58` children (`22 TD / 20 DL / 16 SpD`) | `fMRIPrep 25.2.8` pilot + `MRIQC 22.0.6`; **not** a completed MRI classifier |
| **Handwriting** | **Proposed Future Work** | No local dataset | Stub only; synthetic `Zenodo 14852659` has character-level labels (unsuitable for clinical screening) |
| **`taran_2024`** | **Removed from Active Scope** | Zero data downloaded | Historical `BLOCKED_PENDING_PERMISSION` & leakage audit kept for provenance |
| **`Confused-EEG` (`model/`)** | **Legacy / Isolated** | Adult MOOC learners | Confusion task, **not** dyslexia |

*No participant-level fusion between `ETDD70`, `ds003126`, and handwriting has been completed.*

---

## 3. 8-Layer Modular System Architecture

```mermaid
flowchart LR
    A["Datasets &<br/>Checksums"] --> B["Preprocessing<br/>& QC"]
    B --> C["Feature<br/>Extraction"]
    C --> D["6 Model<br/>Families"]
    D --> E["5x3 Nested<br/>CV"]
    E --> F["Bootstrap CIs<br/>& Holm Tests"]
    F --> G["SHAP & 20-Perm<br/>Null"]
    G --> H["Frozen SHA-256<br/>Mirror"]
```

- Zero identifiers (`subject_id`, `sid`, `class_id`, `stimfile`) in predictive features.
- All imputation, scaling, selection, tuning, and calibration strictly **inside training folds**.
- `12` QC/pupil features excluded from primary predictors; **no synthetic augmentation**.

---

## 4. `ETDD70` Primary Benchmark (`E4`, `99` Features, `n = 70`)

| Model | Outer ROC-AUC | Bal. Acc. | Acc. | Pooled OOF AUC `[95% CI]` | Train–Outer Gap |
|---|---:|---:|---:|---:|---:|
| **`logistic_regression`** | **`0.9384 ± 0.0806`** | **`0.8762`** | **`0.8714`** | **`0.9184`** `[0.8424, 0.9780]` | **`0.0488`** |
| `svm` | `0.9213 ± 0.0809` | `0.8234` | `0.8143` | `0.8865` `[0.7918, 0.9625]` | `0.1160` |
| `nested_model_selection` | `0.9050 ± 0.0832` | `0.8345` | `0.8286` | `0.8759` `[0.7886, 0.9510]` | `0.1013` |
| `random_forest` | `0.8970 ± 0.0821` | `0.7538` | `0.7429` | `0.8539` `[0.7494, 0.9363]` | `0.1967` |
| `xgboost` | `0.8884 ± 0.1224` | `0.7948` | `0.7857` | `0.8555` `[0.7563, 0.9396]` | `0.1623` |
| `lightgbm` | `0.8702 ± 0.1277` | `0.7694` | `0.7571` | `0.8314` `[0.7285, 0.9167]` | `0.1877` |
| `dummy` | `0.5206 ± 0.0393` | `0.5206` | `0.5286` | `0.5286` `[0.4143, 0.6429]` | `-0.0323` |

![ROC Curves E4](results/etdd70_frozen/experiments/etdd70_prompt7a/etdd70/etdd70_prompt7a_main/plots/roc_curves_e4.png)

---

## 5. Key Finding: Parsimony Beats Complexity

- `E4` (`99` features) vs. `dummy`: Holm-adjusted McNemar **`p = 0.0012`**, paired AUC **`p = 0.0034`**.
- `E4` (`99` features) vs. **`A3` classic 24-feature baseline**: Accuracy **`0.8714` vs `0.8714`**, McNemar **`p = 1.0000`**.
- **`E2` meaningful text alone (`33` features)**: Outer ROC-AUC **`0.9630 ± 0.0444`** (pooled `0.9200`).
- **`L1` `k=15` Logistic Regression**: Pooled OOF ROC-AUC **`0.9363`**, Brier **`0.1065`**.
- **`E5` (`103` w/ contrasts)**: Pooled OOF ROC-AUC **`0.9396`** (modest, NS vs `E4`, `p = 0.2611`).

![Baseline vs Advanced](results/etdd70_frozen/experiments/etdd70_prompt8b/plots/baseline_vs_advanced_e4.png)

---

## 6. Permutation Null & Overfitting Control (`Prompt 8A`)

- **20 full nested-selection permutations** (`79,494.5 s` / `22.1 h`):
  - Observed outer balanced accuracy: **`0.8345`** (pooled `0.8286`)
  - Null distribution: **`0.4830 ± 0.0599`** (range `0.4019 – 0.6093`, `q95 = 0.5969`)
  - **`0 / 20` null ≥ observed → preliminary empirical `p = 0.0476`** *(minimum attainable `1/21` with `n = 20` permutations)*
- Calibration (`Exp D`): On `n = 56` train rows, uncalibrated LR had best Brier (**`0.1184`**); sigmoid lowered ECE (`0.1146 → 0.0867`) but hurt AUC (`0.9184 → 0.8865`).

![Permutation Null](results/etdd70_frozen/experiments/etdd70_prompt8a/plots/label_permutation_null_distribution.png)

---

## 7. Explainability (`SHAP` & Held-Out Permutation)

Top `E4` Logistic Regression drivers align directly with reading neuroscience:
1. **`T1_reading_speed_aoi_per_sec`** — SHAP `12.49%`, **`5/5` folds top-10**, perm drop `+0.0378`
2. **`T4_reading_speed_aoi_per_sec`** — SHAP `11.06%`, `4/5` folds top-10, perm drop **`+0.0465`**
3. **`T5_reading_speed_aoi_per_sec`** — SHAP `8.99%`, `3/5` folds top-10, perm drop `+0.0246`
4. **`T4_backward_sacc_prop`** — SHAP `5.73%`, **`5/5` folds top-10**, mean rank **`2.4`**

*Fold stability: pairwise Spearman `0.4318`, top-10 Jaccard `0.2938` (moderate due to `n=70` & `26` collinear pairs).*

![SHAP Beeswarm](results/etdd70_frozen/experiments/etdd70_prompt8a/plots/shap_beeswarm_e4_logreg.png)

---

## 8. `ds003126` Genuine `fMRIPrep 25.2.8` Pilot (`sub-047EPKL011005`)

- **Technical Execution — `PASS`:** Neurodesk Play, **`fMRIPrep 25.2.8`** (upgraded from flagged `24.1.1`), **`No errors to report!`**, `7/7` valid T1w derivatives, `17` QC SVGs, **`SliceTimingCorrected: true`** on all 3 runs (`1.636 GiB` compressed, SHA-256 verified).
- **Motion QC (`MRIQualityController` — `mean FD <= 0.5 mm`, `FD > 0.5 mm <= 25%`):**

| Run | Mean FD (mm) | Max FD (mm) | Outliers `>0.5 mm` | Verdict |
|---|---:|---:|---:|:---:|
| `run-01` | `0.4401` | `1.8840` | **`31.01%`** (`>25%`) | **FAIL** |
| `run-02` | **`0.5749`** | `2.0185` | **`48.06%`** | **FAIL** |
| `run-03` | **`0.6073`** | `2.4557` | **`52.46%`** | **FAIL** |

---

## 9. Cohort-Wide `MRIQC 22.0.6` Screening & Storage Reality

- Matched **`58 / 58`** `ds003126` subjects (`CC0`, `v1.1.0` proxy source — triage only, not automatic exclusion):
  - `DL` (`20`): mean `fd_mean = 0.664 mm` (`19/20` proxy `>0.5 mm`)
  - `SpD` (`16`): mean `fd_mean = 0.637 mm` (`15/16` proxy `>0.5 mm`)
  - `TD` (`22`): mean `fd_mean = 0.558 mm` (`18/22` proxy `>0.5 mm`)
- **Next queued batch (`Prompt 11C`, preflight complete):** `sub-047EPKL014062` (`TD`, `0.3201 mm`) & `sub-047EPKL012074` (`DL`, `0.3378 mm`).
- **Storage constraint:** `40` remaining primary subjects × `1.636 GiB` = **`~65.4 GiB`** vs. **`46.67 GB` free locally**.

---

## 10. Limitations & Future Work

- Full-cohort `ds003126` task-fMRI/sMRI classification is **uncompleted** (feasibility & QC only).
- `taran_2024` is **removed from active scope** (historical audit retained for provenance).
- **Handwriting** is **proposed future work only** (no model trained; synthetic `Zenodo 14852659` rejected as character-level).
- **No participant-level fusion** between `ETDD70`, `ds003126`, and handwriting has been completed.
- `ETDD70` has `n = 70` (wide 95% CIs, moderate fold-rank stability); requires multi-site/multi-language external validation.
- Research benchmark only — **not** a clinically validated diagnostic tool.

---

## 11. Reproducibility & Final Takeaway

- **Frozen Mirror on GitHub:** `results/etdd70_frozen/` (`97` artifacts + `SHA256_MANIFEST.csv`, `6/6` protected checksums verified).
- **Safe Regression Tests:** `compileall` exit `0`; `pytest tests/unit` **`78 passed in 37.07s`** (`0` failed, `0` skipped, after `c765d06` `nilearn` fix).
- **Core Takeaway:** Simple, leakage-resistant, reading-science-aligned models outperform overparameterized pipelines on small pediatric cohorts—and honest QC gates are essential before scaling neuroimaging compute.

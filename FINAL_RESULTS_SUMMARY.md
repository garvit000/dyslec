# Final Research Results Summary (`Dyslec`)

**Date:** 2026-12-25 | **Paper:** [FINAL_RESEARCH_PAPER.md](FINAL_RESEARCH_PAPER.md) | **Presentation:** [FINAL_PRESENTATION.md](FINAL_PRESENTATION.md)  
**Verified Frozen Mirror:** `results/etdd70_frozen/` (`97` artifacts + `SHA256_MANIFEST.csv`, committed on `origin/main`)

---

## 1. Track-by-Track Final Status

| Research Track | Status | Headline Verified Result |
|---|---|---|
| **`ETDD70` Eye-Tracking (`n = 70`)** | **`COMPLETED & FROZEN`** | `E4` Logistic Regression: **outer ROC-AUC `0.9384 ± 0.0806`**, pooled OOF AUC **`0.9184`** `[0.8424, 0.9780]`, **accuracy `0.8714`**, bal. acc. `0.8762 ± 0.0877`, **preliminary** 20-perm **`p = 0.0476`** (`0/20` null ≥ `0.8345`). |
| **`ds003126` MRI Pilot (`sub-047EPKL011005`)** | **`PREPROCESSING PASS / MOTION QC FAIL`** | Genuine Neurodesk **`fMRIPrep 25.2.8`** (`No errors to report!`, STC applied on `3/3` runs, `1.636 GiB` archive). Prespecified motion QC failed on `3/3` runs (`31.01% / 48.06% / 52.46%` FD `> 0.5 mm`). |
| **`ds003126` `MRIQC` Screening (`n = 58`)** | **`COMPLETED`** | Public `MRIQC 22.0.6` (`CC0`, `58/58` matched). Mean `fd_mean`: `DL 0.664`, `SpD 0.637`, `TD 0.558 mm`. |
| **`Prompt 11C` (`sub-047EPKL014062`, `TD`)** | **`PREFLIGHT COMPLETE / EXECUTION PENDING`** | `11/11` BIDS SHA-256 verified; `sub-047EPKL012074` (`DL`) queued behind it. |
| **Full-Cohort `ds003126` ML & Multimodal Fusion** | **`NOT COMPLETED`** | `ds003126` is a preprocessing/QC feasibility component only. No participant-level fusion between `ETDD70`, `ds003126`, and handwriting has been completed. |
| **Handwriting Analysis** | **`PROPOSED / FUTURE WORK`** | Stub only (`model/datasets/hand-writing/data.yaml`); no model trained. Audited synthetic dataset (`Zenodo 14852659`) uses character-level labels (`Normal`/`Reversal`/`Corrected`), unsuitable for clinical screening. See [HANDWRITING_COMPONENT_AUDIT.md](HANDWRITING_COMPONENT_AUDIT.md). |
| **`taran_2024` rs-fMRI Connectivity** | **`REMOVED FROM ACTIVE SCOPE`** | Historical `BLOCKED_PENDING_PERMISSION` & leakage audit retained for provenance ([PROMPT_12_TARAN_AUDIT_AND_DECISION.md](PROMPT_12_TARAN_AUDIT_AND_DECISION.md)); zero participant data downloaded. |
| **Legacy `model/` (`Confused-EEG`)** | **`ISOLATED & PRESERVED`** | Adult cognitive-confusion baseline untouched. |

---

## 2. Headline Key Findings (`ETDD70`, `5 × 3` Nested CV)

1. **Simple Regularized Linear Models Beat Overfitting Ensembles:** `E4` Logistic Regression (`train–outer gap = 0.0488`) outperformed `Random Forest` (`0.7429` acc, gap `0.1967`), `LightGBM` (`0.7571`, gap `0.1877`), and `XGBoost` (`0.7857`, gap `0.1623`).
2. **Parsimony Matches Full Feature Sets:** `E4` (`99` features, `0.8714` acc) is statistically indistinguishable from the classic `24`-feature baseline `A3` (`0.8714` acc, McNemar `p = 1.0000`), `T4` meaningful text alone (`33` features, outer AUC `0.9630 ± 0.0444`), and `L1`-selected `k=15` (`0.9363` pooled OOF AUC).
3. **Robust Above-Chance Signal:** Holm-adjusted McNemar vs. dummy `p = 0.0012`; 20 full nested-selection permutations (`22.1 h`) gave `0/20` null ≥ observed (`p = 0.0476`).
4. **Neuroscience-Aligned Drivers:** Top SHAP features were `T1/T4/T5_reading_speed_aoi_per_sec` and `T4_backward_sacc_prop` (`5/5` folds top-10).

---

## 3. Existing Verified Figure Gallery (`results/etdd70_frozen/`)

- **Prompt 7A (`E4` & Task Comparison):**
  - [roc_curves_e4.png](results/etdd70_frozen/experiments/etdd70_prompt7a/etdd70/etdd70_prompt7a_main/plots/roc_curves_e4.png)
  - [pr_curves_e4.png](results/etdd70_frozen/experiments/etdd70_prompt7a/etdd70/etdd70_prompt7a_main/plots/pr_curves_e4.png)
  - [confusion_matrices_e4.png](results/etdd70_frozen/experiments/etdd70_prompt7a/etdd70/etdd70_prompt7a_main/plots/confusion_matrices_e4.png)
  - [overfitting_gaps_e4.png](results/etdd70_frozen/experiments/etdd70_prompt7a/etdd70/etdd70_prompt7a_main/plots/overfitting_gaps_e4.png)
  - [task_comparison.png](results/etdd70_frozen/experiments/etdd70_prompt7a/etdd70/etdd70_prompt7a_main/plots/task_comparison.png)
- **Prompt 8A (XAI & Permutation Null):**
  - [shap_summary_e4.png](results/etdd70_frozen/experiments/etdd70_prompt8a/plots/shap_summary_e4.png)
  - [shap_beeswarm_e4_logreg.png](results/etdd70_frozen/experiments/etdd70_prompt8a/plots/shap_beeswarm_e4_logreg.png)
  - [heldout_permutation_importance_e4.png](results/etdd70_frozen/experiments/etdd70_prompt8a/plots/heldout_permutation_importance_e4.png)
  - [feature_importance_stability_e4.png](results/etdd70_frozen/experiments/etdd70_prompt8a/plots/feature_importance_stability_e4.png)
  - [label_permutation_null_distribution.png](results/etdd70_frozen/experiments/etdd70_prompt8a/plots/label_permutation_null_distribution.png)
- **Prompt 8B (Baselines, Ablations, Reduction, Calibration, Learning Curves):**
  - [baseline_vs_advanced_e4.png](results/etdd70_frozen/experiments/etdd70_prompt8b/plots/baseline_vs_advanced_e4.png)
  - [task_ablation_comparison.png](results/etdd70_frozen/experiments/etdd70_prompt8b/plots/task_ablation_comparison.png)
  - [feature_reduction_comparison.png](results/etdd70_frozen/experiments/etdd70_prompt8b/plots/feature_reduction_comparison.png)
  - [calibration_curves_e4.png](results/etdd70_frozen/experiments/etdd70_prompt8b/plots/calibration_curves_e4.png)
  - [learning_curves_e4.png](results/etdd70_frozen/experiments/etdd70_prompt8b/plots/learning_curves_e4.png)

# Experiment Methodology

**Research Title:** *Advancing Early Detection of Dyslexia by Leveraging AI and Neuroimaging for Enhanced Diagnosis*

---

## 1. Participant-Level Nested Cross-Validation

- **Default Protocol:** 5-fold outer `StratifiedGroupKFold` × 3-fold inner `StratifiedGroupKFold` grouped strictly by `subject_id` / `participant_id` with fixed random seeds (`random_seed: 42`).
- **Adaptability:** Fold counts may be adjusted only when justified by participant count or class distribution, and any change is documented in the experiment config.
- **In-Fold Isolation:** All data-dependent operations—imputation, scaling, clipping, feature selection, augmentation, confound adjustment, calibration, probability threshold selection, and hyperparameter tuning—are fitted exclusively within training folds.
- **Manifest Persistence:** Participant split manifests and out-of-fold (OOF) predictions are persisted for every run.

---

## 2. Iterative Model Optimisation Protocol (Stages A–E)

Models evaluated across suitable datasets: **Logistic Regression**, **SVM**, **Random Forest**, **LightGBM**, **XGBoost**.

- **Stage A (Baselines):** Fit dummy classifier (stratified) and default-parameter baselines across all 5 model families.
- **Stage B (Bounded Optimisation):** Perform hyperparameter tuning within the inner 3-fold CV using `RandomizedSearchCV`, `GridSearchCV`, or `Optuna`, with a bounded budget of ~20–30 configurations per model (`max_trials_per_model: 25`).
- **Stage C (Feature & Modality Ablation):** Compare scientifically justified feature groups and in-fold feature-selection methods (`none`, `mutual_info`, `l1_regularisation`), plus modality comparisons on matched participant subsets using identical outer folds.
- **Stage D (Untouched Outer Evaluation):** Evaluate selected configurations once on untouched outer test participants. Outer test performance is never used to iteratively redesign models or feature sets.
- **Stage E (Archival):** Save reproducible model pipelines, config snapshots, split manifests, and metrics for **all** runs (both successful and unsuccessful).

---

## 3. Data Augmentation Policy

- **Disabled by Default:** `augmentation.enabled: false` in `configs/base.yaml`.
- **Ablation Only:** Augmentation (`SMOTE` / bounded perturbation) is evaluated only in `configs/experiments/augmentation_ablation.yaml` after non-augmented baselines are established, and strictly inside training folds (`in_fold_only: true`).
- **Neuroimaging Guardrail:** Synthetic interpolation or random jittering is not assumed to produce physiologically plausible MRI measurements.

---

## 4. Research Control Experiments

1. **Dummy Classifier Baseline** (stratified chance benchmark).
2. **Demographic-Only Baseline** (where metadata permit, to isolate demographic vs. biometric/neural signal).
3. **Participant-Level Label Permutation Testing** (repeating the model-selection procedure under permuted participant labels where computationally feasible).
4. **Feature Stability Analysis** (rank correlation of SHAP / importance across outer folds).
5. **Confound & Overfitting Assessment** (age, site, head motion, ICV, and train-vs-test gap).
6. **Sensitivity/Specificity Trade-Off & Calibration Analysis**.

---

## 5. Participant-Level Evaluation & Metrics

- **Primary Evaluation Unit:** Participant-level performance. Multiple recordings/tasks per participant are either aggregated into a participant-level feature representation or aggregated at prediction time via a predefined rule; multiple recordings are never counted as independent test participants. Task-level results are reported only as secondary analyses.
- **Primary Ranking Metric:** `roc_auc` (predefined prior to running experiments).
- **Secondary Metrics:** `accuracy`, `balanced_accuracy`, `precision`, `sensitivity` (recall), `specificity`, `f1`, `pr_auc`, confusion matrices, fold-wise scores, mean ± SD, and confidence intervals where feasible.

---

## 6. Ordered Publication-Ready Tables (Exported as CSV, Markdown, LaTeX)

1. **Table 1:** Dataset characteristics and participant distributions.
2. **Table 2:** Participant inclusion, exclusions, and missing modalities.
3. **Table 3:** Extracted feature groups and feature counts.
4. **Table 4:** Baseline model performance (Stage A).
5. **Table 5:** Optimised model performance (Stage B).
6. **Table 6:** Ranked model comparisons (by `roc_auc`).
7. **Table 7:** Baseline versus optimised performance differences.
8. **Table 8:** Feature ablation results (Stage C).
9. **Table 9:** Structural, functional, and diffusion MRI modality comparisons (matched participants).
10. **Table 10:** Best model performance with uncertainty estimates.
11. **Table 11:** Control experiments and robustness analysis.
12. **Table 12:** Cross-dataset research findings and limitations.

---

## 7. Explainability & Research Integrity Rules

- **Explainability:** Generate SHAP values, permutation importance, fold-stability metrics, eye-tracking task comparisons, ROI importance visualisations, and task activation maps (kept strictly distinct from model importance maps). Explanations are computed on held-out observations without feeding back into model selection and are never interpreted as biological causation or clinical biomarkers.
- **Integrity:** Figshare reading-risk labels are never renamed as confirmed diagnoses; adult neuroimaging (`ds005577`) is never presented as direct early childhood detection; independent cohorts are not claimed as formal external validation or formal meta-analysis unless statistically justified.

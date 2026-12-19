# ETDD70 Participant-Level Label Permutation Test Report (Experiment C — Prompt 8A)

**Research Title:** *Advancing Early Detection of Dyslexia by Leveraging AI and Neuroimaging for Enhanced Diagnosis*  
**Date:** 2026-12-19 | **Primary Configuration:** Full `E4` `5×3` Nested Model Selection (`99` features, `5` candidate model families, `n_jobs=1`)

---

## 1. Protocol & Leakage-Free Null Design

- **Participant-Level Permutation:** Binary diagnostic labels (`35` dyslexic = `1`, `35` non-dyslexic = `0`) were permuted at the participant level using deterministic seeds (`42 + 10_000 + attempt_index`), preserving exact `35/35` class balance.
- **Split Preservation & Validation:** Every permutation reused the exact `5`-fold outer participant partition (`split_manifest.json`) and verified `>= 3` participants per class in every outer training fold (required for `3`-fold inner CV) and `>= 1` participant per class in every outer test fold.
- **Full Pipeline Refitting:** For every valid permutation, all `5` outer folds × `3` inner folds × `5` candidate families (`logistic_regression`, `svm`, `random_forest`, `xgboost`, `lightgbm`, `n_iter=24`) and all fold-local preprocessing (`SimpleImputer`, `VarianceThreshold`, `CorrelationThresholdFilter`, `StandardScaler`) were refitted from scratch—never reusing any model or hyperparameter from the original labels.

---

## 2. Pilot Execution Results (`20` Valid Permutations)

Sources: `outputs/experiments/etdd70_prompt8a/label_permutation_results.csv`, `label_permutation_summary.json`, `plots/label_permutation_null_distribution.png`.

| Metric | Observed Value (Original Labels) | Pilot Null Distribution (`N=20` Valid) |
| :--- | :---: | :---: |
| **Valid Permutations / Failed Permutations** | — | **`20` valid / `0` failed** |
| **Outer-Fold Mean Balanced Accuracy** | **`0.8345`** | Mean `0.4830 ± 0.0599` (Min `0.4019`, Max `0.6093`, 95th pct `0.5969`) |
| **Pooled OOF Balanced Accuracy (`N=70`)** | **`0.8286`** | Min `0.3429`, Max `0.5857` |
| **Null Runs ≥ Observed (`0.8345`)** | — | **`0 / 20`** |
| **Empirical `p`-value: `(1 + 0) / (1 + 20)`** | — | **`0.0476`** *(pilot minimum possible value)* |
| **Seeds Executed** | `42` | `10042`–`10061` (deterministic `seed = 42 + 10000 + idx`) |
| **Observed Runtime (`n_jobs=1`)** | `—` | Active CPU per permutation: `88.3–1,234.1 s` (typical `~105–255 s`; total wall-clock `79,494.5 s` / `22h 05m` including host sleep during `attempt 5`) |

---

## 3. Feasibility Assessment for `1,000` Permutations & Statistical Caution

1. **Why Execution Stopped After the `20`-Permutation Pilot:** Even at active local serial speed (`~118–250 s` per full nested model-selection permutation across `1,800` fits), **`1,000` permutations serially (`n_jobs=1`) would require `~33–65+` hours of continuous compute** (and wall-clock reached `22.08` hours for `20` permutations with host throttling/sleep). Per Section 6 (*"target 1,000 valid permutations if computationally feasible"*), scaling to `1,000` permutations locally at `n_jobs=1` is **not computationally feasible** and is recommended for parallel cloud/HPC execution.
2. **Strict No-Significance-Claim Rule for the Pilot:** Although `0 / 20` null permutations came within `22.5` percentage points of the observed `0.8345` balanced accuracy (null max `0.6093` vs. observed `0.8345`), **`N=20` is a pilot sample whose minimum achievable empirical p-value is `1/21 = 0.0476`**. In accordance with strict statistical standards, **we do not claim formal statistical significance from the `20`-permutation pilot alone**; rather, it provides strong preliminary evidence against chance-level memorisation/leakage, concordant with Prompt 8B's pooled `N=70` exact McNemar test against `DummyClassifier` (`p_holm = 0.0081`).

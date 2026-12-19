# ds003126 Experimental Design & Multimodal Readiness (Prompt 9A)

**Research Title:** *Advancing Early Detection of Dyslexia by Leveraging AI and Neuroimaging for Enhanced Diagnosis*  
**Date:** 2026-12-19 | **Status:** Planned Design (No MRI Models Trained)

---

## 1. Downstream MRI ML Experimental Design (Phase 10)

### 1.1 Cohorts & Comparisons
- **Primary Structural MRI (`sMRI`):** `TD` (`22`) vs. `DL` (`20`), **`N = 42`** (pending final `fMRIPrep` QC).
- **Primary Task-fMRI (`task-read`):** `TD` (`22`) vs. `DL` (`19`), **`N = 41`** (`sub-047EPKL012071` excluded due to `0` valid `_events.tsv` runs; pending final motion QC).
- **Matched Multimodal MRI Comparison (`sMRI` vs. `task-fMRI` vs. `sMRI+fMRI`):** Strictly restricted to the **`N = 41`** matched participants with both modalities passing QC so modality comparisons use identical outer folds.
- **Secondary Exploratory (`SpD`, `N = 16`):** Never merged silently into `DL` or `TD`; evaluated separately only as secondary exploratory checks (e.g., `SpD` projection onto `TD/DL` decision scores or exploratory `SpD vs TD` / `3`-class comparisons).

### 1.2 Cross-Validation, Preprocessing & Model Families
- **Splitting:** `5`-fold outer × `3`-fold inner participant-grouped `StratifiedGroupKFold` (`random_seed=42`, `~33` train / `~8–9` test per outer fold).
- **Fold-Local Operations Only:** Imputation, `VarianceThreshold`, correlation pruning, `StandardScaler` (linear/SVM), feature selection (`K <= 5–15` given `N=41–42`), and demographic/ICV/motion confound regression (`age`, `sex`, `eTIV`, `mean FD`) must be fitted **strictly inside training folds**.
- **Model Families:** `DummyClassifier` (stratified), `LogisticRegression` (strongly regularised L1/L2), `SVC` (linear / RBF), `RandomForestClassifier`, `XGBClassifier`, `LGBMClassifier` (with conservative low-complexity search spaces mirroring Prompt 7A).
- **Primary & Secondary Metrics:** Balanced accuracy, accuracy, sensitivity, specificity, precision, recall, F1, ROC-AUC, PR-AUC, MCC, confusion matrices, pooled OOF predictions (`N=41`/`42`), `2,000`-resample stratified bootstrap 95% CIs, paired McNemar/permutation tests with Holm–Bonferroni correction, `1,000`-permutation label test (on HPC/cloud), fold-specific SHAP, and feature stability.
- **Small-Sample Guardrails:** With only `8–9` test participants per outer fold, fold-level variance will be large (`1` participant = `~11–12%`); no accuracy promise is made, and `ETDD70` results are never used to justify MRI performance.

---

## 2. Multimodal Integration Readiness Audit (`ETDD70` vs. `ds003126`, Phase 11)

| Criterion | `ETDD70` (`Track A`) | `ds003126` (`Track B`) | Correspondence Verdict |
| :--- | :--- | :--- | :---: |
| **Modality** | Eye-tracking (`250 Hz`, Czech reading) | `3T` T1w sMRI + `task-read` fMRI | Disjoint modalities |
| **Cohort & Sample Size** | `70` Czech children (`35` dyslexic, `35` non-dyslexic) | `58` children (`22 TD`, `20 DL`, `16 SpD`) | Disjoint sample sizes (`70` vs `58`) |
| **Age Distribution** | `9–10` years (cohort-level metadata) | `8–13` years (mean `9.05`) | Different distributions |
| **Participant Identifiers** | Numeric IDs (`1003`–`1996`, Zenodo `17513247`) | BIDS IDs (`sub-047EPKL011005`, OpenNeuro `ds003126`) | **Zero overlap / linkage** |
| **Consent & Licence** | `CC-BY-4.0` (separate Czech study) | `CC0` (separate neuroimaging study) | Independent studies |

**Multimodal Conclusion:**
- There is **zero legitimate participant-level correspondence** between `ETDD70` and `ds003126`.
- **Prohibition:** Never pair, concatenate, or fuse `ETDD70` and `ds003126` features by matching diagnostic labels or synthetic pairing.
- **Valid Research Integration Design:** Treat `ETDD70` and `ds003126` strictly as **independent modality-specific cohorts**. Within `ds003126`, genuine paired multimodal fusion (`sMRI` + `task-fMRI`) **is** valid on the matched `N=41` children; across `ETDD70` and `ds003126`, synthesize complementary findings (eye-tracking behavioural screening vs. structural/functional neuroimaging signatures) rather than claiming paired multimodal classification.

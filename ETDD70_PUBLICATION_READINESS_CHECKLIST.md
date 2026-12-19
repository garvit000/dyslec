# ETDD70 Publication Readiness Checklist

**Research Title:** *Advancing Early Detection of Dyslexia by Leveraging AI and Neuroimaging for Enhanced Diagnosis*  
**Date:** 2026-12-19 | **Track:** Track A (`ETDD70` Behavioural Complement)

---

## 1. Ready for Complementary Behavioural Section of Manuscript

- [x] **Cohort & Provenance Verified:** `70` unique Czech children (`35` dyslexic, `35` non-dyslexic), age 9–10, `ETDD70` (`zenodo-17513247`, `CC-BY-4.0`).
- [x] **Leakage-Free Feature Tables:** `33` features/task, `99` combined (`E4`), `103` with contrasts (`E5`), `12` QC/pupil features isolated separately, `0` forbidden columns.
- [x] **Prespecified Primary Endpoint:** `E4` `5×3` nested model selection (`0.8345 ± 0.1517` Bal. Acc, `0.8286` pooled, `0.9050` fold-mean ROC-AUC, `0.8759` pooled ROC-AUC).
- [x] **Complete Comparative Benchmarks:** Fixed-family models (`E4` `LR` `0.8762 ± 0.0877`), simple interpretable baselines (`A1` `4`-feature `0.8581`, `A3` `24`-feature `0.8794`), `7`-way task ablation (`T4` primary driver), fold-local feature reduction (`K=5–25`) + stability (`Jaccard`/`Kuncheva`).
- [x] **Robustness & Calibration:** Scaling/imputation/correlation sensitivity, participant-level learning curves, Brier scores (`0.1184` uncalibrated `LR`), calibration plots.
- [x] **Statistical Rigour:** `2,000`-resample stratified bootstrap 95% CIs, exact McNemar & `5,000`-perm paired Brier tests, Holm–Bonferroni correction (`p_holm=0.0081` vs. `DummyClassifier`).
- [x] **Explainability & Stability:** Held-out fold-specific SHAP (`T4` share `38.1–38.9%`), `30`-repeat held-out permutation importance (`ρ=0.504–0.679` agreement), `7` collinear clusters (`|r| >= 0.90`).
- [x] **Automated Verification:** `46 / 46` project unit/integration tests pass (`pytest -v`).

## 2. Explicit Scope Boundaries & Pending Items (Must Not Overclaim)

- [ ] **Confirmatory `1,000`-Permutation Null Test:** Currently only a **`20`-permutation pilot** (`0/20` ≥ `0.8345`, `p=0.0476`) is completed locally; run `1,000` permutations on HPC/cloud before making confirmatory permutation p-value claims.
- [ ] **Independent External Cohort Validation:** Not yet available; do **not** claim clinical readiness or cross-linguistic generalisation.
- [ ] **Primary Neuroimaging Track (`ds003126`):** `fMRIPrep` preprocessing and MRI ML models remain pending HPC/cloud execution; do **not** present `ETDD70` eye-tracking results as neuroimaging-based diagnosis.
- [ ] **Secondary Neuroimaging Track (`taran_2024`):** Remains `BLOCKED_PENDING_PERMISSION`.

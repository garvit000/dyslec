# Prompt 10D — Research Results GitHub Preservation Audit

**Date:** 2026-12-24 | **Branch:** `main` (`cbd1e00`, `1` commit ahead of `origin/main` at `59ccb55`)  
**Policy:** Read-only audit — **no experiments rerun, no frozen results altered, no files overwritten, no commits, no pushes.**

---

## 1. Semantic Comparison of the 19 Differing Parquet Files

All **`19 / 19`** differing `data/processed/etdd70/` Parquet files (`12` cleaned task tables + `7` extracted feature/label/QC tables) were compared semantically against the verified `DYSLEXIA_RESEARCH_TRANSFER` backup:

- **Shapes identical:** `19 / 19` (`True`)
- **Column names identical:** `19 / 19` (`True`)
- **Dtypes identical:** `19 / 19` (`True`)
- **`subject_id` sets identical:** `19 / 19` (`True`)
- **`NaN` counts identical:** `19 / 19` (`True`)
- **Numeric value equality:** **`max_abs_diff = 0.0` (`exact_num_equal = True`) on ALL `19 / 19` files.**

**Conclusion:** Binary SHA-256 differences are strictly non-semantic Parquet writer/metadata differences across machines. Zero scientific or numerical discrepancy exists.

---

## 2. Investigation of the 6 Differing Pre-Existing `outputs/` Files (Not Overwritten)

| File | Diff Summary | Cause |
| :--- | :--- | :--- |
| `outputs/automation/antigravity_controller.jsonl` | `5` lines (`153 B` local vs `620 B` backup) | Different host infrastructure checks (`59ccb55`, `63.24 GB` free vs old laptop `edc744f`–`ecb6f60`, `12.07–13.77 GB` free) |
| `outputs/features/etdd70/etdd70_feature_extraction.log` | `2` lines | Run timestamp (`01:13:33` vs `20:48:25`), runtime & memory |
| `outputs/features/etdd70/feature_provenance_manifest.json` | `4` lines | `execution_time_sec` (`43.388` vs `29.749`) & `peak_traced_memory_mb` (`1096.02` vs `1151.15`) |
| `outputs/features/etdd70/feature_qc_and_leakage_audit.json` | `4` lines | Same runtime/memory fields only |
| `outputs/preprocessing/etdd70/etdd70_preprocessing.log` | `4` lines | Run timestamps only (`841/841` AppleDouble, `70/70` eligible identical) |
| `outputs/preprocessing/etdd70/processing_status.json` | `140` lines | Per-participant `updated_at_utc` timestamps only (`70` participants) |

---

## 3. Audit of Local Commit `cbd1e00` (`1` Commit Ahead of `origin/main`)

- **Author / Message:** `docs(prompt10c-pre): add new laptop migration, auth status, missing files, and readiness reports`
- **Files Changed (`6` files, `+168 / -6` lines):** `DEVELOPMENT_LOG.md`, `PROJECT_STATUS.md`, `NEW_LAPTOP_AUTHENTICATION_STATUS.md`, `NEW_LAPTOP_MISSING_FILES.md`, `NEW_LAPTOP_SETUP_REPORT.md`, `PROMPT_10C_READINESS_REPORT.md`.
- **Verdict:** **SAFE TO PUSH** — documentation only, zero source modifications, zero raw data, zero credentials.

---

## 4. `outputs/` Inventory & Proposed GitHub Preservation Plan

Total local `outputs/`: **`255` files, `13.26 MB`** (`.csv`: `40` / `2.74 MB`, `.json`: `42` / `3.18 MB`, `.png`: `15` / `1.94 MB`, `.joblib`: `150` / `5.40 MB`, `.log`: `6` / `6 KB`, `.jsonl`: `1`, `.yaml`: `1`).

### A. Exclude from GitHub (Keep Local / Backup Only)
- **Model Pipelines (`150` `.joblib` files, `5.400 MB`):** `outputs/experiments/etdd70_prompt7a/**/pipelines/**/*.joblib`
- **Large Raw Search Dump (`1` file, `956.55 KB`):** `outputs/experiments/etdd70_prompt7a/etdd70/etdd70_prompt7a_main/hyperparameter_search_results.csv`
- **Machine-Specific Logs (`7` files, `6.32 KB`):** `*.log` and `outputs/automation/antigravity_controller.jsonl`
- **Raw/Processed Datasets & Transfer Staging:** `data/`, `DYSLEXIA_RESEARCH_TRANSFER/`, `TRANSFER_SHA256_MANIFEST.csv`

### B. Proposed Lightweight Files Suitable for GitHub (`97` Files, **`6.929 MB`**)
All verified as genuine completed experiments with intact manifests (`reproducibility_manifest.json`, `prompt8a_manifest.json`, `prompt8b_manifest.json`) and `6/6` passing `verify-etdd70` SHA-256 digests:

- **Prompt 7A (`etdd70_prompt7a/etdd70/etdd70_prompt7a_main/`):**
  - `split_manifest.json` (`6.75 KB`), `reproducibility_manifest.json` (`1.14 KB`), `runtime_summary.csv` (`1.78 KB`), `task_comparison.csv` (`23.39 KB`), `experiment_results.csv`, `oof_predictions.csv`, `config_snapshot.yaml`, `plots/*.png` (ROC, PR, overfitting gaps, task comparison, confusion matrices), and optionally `checkpoints/*.json` (`30` files, `~3.0 MB`).
- **Prompt 8A (`etdd70_prompt8a/` — `17` files, `1.19 MB`):**
  - `collinear_feature_clusters.csv` (`1.38 KB`), `feature_importance_summary.csv` (`31.48 KB`), `heldout_permutation_importance_by_fold.csv` (`80.69 KB`), `label_permutation_results.csv` (`4.02 KB`), `label_permutation_summary.json` (`0.68 KB`), `prompt8a_manifest.json` (`0.90 KB`), `shap_importance_by_fold.csv` (`123.24 KB`), `shap_participant_explanations.csv` (`27.03 KB`), `shap_task_shares.csv` (`2.01 KB`), `shap_values_oof.csv` (`201.94 KB`), `stability_summary_metrics.csv` (`0.81 KB`), and `5` `plots/*.png`.
- **Prompt 8B (`etdd70_prompt8b/` — `24` files, `1.45 MB`):**
  - `e4_hyperparameter_sensitivity.csv`, `exp_{a,b,c,d}_*.csv` (`14` tables), `prompt8b_manifest.json` (`0.93 KB`), `stat_bootstrap_cis.csv` (`10.23 KB`), `stat_paired_comparisons.csv` (`4.40 KB`), and `5` `plots/*.png`.
- **Feature / QC / Audit Metadata (`10` files, `~100 KB`):**
  - `outputs/datasets/prompt9d_metadata_audit.json` (`11.09 KB`)
  - `outputs/features/etdd70/{feature_dictionary.csv,feature_missingness_report.csv,feature_provenance_manifest.json,feature_qc_and_leakage_audit.json}`
  - `outputs/preprocessing/ds003126/cohort_eligibility_summary.json` (`0.48 KB`)
  - `outputs/preprocessing/etdd70/{missingness_summary.csv,participant_qc_and_exclusions.csv,processing_status.json,qc_summary.json}`

*(Note: `ETDD70` uses numeric anonymized IDs `1003`–`1993` under CC-BY-4.0; no names/emails/credentials appear. Before committing, please confirm whether you want per-subject OOF/SHAP CSVs committed directly or excluded, and whether to publish via targeted `.gitignore` exceptions for `outputs/` or a read-only `results/etdd70_frozen/` mirror.)*

---

## 5. Awaiting User Approval

Please confirm:
1. Whether to push existing commit **`cbd1e00`** to `origin/main`.
2. Which option you prefer for GitHub preservation (**full `97`-file `6.93 MB` set** vs. **curated summary-only set excluding `checkpoints/*.json` and per-participant CSVs**).
3. Whether to add `.gitignore` exceptions for `outputs/` or mirror approved files to `results/etdd70_frozen/`.

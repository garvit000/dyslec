# Prompt 10D — Final GitHub Research Results Preservation Report

**Date:** 2026-12-24 | **Branch:** `main` | **Pre-Mirror Pushed Commit:** `cbd1e00` (`59ccb55..cbd1e00` fast-forward push verified)  
**Mirror Directory:** `results/etdd70_frozen/` (mirrors `outputs/<rel>` at `results/etdd70_frozen/<rel>` so `.gitignore`'s unanchored `outputs/` rule remains unchanged) | **SHA-256 Manifest:** `results/etdd70_frozen/SHA256_MANIFEST.csv`

---

## 1. Published Mirror Summary

- **Total Published Research Files:** **`97` files (`7,265,114` bytes / `6.929 MB`)** + `SHA256_MANIFEST.csv` (`97` rows) = **`98` tracked files** under `results/etdd70_frozen/`.
- **Gitignore Note:** Commit `1b9c4a0` initially committed only `PROMPT_10D_GITHUB_PRESERVATION_AUDIT.md`, `PROMPT_10D_GITHUB_PRESERVATION_REPORT.md`, and `results/etdd70_frozen/SHA256_MANIFEST.csv` because `.gitignore` contains an unanchored `outputs/` rule that matched `results/etdd70_frozen/outputs/`. Rather than modifying `.gitignore` or rewriting history, the mirrored subdirectories were placed directly under `results/etdd70_frozen/` (`datasets/`, `experiments/`, `features/`, `preprocessing/`), preserving each file's original `outputs/...` path in `SHA256_MANIFEST.csv` (`source_path`) and committed as a follow-up fast-forward commit.
- **Originals Preserved Unchanged:** `outputs/`, `data/`, `.gitignore`, and all `150` `.joblib` pipelines remain completely untouched and excluded from Git.
- **Privacy, Secret & Licensing Scan:**
  - Secret/token/private-key/email scan across all text/JSON/CSV/YAML candidates: **`0` hits**.
  - Local user path scan (`C:\Users\`, `Alankriti`, `Garvit`): **`0` hits**.
  - Licensing basis: `ETDD70` (`CC-BY-4.0`, anonymous numeric IDs `1003`–`1993`), `ds003126` `cohort_eligibility_summary.json` (`CC0`, aggregate counts only), `prompt9d_metadata_audit.json` (public API metadata only).

### Breakdown by Stage
- **Prompt 7A (`outputs/experiments/etdd70_prompt7a/`):** Evaluation CSVs, split/reproducibility manifests, per-config JSON checkpoints, config snapshot, and `6` `.png` figures (all `150` `.joblib` pipelines & `hyperparameter_search_results.csv` excluded).
- **Prompt 8A (`outputs/experiments/etdd70_prompt8a/`):** `17` files (`1.188 MB`) — SHAP, stability, collinearity, held-out permutation importance, `20`-perm pilot CSVs, manifest, and `5` `.png` figures.
- **Prompt 8B (`outputs/experiments/etdd70_prompt8b/`):** `24` files (`1.447 MB`) — Experiments A–D summaries/folds/OOFs, bootstrap CIs, paired tests, manifest, and `5` `.png` figures.
- **Feature, QC & Metadata Audits (`10` files):** `outputs/features/etdd70/*`, `outputs/preprocessing/etdd70/*`, `outputs/preprocessing/ds003126/cohort_eligibility_summary.json`, `outputs/datasets/prompt9d_metadata_audit.json`.

---

## 2. Explicit Exclusions (Not Committed)

- **`150` `.joblib` model pipelines** (`5.400 MB`)
- **`hyperparameter_search_results.csv`** (`956.55 KB`, raw grid dump)
- **`6` `.log` files** and **`outputs/automation/antigravity_controller.jsonl`** (machine-specific runtime logs)
- **`data/`**, **`DYSLEXIA_RESEARCH_TRANSFER/`**, and **`TRANSFER_SHA256_MANIFEST.csv`**

---

## 3. Integrity & Checksum Verification

- **Mirror SHA-256 Match:** **`97 / 97`** mirrored files match their original `outputs/` source SHA-256 digests (`0` mismatches).
- **Frozen `ETDD70` Checksums (`verify-etdd70` — Exit `0`):**
  - `7A_results`: `ced438a7efbd80ef` (`match: true`)
  - `7A_splits`: `8d307d66bce9949c` (`match: true`)
  - `8A_perm`: `b2e4bc3aa3f12d1e` (`match: true`)
  - `8A_shap`: `f45d2b93e810d3c3` (`match: true`)
  - `8B_boot`: `1299b647716258a8` (`match: true`)
  - `8B_paired`: `73db5abbd389fb92` (`match: true`)
- **Experiments Rerun / Models Retrained / Brainlife Jobs Initiated:** **None.**

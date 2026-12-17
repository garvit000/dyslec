# ETDD70 Eye-Tracking Preprocessing Report (Stage 5B)

**Dataset:** ETDD70 (`https://zenodo.org/records/17513247`, `cc-by-4.0`)  
**Config:** `configs/preprocessing/etdd70.yaml` | **Script:** `scripts/preprocess_etdd70.py`  
**Execution Date:** 2026-12-18

---

## 1. AppleDouble Metadata Artifact Audit (Stage 5A)

- **Found in `data/raw/etdd70/data/`:** `841` files prefixed with `._*`.
- **Verification:** `841 / 841` verified to carry the macOS AppleDouble magic header (`0x00051607`) and uniform `212`-byte size.
- **Handling:** Raw directory was left untouched; `ETDD70Preprocessor` excluded all `841` `._*` files from parsing and confirmed `0` `._*` files exist in `data/processed/etdd70/`.

---

## 2. Schema, Quality-Control & Missingness Results

- **Real CSVs Processed:** `840` (`70` participants × `3` tasks × `4` file types: `raw`, `fixations`, `saccades`, `metrics`).
- **Tasks Preserved Separately:** `T1_Syllables`, `T4_Meaningful_Text`, `T5_Pseudo_Text`.
- **Outliers & Author Metrics:** Statistical outliers were **not** arbitrarily removed (`remove_outliers: false`); author-supplied `*_metrics.csv` features were preserved without recomputation.
- **Quality-Control Findings (Observed):**
  - **Exact Duplicate Rows:** `0` across all 840 CSVs.
  - **Invalid Rows** (negative durations, negative pupil diameters, non-monotonic timestamps): `0` across all 840 CSVs.
  - **Max Raw Missing Gaze Rate Observed:** `0.0%` across all 70 participants (`raw` and `saccades` files had `0` null cells).
  - **Structural/AOI Nulls:** Expected non-gaze nulls observed only in `fixations` (`1,334` null cells across `210` files, e.g., `aoi_subline`/`aoi_line` for out-of-AOI fixations) and `metrics` (`2,587` null cells across `210` files, e.g., `content` on line-level AOIs or `mean_fix_dur_aoi` on skipped AOIs).

---

## 3. Participant Eligibility & Outputs Generated

- **Total Participants Inspected:** `70`
- **Eligible Participants:** **`70 / 70`** (`35 dyslexic`, `35 non-dyslexic`), **Excluded:** `0`
- **Cleaned Outputs (`data/processed/etdd70/`, `125.35 MB`):** 12 Parquet files (`{T1_Syllables, T4_Meaningful_Text, T5_Pseudo_Text}/{raw,fixations,saccades,metrics}_cleaned.parquet`).
- **QC & Manifest Reports:**
  - `outputs/preprocessing/etdd70/qc_summary.json`
  - `outputs/preprocessing/etdd70/missingness_summary.csv` (`840` rows)
  - `outputs/preprocessing/etdd70/participant_qc_and_exclusions.csv` (`70` rows)
  - `outputs/preprocessing/etdd70/processing_status.json` (`70` completed checkpoints)
  - `data/manifests/etdd70_participant_manifest.csv` (updated with `quality_control_status=pass`, `inclusion_status=included`)

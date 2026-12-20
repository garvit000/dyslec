# Third Dataset Verification Report (Prompt 9D)

**Research Title:** *Advancing Early Detection of Dyslexia by Leveraging AI and Neuroimaging for Enhanced Diagnosis*  
**Date:** 2026-12-20 | **Verification Method:** Automated API Metadata Inspection ([verify_third_dataset_candidates.py](file:///C:/Users/Alankriti%20Rastogi/Desktop/dyslexia/dyslec/scripts/verify_third_dataset_candidates.py)) + Web Literature Discovery (Zero Raw Scans Downloaded)

---

## 1. Executive Decision

- **Primary Candidate (Exploratory Adult Cross-Cohort MRI Only):** **`OpenNeuro ds005577` (`v1.0.0`)** — `70` young adults (`35 dyslexia`, `35 control`, ages `17.0–37.0`), `CC0`, `42.853 GB`, `T1w` + `dMRI` + `task-fMRI`.
- **Backup Candidate (Exploratory Adult MRI Only):** **`OpenNeuro ds004786` (`v1.0.1`, MorphoSem)** — `40` adults (`20 DYS`, `20 CTL`, ages `20.0–29.0`), `CC0`, `31.683 GB`, `T1w` + `task-fMRI`.
- **Core Scientific Recommendation (Prompt 9D Crucial Finding):**  
  Because **every accessible third dyslexia dataset with verified diagnostic labels (`ds005577`, `ds004786`) is an *adult* cohort**—and **zero candidate pediatric datasets passed all label, control-group, licence, and zero-budget size checks**—**we explicitly recommend proceeding primarily with the two existing pediatric datasets (`ETDD70` frozen + `ds003126` primary child MRI)** for the core early-detection thesis. `ds005577` may be added *only* later (`FUTURE_RESEARCH_WORK`) as a strictly separate, adult cross-cohort MRI sensitivity check (never merged with `ds003126`).

---

## 2. Automated API Verification Summary (`2026-12-20`)

All OpenNeuro `participants.tsv`, `dataset_description.json`, root directory listings, Figshare v2 article metadata, Zenodo search hits, and Mendeley Data API endpoints were queried directly without downloading MRI payloads:

| ID | Verified Cohort (`participants.tsv`) | Verified Licence | Verified Size | Outcome |
| :--- | :--- | :---: | :---: | :--- |
| **`ds005577`** | `70` adults (`35 control`, `35 dyslexia`; `17–37` yrs) | `CC0` | `42.853 GB` | **`PRIMARY CANDIDATE` (Adult MRI)** |
| **`ds004786`** | `40` adults (`20 CTL`, `20 DYS`; `20–29` yrs) | `CC0` | `31.683 GB` | **`BACKUP CANDIDATE` (Adult MRI)** |
| **`ds006636`** | `204` rows, **only `participant_id` column; `0` phenotype files** | `CC0` | `57.933 GB` | **REJECTED** (no public diagnosis labels) |
| **`ds009097`** | `15` children (`15 dyslexia`, **`0` controls**) | `CC0` | `0.012 GB` | **REJECTED** (single class; no controls) |
| **`ds005341`** | `49` adults (`code` column only, no explicit group label) | `CC0` | `121.195 GB` | **REJECTED** (ambiguous labels + size) |
| **`ds003604`** | `322` children (typical longitudinal; no dyslexia diagnosis col) | `CC0` | `678.673 GB` | **REJECTED** (no dyslexia labels + `678.67 GB`) |
| **Figshare `3521379`** | `Recording Data.zip` (not extracted) | `null` in API | `0.004 GB` | **REJECTED** (licence unspecified in API) |
| **`taran_2024`** | Prior audited blocked GitHub repo | `unspecified` | `0.038 GB` | **REJECTED** (`BLOCKED_PENDING_PERMISSION`) |
| **Mendeley `7j7n2r2zcm.3`** | API returned `name=null`, `n_files=0` | `null` in API | `0.000 GB` | **REJECTED** (inaccessible/empty API + broad LD) |
| **Dyslexia Data Consortium** | Portal-gated multisite consortium | DUA required | N/A | **REJECTED** (manual registration gate) |

Complete machine-readable rows appear in [THIRD_DATASET_CANDIDATES.csv](file:///C:/Users/Alankriti%20Rastogi/Desktop/dyslexia/dyslec/THIRD_DATASET_CANDIDATES.csv).

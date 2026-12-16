# Dataset Audit (Stage 3)

**Research Title:** *Advancing Early Detection of Dyslexia by Leveraging AI and Neuroimaging for Enhanced Diagnosis*  
**Audit Date:** 2026-12-16

---

## 1. Table 1: Dataset Characteristics

| Dataset ID | Cohort | Modality | Version | Licence | Raw Size | Derivatives Present | Verification Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `etdd70` | Child (Czech, 9–10 yrs) | Eye-Tracking (250 Hz) | `zenodo-17513247` | `cc-by-4.0` | 148.69 MB (0.15 GB) | Yes (precomputed fixations, saccades, metrics, ROIs) | **Verified** (Zenodo API + `dyslexia_class_label.csv`) |
| `ds003126` | Child (8–13 yrs, mean 9.05) | 3T Task-fMRI + T1w sMRI | `1.4.0` | `CC0` | 3.84 GB (639 files) | **No** (`derivatives/` absent) | **Verified** (OpenNeuro GraphQL + `participants.tsv`) |
| `figshare_risk` | Child (reading-risk) | Eye-Tracking | `c.3521379.v1` | `unspecified_in_api` | 3.57 MB (`Recording Data.zip`) | Pending zip inspection | **Provisional** (Figshare API confirms downloadable zip; internal schema pending Stage 4) |
| `ds005577` | Adult (Dutch, 17–37 yrs, mean 23.33) | T1w sMRI + Multi-shell DWI + 3× Task-fMRI | `1.0.0` | `CC0` | 42.85 GB (1,414 files) | **No** (`derivatives/` absent) | **Verified** (OpenNeuro GraphQL + `participants.tsv`) |

---

## 2. Table 2: Participant Distribution, Eligibility & Modality Availability

| Dataset ID | Verified $N$ | Verified Class Distribution | Age Range | Sex / Handedness | Modality Availability & Eligibility Notes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `etdd70` | 70 | 35 `dyslexic`, 35 `non-dyslexic` | 9–10 yrs (README) | Not in label CSV (pending `data.zip` check) | 3 reading tasks; per-task missingness pending `data.zip` inspection |
| `ds003126` | 58 | 22 `TD`, 16 `SpD`, 20 `dyslexia` | 8–13 yrs (mean 9.05) | 2 sexes (`M`/`F`) in `participants.tsv` | All 58 listed in `participants.tsv` & `README`; per-scan QC/missingness pending BIDS download |
| `figshare_risk` | Pending zip inspection | Pending zip inspection (paper reports 97 HR / 88 LR) | Pending zip inspection | Pending zip inspection | Downloadable `Recording Data.zip` (3.57 MB); labels are **reading-risk**, not confirmed dyslexia |
| `ds005577` | 70 | 35 `dyslexia`, 35 `control` | 17–37 yrs (mean 23.33) | 2 sexes; 70 right-handed | T1w + DWI (`b=0,1200,3000`) + 3 block fMRI tasks; per-scan QC pending BIDS download |

---

## 3. Dataset Suitability Verdicts

1. **`etdd70` — SUITABLE (Priority 1):** Open CC-BY-4.0 licence, balanced $N=70$ (35/35), 0.15 GB size, precomputed metrics + raw 250 Hz data, supports participant-level `StratifiedGroupKFold`. Confounders: narrow age band (9–10 yrs), Czech orthography only.
2. **`ds003126` — SUITABLE WITH PREPROCESSING CONSTRAINTS (Priority 2, Central Child Neuroimaging):** Open CC0 licence, $N=58$ (22 TD, 16 SpD, 20 dyslexia), manageable 3.84 GB raw size. **Constraint:** No precomputed derivatives; requires `fMRIPrep` + `FreeSurfer`/`ANTs` (under WSL2/Docker or Linux) before feature extraction. Small $N$ requires strict 5×3 nested CV and careful confound control (age, sex, head motion).
3. **`figshare_risk` — PROVISIONALLY SUITABLE PENDING ZIP INSPECTION (Priority 3):** Confirmed downloadable participant-level archive (`Recording Data.zip`, 3.57 MB), not merely aggregate statistics. **Constraint:** Licence unspecified in Figshare API; internal participant IDs/formats must be inspected before confirming suitability. Labels represent **reading-risk**, never confirmed dyslexia.
4. **`ds005577` — SUITABLE BUT DISK-CONSTRAINED (Priority 4, Adult Neuroimaging):** Open CC0 licence, balanced $N=70$ (35/35), rich multi-shell DWI + 3× fMRI + T1w. **Constraints:** **42.85 GB raw size** + no derivatives exceeds current **59.59 GB free disk** if processed alongside raw `ds003126` without external storage or staged cleanup; requires WSL2/Docker for `fMRIPrep`/`QSIPrep`. Adult results are **not** direct evidence of early childhood detection.

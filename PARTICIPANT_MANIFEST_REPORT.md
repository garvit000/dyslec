# Participant Manifest Report (Prompt 4)

**Date:** 2026-12-17

---

## 1. Generated Dataset-Specific Manifests (Local `data/manifests/`, Gitignored)

1. **`data/manifests/etdd70_participant_manifest.csv`**
   - **Rows / Unique Participants:** `70` rows / `70` unique participants (`35 dyslexic`, `35 non-dyslexic`).
   - **Availability & Inclusion:** `70` available, `70` included (`T1_Syllables`, `T4_Meaningful_Text`, `T5_Pseudo_Text`).
   - **Demographics:** Individual `age` and `sex` left `null` (not provided in `dyslexia_class_label.csv`; cohort age 9–10 yrs per `README.md`).

2. **`data/manifests/ds003126_participant_manifest.csv`**
   - **Rows / Unique Participants:** `232` rows (58 `smri_t1w` + 174 `fmri_bold`) / `58` unique participants (`22 TD`, `20 DL`, `16 SpD`).
   - **Primary Binary Cohort (`DL` vs `TD`):** `42` participants (`20 DL`, `22 TD`) for T1w sMRI; `41` participants (`19 DL`, `22 TD`) have >=1 event-backed BOLD run (`sub-047EPKL012071` [`DL`] has 0 event-backed BOLD runs).
   - **Exploratory Cohort (`SpD`):** `16` participants (`64` rows: 16 T1w + 48 BOLD) marked `inclusion_status=exploratory_spd` and kept strictly separate from `TD` and `DL`.
   - **Excluded Runs:** `6` BOLD runs marked `exclusion_reason=missing_events_tsv_aborted_run`.

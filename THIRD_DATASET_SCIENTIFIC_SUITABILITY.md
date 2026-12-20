# Third Dataset Scientific Suitability Assessment (Prompt 9D)

**Research Title:** *Advancing Early Detection of Dyslexia by Leveraging AI and Neuroimaging for Enhanced Diagnosis*  
**Date:** 2026-12-20

---

## 1. Compatibility With Existing Research Cohorts

| Comparison Axis | Existing Track A (`ETDD70`) | Existing Track B (`ds003126`) | Candidate 1 (`ds005577`) | Candidate 2 (`ds004786`) |
| :--- | :--- | :--- | :--- | :--- |
| **Age Group** | **Children (`9–10` yrs)** | **Children (`8–13` yrs, mean `9.05`)** | **Adults (`17–37` yrs, mean `23.33`)** | **Adults (`20–29` yrs, mean `23.2`)** |
| **Modality** | Eye-tracking (`250 Hz`, 3 Czech tasks) | `T1w` sMRI + `task-read` fMRI | `T1w` sMRI + `dMRI` + `task-fMRI` (`read`, `rhyme`, `wgen`) | `T1w` sMRI + `task-fMRI` (`morphosem`, `localizer`) |
| **Sample & Balance** | `70` (`35 DL` / `35 control`) | `58` (`22 TD`, `20 DL`, `16 SpD`) | `70` (`35 dyslexia` / `35 control`) | `40` (`20 DYS` / `20 CTL`) |
| **Participant Independence** | Disjoint Czech cohort | Disjoint German/Austrian cohort | Disjoint Dutch adult cohort | Disjoint French adult cohort |

---

## 2. Can Independent Validation or Cross-Dataset Comparison Be Performed?
1. **No Shared Participants / Zero Multimodal Merging:** All cohorts are completely independent individuals. Features from `ETDD70`, `ds003126`, and `ds005577`/`ds004786` **must never** be concatenated or paired.
2. **Same-Modality Cross-Cohort Comparison (`ds003126` vs. `ds005577`):**
   - **Structural MRI (`T1w` morphometry `Family S1`):** Scientifically **possible** as an exploratory cross-age comparison (testing whether FreeSurfer Desikan–Killiany cortical/subcortical patterns learned on pediatric `ds003126` generalize to, or differ from, compensated adult brains in `ds005577`, **strictly with developmental age confounding explicitly declared**).
   - **Functional MRI:** Both include reading tasks (`task-read`), though task stimuli/language/trial designs differ (German childhood reading vs. Dutch adult lexical decision/rhyme/fluency), preventing zero-shot voxel-level GLM transfer without harmonizeable ROI contrast abstractions.
   - **Why `ds005577` Is NOT Pediatric Early-Detection Validation:** Because our research targets **early detection of dyslexia** in children (`8–13` yrs), an adult cohort (`17–37` yrs) reflects lifelong reading compensation and maturation, not early childhood screening.
3. **Why No Eye-Tracking Third Dataset Passed:** No open eye-tracking dataset passed verified licence + label inspection alongside `ETDD70` (Figshare `3521379` returned `license=null`).

---

## 3. Final Scientific Recommendation
**Proceed with the existing two core pediatric datasets (`ETDD70` + `ds003126`) as the primary research pillars.**  
Record **`OpenNeuro ds005577`** (`N=70` adults, `CC0`) as the **Primary Third Candidate** (and `ds004786`, `N=40`, as Backup) **strictly for optional post-`ds003126` adult MRI cross-cohort sensitivity analysis** once `ds003126` preprocessing, QC, and nested-CV evaluation are complete—not as a prerequisite to delay Prompt 10 / `ds003126` MRI execution.

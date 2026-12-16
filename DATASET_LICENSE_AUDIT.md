# Dataset Licence & Permission Audit

**Date:** 2026-12-17

---

## 1. Licence Matrix (Code vs. Participant Data)

| Dataset | Source | Code Licence | Participant Data Licence | Status |
| :--- | :--- | :--- | :--- | :--- |
| **`ds003126` v1.4.0** | OpenNeuro (`doi:10.18112/openneuro.ds003126.v1.4.0`) | N/A (BIDS data) | **`CC0`** (Public Domain Dedication) | **CLEAR FOR RESEARCH** |
| **`etdd70`** | Zenodo (`10.5281/zenodo.17513247`) | N/A (Data + docs) | **`CC-BY-4.0`** (Attribution required) | **CLEAR FOR RESEARCH** |
| **`taran_2024`** | GitHub (`yastrip/ml-dyslexia-cortex`, commit `5e189f7`) | **Unspecified (`License: None`)** | **Unspecified in repo**; *Cortex* 2024 paper states raw pediatric data (ages 8–12) are available on reasonable request with IRB/DUA | **BLOCKED PENDING AUTHOR CLARIFICATION** |

---

## 2. Taran et al. (2024) Licensing Assessment

- **Finding:** The GitHub API reports `License: None`, and `README.md` contains no open-source code licence or data-reuse licence for the `.txt`/`.zip` connectivity matrices or `behavioral_data_Sep24.sav`.
- **Policy:** Public GitHub visibility does **not** grant automatic research reuse or redistribution rights for human neuroimaging/behavioural data. Accordingly, `taran_2024` is marked `blocked_pending_author_clarification` in `configs/datasets/taran_2024.yaml`.

---

## 3. Draft Email Requesting Clarification from Corresponding Author

> **Subject:** Data and Code Reuse Permission Inquiry — *ml-dyslexia-cortex* (*Cortex*, 2024)
>
> Dear Prof. Horowitz-Kraus and Dr. Taran,
>
> I am writing regarding the companion GitHub repository (`https://github.com/yastrip/ml-dyslexia-cortex`, commit `5e189f7`) for your 2024 *Cortex* article, *"Distinct connectivity patterns between perception and attention-related brain networks characterize dyslexia: machine learning applied to resting-state fMRI."*
>
> We are conducting a methodological academic study (*"Advancing Early Detection of Dyslexia by Leveraging AI and Neuroimaging for Enhanced Diagnosis"*) evaluating participant-independent cross-validation and explainability across open dyslexia datasets. Because the GitHub repository currently lists no explicit `LICENSE` file for either the analysis scripts or the precomputed connectivity/behavioural files (`*_features_*.txt`, `*.zip`, `behavioral_data_Sep24.sav`), could you kindly clarify:
> 1. Whether the precomputed connectivity matrices and behavioural metadata in the repository are permitted for non-commercial academic secondary analysis (and under what licence or attribution terms); and
> 2. Whether any additional institutional data-use agreement or IRB confirmation is required.
>
> Thank you very much for your time and for making your research materials visible to the community.
>
> Sincerely,  
> [Your Name / Affiliation]

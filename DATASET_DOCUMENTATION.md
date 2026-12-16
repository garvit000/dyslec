# Dataset Documentation

**Research Title:** *Advancing Early Detection of Dyslexia by Leveraging AI and Neuroimaging for Enhanced Diagnosis*

---

## 1. Verified Dataset Records

### 1.1 `etdd70` (Zenodo Record `17513247`)
- **Source:** `https://zenodo.org/records/17513247` | **Licence:** `cc-by-4.0` | **Access:** Open
- **Files (148.69 MB total):** `data.zip` (127.55 MB), `fixation_images.zip` (21.07 MB), `tasks_stimuli.zip` (0.07 MB), `rois.zip` (0.01 MB), `dyslexia_class_label.csv`, `README.md`.
- **Cohort & Tasks:** 70 Czech children (35 `dyslexic`, 35 `non-dyslexic`), aged 9–10 years, 250 Hz binocular eye-tracking across 3 Czech reading tasks (syllables, meaningful text, pseudo-text).

### 1.2 `ds003126` (OpenNeuro `ds003126` v1.4.0)
- **Source:** `https://openneuro.org/datasets/ds003126/versions/1.4.0` | **DOI:** `doi:10.18112/openneuro.ds003126.v1.4.0` | **Licence:** `CC0`
- **Size:** 3.84 GB (639 files, BIDS-formatted, no `derivatives/` directory).
- **Cohort & Paradigm:** 58 children aged 8–13 years (mean 9.05): 22 `TD`, 16 `SpD` (isolated spelling deficit), 20 `dyslexia`. 3T T1w structural MRI + event-related reading `task-read` fMRI (60 words + 60 matched pseudohomophones across 3 runs of 40 items).

### 1.3 `figshare_risk` (Figshare Collection `3521379`)
- **Source:** `https://doi.org/10.6084/m9.figshare.c.3521379` | **Licence:** Unspecified in API (`v1`)
- **Files:** Article `4204824` (`Recording Data.zip`, 3.57 MB). Exact internal participant manifest pending Stage 4 extraction. Labels represent **reading-risk** (high-risk vs. low-risk), not clinical dyslexia.

### 1.4 `ds005577` (OpenNeuro `ds005577` v1.0.0)
- **Source:** `https://openneuro.org/datasets/ds005577` | **DOI:** `doi:10.18112/openneuro.ds005577.v1.0.0` | **Licence:** `CC0`
- **Size:** 42.85 GB (1,414 files, BIDS-formatted, no `derivatives/` directory).
- **Cohort & Paradigm:** 70 right-handed Dutch adults aged 17–37 years (mean 23.33): 35 `dyslexia`, 35 `control`. 3T Siemens Prisma: T1w MPRAGE, multi-shell DWI (`b=0, 1200, 3000` A-P + reverse P-A b0), and 3 block-design task-fMRI runs (covert letter fluency `wgen`, visual rhyme decision `rhyme`, lexical decision `read`) + fieldmaps.

---

## 2. Standardized Participant Manifest Schema (`src/dyslec/datasets/manifest.py`)

All datasets map into a unified manifest schema (`MANIFEST_COLUMNS`) using `subject_id` strictly for grouping and traceability (never as a predictive feature):
`dataset_id`, `dataset_version`, `subject_id`, `original_label`, `mapped_label`, `age`, `sex`, `task_id`, `modality`, `recording_path`, `availability_status`, `quality_control_status`, `inclusion_status`, `exclusion_reason`.

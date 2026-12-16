# Dataset Acquisition Report (Prompt 4)

**Research Title:** *Advancing Early Detection of Dyslexia by Leveraging AI and Neuroimaging for Enhanced Diagnosis*  
**Date:** 2026-12-17

---

## 1. Acquisition Summary

| Dataset | Source | Status | Files Downloaded | Actual Disk Size | Checksum Verification |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`etdd70`** | [Zenodo 17513247](https://zenodo.org/records/17513247) | **Acquired & Validated** | 6 source archives/files (`148.69 MB` raw; `840` real CSVs extracted from `data.zip`) | **713,503,807 bytes (0.665 GB)** (raw zips + extracted `data/`) | All 6 source MD5s verified; SHA-256 recorded in `data/manifests/etdd70_checksums.csv` |
| **`ds003126` v1.4.0** | [OpenNeuro v1.4.0](https://openneuro.org/datasets/ds003126/versions/1.4.0) | **Acquired & Validated** | **642 files** (BIDS snapshot `1.4.0`) | **4,122,122,064 bytes (3.839 GB)** | All 642 sizes matched snapshot `1.4.0`; SHA-256 recorded in `data/manifests/ds003126_checksums.csv` |
| **`taran_2024`** | [GitHub `yastrip/ml-dyslexia-cortex`](https://github.com/yastrip/ml-dyslexia-cortex) | **BLOCKED_PENDING_PERMISSION** | 0 (not downloaded) | 0 GB | Retained in `configs/datasets/taran_2024.yaml`; awaiting author permission |

---

## 2. Technical Acquisition Notes

- **Exact v1.4.0 Snapshot Enforcement:** During `ds003126` acquisition, our size-verification check detected that OpenNeuro's public S3 mirror served stale `v1.1.0` metadata (`CHANGES` = 407 bytes). `scripts/acquire_ds003126.py` was switched to the exact OpenNeuro CRN snapshot endpoint (`snapshots/1.4.0/files/`), guaranteeing all 642 files match `v1.4.0`.
- **Resumable & Git-Excluded Storage:** All raw data reside under `data/raw/` and manifests under `data/manifests/`, both excluded from Git tracking via `.gitignore`.

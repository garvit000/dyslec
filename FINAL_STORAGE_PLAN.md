# Final Storage Plan (Post-Acquisition Actuals)

**Date:** 2026-12-17  
**Remaining Free Storage (Verified):** **56.78 GB free** / 475.65 GB total.

---

## 1. Actual Acquired Storage

| Dataset | Status | Actual Raw/Extracted Disk Usage | Checksum Manifest |
| :--- | :--- | :--- | :--- |
| **`etdd70`** | Acquired & Validated | **713,503,807 bytes (0.665 GB)** (6 archives + extracted `data/`) | `data/manifests/etdd70_checksums.csv` |
| **`ds003126` v1.4.0** | Acquired & Validated | **4,122,122,064 bytes (3.839 GB)** (642 BIDS files) | `data/manifests/ds003126_checksums.csv` |
| **`taran_2024`** | `BLOCKED_PENDING_PERMISSION` | **0 GB** (not downloaded) | — |
| **Total Acquired** | — | **~4.504 GB** | — |

---

## 2. Provisional Preprocessing Storage Note

- **Remaining Free Storage:** **56.78 GB** is available for downstream preprocessing and outputs.
- **Provisional MRI Scratch:** The previously estimated ~25–32 GB peak scratch footprint for `ds003126` `fMRIPrep` remains **provisional** until single-participant pilot measurements and software overhead are observed. No Docker, FreeSurfer, or large external packages were installed in Stage 4.

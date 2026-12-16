# Final Storage & Acquisition Plan

**Verified Free Disk Space:** **59.59 GB free** / 475.65 GB total (Windows 11).

---

## 1. Storage Breakdown Across the Three Finalised Datasets

| Dataset | Official Download Command | Verified Raw Size | Est. Extracted / Processed Size | Est. Temp / Scratch Size | Peak Disk Footprint |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `etdd70` | `zenodo_get 17513247 -o data/raw/etdd70` | **0.15 GB** (148.69 MB) | ~0.20 GB (Est.) | ~0.20 GB (Est.) | ~0.55 GB |
| `taran_2024` | `git clone https://github.com/yastrip/ml-dyslexia-cortex data/raw/taran_2024 && git -C data/raw/taran_2024 checkout 5e189f714d1409ce5c8a9f9c5f570b31adf58a9d` *(BLOCKED pending permission)* | **0.04 GB** (37.6 MB) | ~0.15 GB (Est., unzipped `.txt`) | ~0.05 GB (Est.) | ~0.24 GB |
| `ds003126` (`v1.4.0`) | `openneuro-py download --dataset ds003126 --tag 1.4.0 --target-dir data/raw/ds003126` | **3.84 GB** | ~6–8 GB (Est., derivatives) | ~15–20 GB (Est., `fMRIPrep` workdir) | ~25–32 GB |
| **Total (All 3)** | — | **~4.03 GB** | **~6.35–8.35 GB** | **~15.25–20.25 GB** | **~26–33 GB** |

---

## 2. Acquisition Readiness & Safe Cleanup

- **Feasibility Verdict:** Replacing `ds005577` (42.85 GB) with `taran_2024` (~37.6 MB) reduces total raw storage from ~47 GB to **~4.03 GB**, making all three datasets **fully feasible** within the **59.59 GB** free disk space.
- **Safe Cleanup Protocol:** During `ds003126` MRI preprocessing, process participants in small batches and delete the reproducible `fMRIPrep` `work/` scratch directory after each batch's BIDS derivatives and QC reports are verified.
- **Current Status:** No bulk downloads have been executed. Small metadata verification for `taran_2024` (`behavioral_data_Sep24.sav` and `.txt` headers) awaits your explicit approval and author permission clarification.

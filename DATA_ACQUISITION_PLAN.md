# Data Acquisition Plan

**System Free Disk Space (Verified):** **59.59 GB free** / 475.65 GB total.

---

## 1. Official Download Methods & Storage Budget

| Dataset | Official Download Command | Verified Raw Size | Est. Processed Size | Est. Temp / Container Scratch | Subset Download Possible? | Derivatives Reduce Cost? |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `etdd70` | `zenodo_get 17513247 -o data/raw/etdd70` | **0.15 GB** (148.69 MB) | ~0.05 GB (Est.) | ~0.3 GB (Est.) | Yes (individual zips via Zenodo API) | Yes (precomputed fixations/saccades/metrics included) |
| `figshare_risk` | `curl -L https://ndownloader.figshare.com/files/6861996 -o data/raw/figshare_risk/Recording_Data.zip` | **0.004 GB** (3.57 MB) | ~0.02 GB (Est.) | ~0.05 GB (Est.) | Single zip file | Pending zip inspection |
| `ds003126` | `openneuro-py download --dataset ds003126 --tag 1.4.0 --target-dir data/raw/ds003126` | **3.84 GB** | ~6–10 GB (Est.) | ~15–20 GB (Est., fMRIPrep workdir) | Yes (`--include sub-047EPKL011005/*`) | **No** (no `derivatives/` folder) |
| `ds005577` | `openneuro-py download --dataset ds005577 --target-dir data/raw/ds005577` | **42.85 GB** | ~25–40 GB (Est.) | ~50+ GB (Est., fMRIPrep + QSIPrep) | Yes (`--include sub-107/*`) | **No** (no `derivatives/` folder) |

---

## 2. Phased Acquisition Strategy (Disk-Constrained)

1. **Phase A (Immediate upon approval):** Download `etdd70` (0.15 GB) and `figshare_risk` (3.57 MB). Total < 0.2 GB.
2. **Phase B (Child Neuroimaging — `ds003126`):** Download `ds003126` (3.84 GB). Even with ~15–20 GB temporary `fMRIPrep` working directory, total peak usage (~24 GB) fits comfortably within **59.59 GB free**. Clean `work/` scratch after extracting verified derivatives.
3. **Phase C (Adult Neuroimaging — `ds005577`):** **Do not download full 42.85 GB onto the current 59.59 GB free drive** alongside `ds003126` raw/work files. Options: (a) attach external SSD/secondary drive (>=150 GB free), (b) use cloud/HPC compute, or (c) download a 2-subject pilot subset via `openneuro-py --include` for pipeline verification first.

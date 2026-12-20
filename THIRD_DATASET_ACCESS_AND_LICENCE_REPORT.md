# Third Dataset Access and Licence Report (Prompt 9D)

**Date:** 2026-12-20 | **Constraint Verified:** Zero large downloads performed; all access checks used public metadata APIs.

---

## 1. Licence & Automated Access Matrix

| Candidate | Repository / Endpoint | Licence Evidence | Automated API Downloadability | Access Verdict |
| :--- | :--- | :--- | :--- | :--- |
| **`ds005577`** | OpenNeuro CRN GraphQL & HTTPS snapshots (`v1.0.0`) | `CC0` verified in `dataset_description.json` | Yes (`42.853 GB`, `1,414` files; unfeasible locally on `12 GB` free disk, requires NSG/HPC/chunked `/kaggle/tmp`) | **OPEN (`CC0`) — Large Cloud Size** |
| **`ds004786`** | OpenNeuro CRN GraphQL & HTTPS snapshots (`v1.0.1`) | `CC0` verified in `dataset_description.json` | Yes (`31.683 GB`, `1,169` files; requires NSG/HPC/chunked `/kaggle/tmp`) | **OPEN (`CC0`) — Large Cloud Size** |
| **`ds006636` / `ds005341` / `ds003604` / `ds009097`** | OpenNeuro CRN | `CC0` | Open API access, **rejected on missing/single-class labels or excessive size (`121–679 GB`)** | **Rejected on Data/Size Grounds** |
| **Benfatto et al. (`Figshare 3521379`)** | Figshare API v2 (`/collections/3521379`, `/articles/4204824`) | `license: {"value": null, "name": null, "url": null}` in official API | Single `3.57 MB` zip | **REJECTED (Unspecified API Licence)** |
| **`taran_2024`** | GitHub `yastrip/ml-dyslexia-cortex` | `unspecified_in_repo` | Blocked by existing `Taran2024Preprocessor` guard | **REJECTED (`BLOCKED_PENDING_PERMISSION`)** |
| **Mendeley `7j7n2r2zcm.3`** | Mendeley Data API (`version=3`) | `null` (`0` files returned in public API response) | Failed automated metadata retrieval | **REJECTED (Inaccessible via API)** |
| **Dyslexia Data Consortium** | `dyslexia.computing.clemson.edu` | Controlled Data Use Agreement (DUA) | Requires manual institutional portal sign-up | **REJECTED (Manual Gate)** |
| **Zenodo Secondary Hits (`14852659`, `5361049`, `5361479`)** | Zenodo REST API | `14852659` is synthetic handwriting YOLO; `5361049`/`5361479` are `"access_right": "restricted"` | N/A | **REJECTED (Wrong Modality / Restricted)** |

---

## 2. Privacy & Compliance Rules
- **`ETDD70`** (`CC-BY-4.0`, `Zenodo 17513247`) and **`ds003126`** (`CC0`, `OpenNeuro v1.4.0`) already hold clean verified open licences.
- Neither `ds005577` nor `ds004786` should be downloaded locally; if `ds005577` is ever evaluated after `ds003126`, acquisition must use gated cloud scripts (`confirm_download=True`) directly in cloud scratch storage.

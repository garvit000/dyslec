# Project Status

**Repository:** `https://github.com/garvit000/dyslec`  
**Updated:** 2026-12-16  
**Research Title:** *Advancing Early Detection of Dyslexia by Leveraging AI and Neuroimaging for Enhanced Diagnosis*

---

## 1. Current Phase & Milestone Summary

- **Phase 1 (Scientific Direction):** Complete (`0c75484`).
- **Phase 2 (Repository Audit):** Complete (`82a6e08`).
- **Phase 3A (Architecture & Foundation):** Complete (`0730faa`, `0e2de14`, `2bcabb4`).
- **Phase 3B (Dataset Verification, Acquisition Planning & Preparation):** Complete & unit-tested (17/17 tests passing).
- **Next Phase (Pending Approval):** Stage 4 — Download Priority 1 (`ETDD70`, 0.15 GB) and Priority 3 (`Figshare`, 3.57 MB) eye-tracking data + Priority 2 (`ds003126`, 3.84 GB) child MRI upon storage/Docker confirmation.

---

## 2. Dataset Verification Summary

| Dataset | Status | Verified $N$ | Raw Size | Derivatives | Suitability |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `etdd70` | **Verified** | 70 (35/35) | 0.15 GB | Yes (metrics/fixations/saccades) | **Suitable (Priority 1)** |
| `ds003126` (`v1.4.0`) | **Verified** | 58 (22 TD / 16 SpD / 20 dys) | 3.84 GB | No | **Suitable with WSL2/Docker preprocessing (Priority 2)** |
| `figshare_risk` | **Provisional** | Pending zip inspection | 0.004 GB | Pending zip inspection | **Provisionally Suitable (Priority 3, reading-risk only)** |
| `ds005577` (`v1.0.0`) | **Verified** | 70 (35/35) | 42.85 GB | No | **Disk/Compute-Constrained (Priority 4, needs >=150 GB free)** |

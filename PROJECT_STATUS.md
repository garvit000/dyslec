# Project Status

**Repository:** `https://github.com/garvit000/dyslec`  
**Updated:** 2026-12-22 (New Laptop Migration — Prompt 10C-PRE)  
**Research Title:** *Advancing Early Detection of Dyslexia by Leveraging AI and Neuroimaging for Enhanced Diagnosis*

---

## 1. Three-Track Status Summary

- **Track A (`ETDD70` Complementary Child Eye-Tracking):** **COMPLETED ON OLD LAPTOP (Prompts 7A, 8A, 8B, 8C); `outputs/experiments/` TRANSFER REQUIRED ON NEW LAPTOP.** Raw (`6/6` SHA-256) and processed/feature tables (`data/processed/etdd70/`) are verified present locally; the `6` frozen `outputs/experiments/etdd70_prompt{7a,8a,8b}/` artifacts (`verify-etdd70`) are gitignored and must be copied from the old laptop without retraining.
- **Track B (`ds003126` Primary Child Neuroimaging):** **New Laptop `.venv` & Raw BIDS Restored (`59ccb55`); Prompt 10C `BLOCKED` at Brainlife Auth & Explicit Upload/Submit Gate.**
  - Raw `ds003126 v1.4.0` (`642` files, `3.84 GB`) and pilot `sub-047EPKL011005` (`11/11` SHA-256 verified) are present locally with `63.24 GB` free disk (`Windows 11`, `12` CPUs, `15.70 GB` RAM, `RTX 4050`).
  - Real pilot execution remains **`NOT_EXECUTED`** (`0` participants processed, `0` derivatives generated, `cohort_scaleup_authorized=False`) awaiting `npm install -g brainlife`, `bl login --ttl 7`, `--project-id`, and explicit upload/job confirmations.
- **Track C (`taran_2024` & Prompt 9D Third Dataset Audit):** **`taran_2024` remains `BLOCKED_PENDING_PERMISSION`.** Prompt 9D identified `ds005577` (`70` adults) and `ds004786` (`40` adults) as optional adult-only exploratory candidates while prioritising existing pediatric cohorts (`ETDD70` + `ds003126`).
- **Legacy `model/` (`Confused-EEG`):** Preserved untouched.

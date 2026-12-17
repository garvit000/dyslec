# Safe Storage & Cleanup Policy (Stage 5F)

**Implementation:** `src/dyslec/preprocessing/storage.py` (`StorageManager`)  
**Current Free Storage:** **51.53 GB** / 475.65 GB (Windows 11)

---

## 1. Non-Negotiable Protection Rules

1. **Protected Paths (Deletion Strictly Forbidden):** `data/raw/`, `data/manifests/`, `data/processed/`, `outputs/` (QC reports, derivatives, models, results). `StorageManager` raises `StorageSafetyError` on any overlap.
2. **Allowlisted Temp Paths Only:** Only explicitly registered temporary directories (`data/tmp_work/`) can ever be cleaned.
3. **Dry-Run Default & Validation Gate:** `clean_temp_dir(..., dry_run=True)` previews deletions without removing files; `validation_passed=True` is mandatory before temporary files become eligible for cleanup.
4. **Audit & Troubleshooting Logs:** Every cleanup call writes a record to `outputs/storage_cleanup_audit.jsonl`, and `.log`/`.jsonl` files are preserved by default (`preserve_logs=True`).

---

## 2. Free-Space Reserve & WSL2 Virtual Disk Behaviour

- **Recommended Minimum Free-Space Reserve:** **`>= 15.0 GB`** (preferably **`>= 20.0 GB`** before starting MRI container batches) to protect Windows 11 paging, WSL2 virtual disk expansion, and Docker layers.
- **WSL2 `ext4.vhdx` Sparse Disk Note:** Deleting files inside WSL2 Linux or removing Docker containers does **not** immediately shrink `ext4.vhdx` or return equivalent gigabytes to the Windows host without explicit compaction (`Optimize-VHD` / `diskpart`). Virtual disks and Docker images are never automatically compacted or removed without explicit user approval.

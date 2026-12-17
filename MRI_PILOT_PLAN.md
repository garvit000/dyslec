# Single-Participant MRI Pilot Plan (Stage 5E)

**Config:** `configs/experiments/mri_pilot.yaml` | **Status:** `planned_awaiting_approval` (Not Executed)

---

## 1. Pilot Participant Selection (Technical Criteria Only)

- **Selected Participant:** `sub-047EPKL011005` (`ds003126` v1.4.0)
- **Rationale:** Selected strictly on verified technical completeness in `data/manifests/ds003126_participant_eligibility.csv` (`1` valid `RAS` T1w structural scan `(176, 224, 224)` + `3` valid event-backed `LAS` BOLD runs `run-01`, `run-02`, `run-03`), **not** expected classification performance.

---

## 2. Conservative Resource Allocation & Planned Command

- **Container:** `nipreps/fmriprep:24.1.1`
- **CPU / RAM Limits:** `--nthreads 4 --omp-nthreads 2 --mem-mb 12000` (with `--fs-no-reconall` tested first if 15.70 GB host RAM constrains FreeSurfer, or full recon-all on HPC/32 GB RAM).
- **Pre-Start Guard:** `StorageManager.ensure_disk_reserve(required_gb=20.0)` must pass before launching.

```bash
docker run --rm \
  -v "${PWD}/data/raw/ds003126:/data:ro" \
  -v "${PWD}/data/processed/ds003126/fmriprep:/out" \
  -v "${PWD}/data/tmp_work/pilot_047EPKL011005:/work" \
  -v "${PWD}/environments/freesurfer_license.txt:/opt/freesurfer/license.txt:ro" \
  nipreps/fmriprep:24.1.1 \
  /data /out participant \
  --participant-label 047EPKL011005 \
  --output-spaces MNI152NLin2009cAsym:res-2 \
  --nthreads 4 --omp-nthreads 2 --mem-mb 12000 \
  --work-dir /work --notrack
```

---

## 3. Pilot Measurements to Record Before Scaling Cohort

1. `wall_clock_runtime_sec` (total preprocessing time for 1 subject)
2. `peak_ram_gb` (to verify no OOM swap thrashing on 15.70 GB host)
3. `peak_temp_work_gb` (actual `work/` size prior to cleanup)
4. `permanent_derivatives_gb` (actual size of output BIDS derivatives + HTML QC)
5. `docker_image_disk_gb` / WSL2 `ext4.vhdx` delta
6. `qc_mean_fd_mm` and `qc_registration_pass` from `fMRIPrep` HTML/confounds TSV

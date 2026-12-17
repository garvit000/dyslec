# Single-Participant MRI Pilot Plan (Stage 5E / 5.1)

**Config:** `configs/experiments/mri_pilot.yaml` | **Portable Script:** `scripts/run_fmriprep_pilot.py`  
**Status:** `planned_awaiting_approval` (Not Executed; Local Execution Not Approved)

---

## 1. Pilot Participant Selection

- **Selected Participant:** `sub-047EPKL011005` (`ds003126` v1.4.0)
- **Rationale:** Complete `RAS` T1w structural scan + `3` valid event-backed `LAS` BOLD runs (`run-01`, `run-02`, `run-03`), chosen purely on technical completeness.

---

## 2. Portable Execution Commands (HPC Recommended; Cloud VM Alternative)

```bash
# HPC (Apptainer/Singularity) — dry-run preview:
PYTHONPATH=src python scripts/run_fmriprep_pilot.py --env configs/environments/hpc.yaml --runtime apptainer

# HPC execution (after environment setup & approval):
PYTHONPATH=src python scripts/run_fmriprep_pilot.py --env configs/environments/hpc.yaml --runtime apptainer --execute

# Cloud VM (Docker) execution (after VM setup & approval):
PYTHONPATH=src python scripts/run_fmriprep_pilot.py --env configs/environments/cloud_vm.yaml --runtime docker --execute
```

## 3. Pilot Measurements Required Before Cohort Batching

Record `wall_clock_runtime_sec`, `peak_ram_gb`, `peak_temp_work_gb`, `permanent_derivatives_gb`, container disk overhead, `qc_mean_fd_mm`, and `qc_registration_pass`.

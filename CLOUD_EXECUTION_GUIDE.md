# Dedicated Cloud Linux VM Execution Guide (`ds003126` MRI)

**Config:** `configs/environments/cloud_vm.yaml`  
**Portable Scripts:** `scripts/run_fmriprep_pilot.py --env configs/environments/cloud_vm.yaml --runtime docker`

---

## 1. Recommended VM Specification (Do Not Provision Without Approval)

- **OS:** Ubuntu 22.04 LTS with Docker Engine installed.
- **Instance Sizing:** `8` vCPUs, `32 GB` RAM, `120–150 GB` SSD (covers `3.84 GB` raw BIDS, `~15 GB` Docker image, `~2 GB` TemplateFlow, `~20 GB` batch `work/` scratch, `~10 GB` derivatives, and `>= 30 GB` free reserve).
- **Cost & Persistence:** Stop/deallocate VM between batches; sync verified `derivatives/` and QC reports (`sub-*.html`) to local/research storage before terminating.
- **Data-Use Policy:** `ds003126` is `CC0`, `ETDD70` is `CC-BY-4.0`. Never upload `taran_2024` (blocked) or any participant data without explicit approval (`allow_cloud_upload: false` by default).

---

## 2. Exact Commands on Cloud VM (After Approval)

```bash
docker pull nipreps/fmriprep:24.1.1
PYTHONPATH=src python scripts/run_fmriprep_pilot.py --env configs/environments/cloud_vm.yaml --runtime docker --execute
PYTHONPATH=src python scripts/run_fmriprep_batch.py --env configs/environments/cloud_vm.yaml --runtime docker --limit 5 --execute
```

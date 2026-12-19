# ds003126 Google Colab Environment Report (Prompt 9B)

**Research Title:** *Advancing Early Detection of Dyslexia by Leveraging AI and Neuroimaging for Enhanced Diagnosis*  
**Date:** 2026-12-20 | **Repository Base:** `19a4e0d` | **Execution Context:** Local Windows Workspace (`Google Colab Live Runtime: NOT RUN`)

---

## 1. Verified Facts vs. Live Colab Execution Status

- **Live Google Colab Session Status:** **NOT RUN** (this agent executed inside the local Windows workspace; interactive Google Drive authorization and live Colab VM resource probes must be run by the researcher inside [DS003126_Colab_Environment_and_Preprocessing_Pilot.ipynb](file:///C:/Users/Alankriti%20Rastogi/Desktop/dyslexia/dyslec/notebooks/mri/DS003126_Colab_Environment_and_Preprocessing_Pilot.ipynb)).
- **Verified Local Host Probe (`audit_colab_runtime()`):**
  - OS / Python: `Windows-10-10.0.26200-SP0` / Python `3.10.6`
  - Visible CPUs: `4` | Detected RAM: `7.70 GB`
  - Free Local Disk (`C:`): **`11.62 GB` / `236.98 GB`**
  - GPU Available: `False` (`None` — fMRIPrep CPU/RAM/disk bound; GPU runtime not needed)
  - Core Packages Verified: `nibabel 5.4.2`, `pandas 2.2.3`, `numpy 2.1.3`, `scipy 1.15.3`, `pyyaml 6.0.3`, `pydantic 2.12.5`
  - Missing MRI Feature / Orchestration Libraries: `nilearn`, `pybids`, `dipy`, `nipype` (`NOT_INSTALLED`)
- **Verified Configs (`configs/environments/colab.yaml`):**
  - `environment_id: "colab"`, `platform: "google_colab"`, `allow_cloud_upload: false`, `max_cpus: 2`, `max_ram_gb: 12.0`, `min_free_disk_gb: 10.0`.

---

## 2. Historical & Estimated Storage Strategy (`assess_mri_storage_budget`)

| Storage Location | Purpose | Historical / Estimated Requirement | Gate Rule |
| :--- | :--- | :---: | :--- |
| **Colab Local (`/content/ds003126_work`)** | `nipreps/fmriprep:24.1.1` image (`~12–15 GB`), TemplateFlow (`~1.5–2.5 GB`), single-subject `work/` (`~10–25 GB` peak) | **`~42.5 GB` peak upper bound** | Never run if local free GB `< required_gb`; never clean failed `work/`. |
| **Google Drive (`/content/drive/MyDrive/Dyslec_MRI`)** | Persistent raw `ds003126` (`~3.839 GB` -> `~4.0 GB` budget), permanent derivatives (`~20 GB` FreeSurfer / `~10 GB` `--fs-no-reconall`), logs & manifests (`~1.0 GB`) | **`~21–25 GB` persistent** | Separate from ephemeral `/content`; Drive is never used as `fMRIPrep` `--work-dir`. |

---

## 3. Architectural Verdict & Assumptions

- **Verified Limitation (Assumption Tested in Section 3 & 9 of Notebook):** Standard free Google Colab VMs typically provide `~12.7 GB` RAM, `~70–100 GB` total local VM disk (before OS/preinstalled images), `~15 GB` default Google Drive quota, and **no privileged Docker daemon or Apptainer runtime**.
- Consequently, Google Colab is **PASS** for environment auditing, BIDS/manifest inspection, and lightweight tabular ML (`ETDD70` / extracted MRI features), but **HIGHLY RESTRICTED / LIKELY BLOCKED** for full containerized `fMRIPrep 24.1.1` execution unless backed by a container-capable runtime.

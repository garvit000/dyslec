# Reproducible Neuroimaging Processing Environment Reference
# Used for external BIDS preprocessing (fMRIPrep / FreeSurfer / ANTs / QSIPrep / DIPY)
# Do NOT run heavy MRI preprocessing inside the lightweight ML Python environment.

FROM python:3.11-slim

ENV DEBIAN_FRONTEND=noninteractive \
    PYTHONUNBUFFERED=1

RUN apt-get update && apt-get install -y --no-install-recommends \
    git \
    curl \
    ca-certificates \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Python neuroimaging analysis & BIDS utilities
RUN pip install --no-cache-dir \
    nibabel>=5.3 \
    nilearn>=0.11 \
    pybids>=0.17 \
    dipy>=1.9 \
    numpy>=1.26 \
    pandas>=2.2 \
    scipy>=1.12 \
    scikit-learn>=1.5

# Note: Full fMRIPrep, FreeSurfer, ANTs, FSL, and QSIPrep pipelines are intended
# to be executed via their official versioned Docker/Singularity containers
# (e.g., nipreps/fmriprep, pennbbl/qsiprep, freesurfer/freesurfer) when raw
# derivatives are not already available on OpenNeuro.

WORKDIR /workspace

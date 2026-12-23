#!/usr/bin/env bash
# Single-subject fMRIPrep pilot for OpenNeuro ds003126 v1.4.0 on Neurodesk Play.
# Pilot subject: sub-047EPKL011005 (11 BIDS files, ~68.36 MB, CC0 public domain).
# Run inside a Neurodesk Play terminal after registering your free FreeSurfer license.txt.

set -euo pipefail

SUB="047EPKL011005"
SUB_DIR="sub-${SUB}"
BASE="${HOME}/dyslec_pilot"
BIDS_DIR="${BASE}/bids"
DERIV_DIR="${BASE}/derivatives/fmriprep"
WORK_DIR="${BASE}/work"
FS_LICENSE="${FS_LICENSE:-${HOME}/license.txt}"
FMRIPREP_VERSION="${FMRIPREP_VERSION:-24.1.1}"
CRN_BASE="https://openneuro.org/crn/datasets/ds003126/snapshots/1.4.0/files"

if [[ ! -f "${FS_LICENSE}" ]]; then
  echo "ERROR: FreeSurfer license not found at ${FS_LICENSE}"
  echo "Register (free academic) at https://surfer.nmr.mgh.harvard.edu/registration.html"
  echo "Upload license.txt to ${HOME}/license.txt or set FS_LICENSE=/path/to/license.txt"
  exit 1
fi

mkdir -p "${BIDS_DIR}/${SUB_DIR}/ses-1/anat" \
         "${BIDS_DIR}/${SUB_DIR}/ses-2/func" \
         "${DERIV_DIR}" \
         "${WORK_DIR}"

echo "=== Neurodesk host resources (CPU / RAM / disk) ==="
nproc 2>/dev/null || true
free -h 2>/dev/null || true
df -h "${HOME}"

fetch_file() {
  local rel="$1"
  local encoded="${rel//\//:}"
  local dest="${BIDS_DIR}/${rel}"
  if [[ -s "${dest}" ]]; then
    echo "  [cached] ${rel}"
  else
    echo "  [fetch]  ${rel}"
    curl -fSL --retry 3 --retry-delay 3 "${CRN_BASE}/${encoded}" -o "${dest}"
  fi
}

echo "=== Fetching root BIDS metadata (ds003126 v1.4.0, CC0) ==="
for f in dataset_description.json participants.tsv participants.json task-read_bold.json task-read_events.json README CHANGES; do
  fetch_file "${f}"
done

echo "=== Fetching pilot subject ${SUB_DIR} (11 files, ~68.36 MB) ==="
fetch_file "${SUB_DIR}/ses-1/anat/${SUB_DIR}_ses-1_T1w.json"
fetch_file "${SUB_DIR}/ses-1/anat/${SUB_DIR}_ses-1_T1w.nii.gz"
for run in 01 02 03; do
  fetch_file "${SUB_DIR}/ses-2/func/${SUB_DIR}_ses-2_task-read_run-${run}_bold.json"
  fetch_file "${SUB_DIR}/ses-2/func/${SUB_DIR}_ses-2_task-read_run-${run}_bold.nii.gz"
  fetch_file "${SUB_DIR}/ses-2/func/${SUB_DIR}_ses-2_task-read_run-${run}_events.tsv"
done

echo "=== Loading fMRIPrep module in Neurodesk ==="
if command -v ml >/dev/null 2>&1; then
  if ! ml "fmriprep/${FMRIPREP_VERSION}" 2>/dev/null; then
    echo "NOTE: fmriprep/${FMRIPREP_VERSION} not found; loading default available fmriprep module."
    ml fmriprep
  fi
elif ! command -v fmriprep >/dev/null 2>&1; then
  echo "ERROR: Neither 'ml' nor 'fmriprep' is available. Open fMRIPrep from Neurodesktop menu first."
  exit 1
fi

echo "=== Running fMRIPrep pilot (${SUB_DIR}, STC enabled, volume-only --fs-no-reconall) ==="
fmriprep "${BIDS_DIR}" "${DERIV_DIR}" participant \
  --participant-label "${SUB}" \
  --fs-license-file "${FS_LICENSE}" \
  --fs-no-reconall \
  --output-spaces MNI152NLin2009cAsym:res-2 \
  --nprocs 2 \
  --omp-nthreads 2 \
  --mem-mb 8000 \
  --work-dir "${WORK_DIR}" \
  --notrack \
  --skip-bids-validation

echo "=== Verifying pilot outputs ==="
ls -lh "${DERIV_DIR}/${SUB_DIR}.html"
find "${DERIV_DIR}/${SUB_DIR}" -maxdepth 4 -type f | sort | head -n 40

echo "=== Packaging derivatives for local download ==="
tar -czf "${BASE}/${SUB_DIR}_fmriprep_pilot.tar.gz" -C "${DERIV_DIR}" "${SUB_DIR}" "${SUB_DIR}.html"
ls -lh "${BASE}/${SUB_DIR}_fmriprep_pilot.tar.gz"
echo "DONE: Download ${BASE}/${SUB_DIR}_fmriprep_pilot.tar.gz to your laptop and extract into data/processed/ds003126/fmriprep_pilot/"

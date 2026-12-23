#!/usr/bin/env bash
# Single-subject fMRIPrep pilot for OpenNeuro ds003126 v1.4.0 on Neurodesk Play.
# Pilot subject: sub-047EPKL011005 (11 BIDS files, ~68.36 MB, CC0 public domain).
# Run inside a Neurodesk Play terminal after registering your free FreeSurfer license.txt.

set -euo pipefail

SUB="047EPKL011005"
SUB_DIR="sub-${SUB}"
BASE="${HOME}/dyslec_pilot"
BIDS_DIR="${BASE}/bids"
FMRIPREP_VERSION="${FMRIPREP_VERSION:-25.2.8}"
DERIV_DIR="${BASE}/derivatives/fmriprep-${FMRIPREP_VERSION}"
WORK_DIR="${BASE}/work/fmriprep-${FMRIPREP_VERSION}"
FS_LICENSE="${FS_LICENSE:-${HOME}/license.txt}"
FS_SUBJECTS_DIR="${FS_SUBJECTS_DIR:-${HOME}/freesurfer-subjects-dir}"
ARCHIVE_PATH="${BASE}/${SUB_DIR}_fmriprep-${FMRIPREP_VERSION}_pilot.tar.gz"
CRN_BASE="https://openneuro.org/crn/datasets/ds003126/snapshots/1.4.0/files"

if [[ ! -f "${FS_LICENSE}" ]]; then
  echo "ERROR: FreeSurfer license not found at ${FS_LICENSE}"
  echo "Register (free academic) at https://surfer.nmr.mgh.harvard.edu/registration.html"
  echo "Upload license.txt to ${HOME}/license.txt or set FS_LICENSE=/path/to/license.txt"
  exit 1
fi

# Ensure FreeSurfer SUBJECTS_DIR exists and is writable before starting fMRIPrep
mkdir -p "${FS_SUBJECTS_DIR}"
PROBE_FILE="$(mktemp "${FS_SUBJECTS_DIR}/.write_test.XXXXXX")"
rm -f "${PROBE_FILE}"
export SUBJECTS_DIR="${FS_SUBJECTS_DIR}"
echo "=== FreeSurfer SUBJECTS_DIR verified writable: ${SUBJECTS_DIR} ==="

# Version-isolated derivatives and work directories (prevents cross-version mixing)
mkdir -p "${BIDS_DIR}/${SUB_DIR}/ses-1/anat" \
         "${BIDS_DIR}/${SUB_DIR}/ses-2/func" \
         "${DERIV_DIR}" \
         "${WORK_DIR}"

echo "=== Neurodesk host resources (CPU / RAM / disk) ==="
nproc 2>/dev/null || true
free -h 2>/dev/null || true
df -h "${HOME}"

echo "=== Existing derivative/work directories (not deleted or mixed) ==="
ls -ld "${BASE}/derivatives/"* "${BASE}/work/"* 2>/dev/null || true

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

echo "=== Verifying/fetching root BIDS metadata (ds003126 v1.4.0, CC0) ==="
for f in dataset_description.json participants.tsv participants.json task-read_bold.json task-read_events.json README CHANGES; do
  fetch_file "${f}"
done

echo "=== Verifying/fetching pilot subject ${SUB_DIR} (11 files, ~68.36 MB) ==="
fetch_file "${SUB_DIR}/ses-1/anat/${SUB_DIR}_ses-1_T1w.json"
fetch_file "${SUB_DIR}/ses-1/anat/${SUB_DIR}_ses-1_T1w.nii.gz"
for run in 01 02 03; do
  fetch_file "${SUB_DIR}/ses-2/func/${SUB_DIR}_ses-2_task-read_run-${run}_bold.json"
  fetch_file "${SUB_DIR}/ses-2/func/${SUB_DIR}_ses-2_task-read_run-${run}_bold.nii.gz"
  fetch_file "${SUB_DIR}/ses-2/func/${SUB_DIR}_ses-2_task-read_run-${run}_events.tsv"
done

echo "=== Loading fMRIPrep ${FMRIPREP_VERSION} module in Neurodesk ==="
if command -v ml >/dev/null 2>&1; then
  if ! ml "fmriprep/${FMRIPREP_VERSION}" 2>/dev/null; then
    echo "ERROR: fmriprep/${FMRIPREP_VERSION} module is not available in this Neurodesk session."
    echo "Refusing to silently fall back to flagged version 24.1.1."
    echo "Available fmriprep modules:"
    ml av fmriprep 2>&1 || true
    exit 1
  fi
elif ! command -v fmriprep >/dev/null 2>&1; then
  echo "ERROR: Neither 'ml' nor 'fmriprep' is available. Open fMRIPrep from Neurodesktop menu first."
  exit 1
fi

echo "=== Active fMRIPrep version ==="
fmriprep --version

echo "=== Running fMRIPrep ${FMRIPREP_VERSION} pilot (${SUB_DIR}, STC enabled, volume-only --fs-no-reconall) ==="
fmriprep "${BIDS_DIR}" "${DERIV_DIR}" participant \
  --participant-label "${SUB}" \
  --fs-license-file "${FS_LICENSE}" \
  --fs-subjects-dir "${SUBJECTS_DIR}" \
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
tar -czf "${ARCHIVE_PATH}" -C "${DERIV_DIR}" "${SUB_DIR}" "${SUB_DIR}.html"
ls -lh "${ARCHIVE_PATH}"
echo "DONE: Download ${ARCHIVE_PATH} to your laptop and extract into data/processed/ds003126/fmriprep_pilot/"

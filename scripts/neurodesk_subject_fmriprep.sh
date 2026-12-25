#!/usr/bin/env bash
# Sequential single-subject fMRIPrep 25.2.8 runner for OpenNeuro ds003126 v1.4.0 on Neurodesk Play.
# Uses the EXACT verified configuration of the successful sub-047EPKL011005 pilot.
# Usage: bash scripts/neurodesk_subject_fmriprep.sh <SUBJECT_LABEL_OR_sub-ID>
# Example: bash scripts/neurodesk_subject_fmriprep.sh sub-047EPKL011008

set -euo pipefail

if [[ $# -ne 1 ]]; then
  echo "Usage: bash $0 <SUBJECT_LABEL_OR_sub-ID>"
  exit 1
fi

RAW_SUB="$1"
SUB="${RAW_SUB#sub-}"
SUB_DIR="sub-${SUB}"

BASE="${HOME}/dyslec_cohort"
BIDS_DIR="${BASE}/bids"
FMRIPREP_VERSION="25.2.8"
DERIV_DIR="${BASE}/derivatives/fmriprep-${FMRIPREP_VERSION}"
WORK_DIR="${BASE}/work/fmriprep-${FMRIPREP_VERSION}/${SUB_DIR}"
FS_LICENSE="${FS_LICENSE:-${HOME}/license.txt}"
FS_SUBJECTS_DIR="${FS_SUBJECTS_DIR:-${HOME}/freesurfer-subjects-dir}"
ARCHIVE_PATH="${BASE}/archives/${SUB_DIR}_fmriprep-${FMRIPREP_VERSION}.tar.gz"
SHA_PATH="${ARCHIVE_PATH}.sha256"
CRN_BASE="https://openneuro.org/crn/datasets/ds003126/snapshots/1.4.0/files"

# Refuse to overwrite an already archived subject
if [[ -f "${ARCHIVE_PATH}" && -f "${SHA_PATH}" ]]; then
  echo "SKIP: ${SUB_DIR} already archived at ${ARCHIVE_PATH} with checksum."
  echo "Delete manually only after confirming local backup & QC verification."
  exit 0
fi

# Never mix with incomplete output for the same subject unless explicitly cleared
if [[ -f "${DERIV_DIR}/${SUB_DIR}.html" ]]; then
  echo "ERROR: ${DERIV_DIR}/${SUB_DIR}.html already exists without verified archive."
  echo "Inspect or package manually before rerunning."
  exit 1
fi

if [[ ! -f "${FS_LICENSE}" ]]; then
  echo "ERROR: FreeSurfer license not found at ${FS_LICENSE}"
  exit 1
fi

# Verify writable FreeSurfer SUBJECTS_DIR
mkdir -p "${FS_SUBJECTS_DIR}"
PROBE_FILE="$(mktemp "${FS_SUBJECTS_DIR}/.write_test.XXXXXX")"
rm -f "${PROBE_FILE}"
export SUBJECTS_DIR="${FS_SUBJECTS_DIR}"

mkdir -p "${BIDS_DIR}/${SUB_DIR}/ses-1/anat" \
         "${BIDS_DIR}/${SUB_DIR}/ses-2/func" \
         "${DERIV_DIR}" \
         "${WORK_DIR}" \
         "${BASE}/archives"

echo "=== Host resources before ${SUB_DIR} ==="
nproc 2>/dev/null || true
free -h 2>/dev/null || true
df -h "${HOME}"

fetch_file() {
  local rel="$1"
  local encoded="${rel//\//:}"
  local dest="${BIDS_DIR}/${rel}"
  local optional="${2:-false}"
  if [[ -s "${dest}" ]]; then
    echo "  [cached] ${rel}"
    return 0
  fi
  if curl -fSL --retry 3 --retry-delay 3 "${CRN_BASE}/${encoded}" -o "${dest}"; then
    echo "  [fetch]  ${rel}"
  elif [[ "${optional}" == "true" ]]; then
    rm -f "${dest}"
    echo "  [absent] ${rel} (known optional/missing event file)"
  else
    echo "ERROR: Required file failed to download: ${rel}"
    exit 1
  fi
}

echo "=== Ensuring root BIDS metadata (ds003126 v1.4.0) ==="
for f in dataset_description.json participants.tsv participants.json task-read_bold.json task-read_events.json README CHANGES; do
  fetch_file "${f}"
done

echo "=== Fetching ${SUB_DIR} BIDS files (CC0) ==="
fetch_file "${SUB_DIR}/ses-1/anat/${SUB_DIR}_ses-1_T1w.json"
fetch_file "${SUB_DIR}/ses-1/anat/${SUB_DIR}_ses-1_T1w.nii.gz"
for run in 01 02 03; do
  fetch_file "${SUB_DIR}/ses-2/func/${SUB_DIR}_ses-2_task-read_run-${run}_bold.json"
  fetch_file "${SUB_DIR}/ses-2/func/${SUB_DIR}_ses-2_task-read_run-${run}_bold.nii.gz"
  fetch_file "${SUB_DIR}/ses-2/func/${SUB_DIR}_ses-2_task-read_run-${run}_events.tsv" "true"
done

echo "=== Loading pinned fMRIPrep ${FMRIPREP_VERSION} ==="
if command -v ml >/dev/null 2>&1; then
  if ! ml "fmriprep/${FMRIPREP_VERSION}" 2>/dev/null; then
    echo "ERROR: fmriprep/${FMRIPREP_VERSION} unavailable. Refusing to switch versions mid-cohort."
    exit 1
  fi
fi
fmriprep --version

echo "=== Running fMRIPrep ${FMRIPREP_VERSION} for ${SUB_DIR} (exact pilot config) ==="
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

echo "=== Verifying HTML report & packaging archive ==="
test -s "${DERIV_DIR}/${SUB_DIR}.html"
tar -czf "${ARCHIVE_PATH}" -C "${DERIV_DIR}" "${SUB_DIR}" "${SUB_DIR}.html"
sha256sum "${ARCHIVE_PATH}" > "${SHA_PATH}"

echo "=== SUCCESS: ${SUB_DIR} ready for local download & checksum verification ==="
ls -lh "${ARCHIVE_PATH}"
cat "${SHA_PATH}"
echo "NEXT: Download ${ARCHIVE_PATH} and ${SHA_PATH} locally, verify sha256, run MRIQualityController, then delete Neurodesk work/archive to free quota."

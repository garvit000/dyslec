"""Antigravity CLI runner for Prompt 10C Brainlife pilot authorization, execution, and QC."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

_SRC_DIR = str(Path(__file__).resolve().parents[1] / "src")
if _SRC_DIR not in sys.path:
    sys.path.insert(0, _SRC_DIR)

from dyslec.preprocessing.prompt10c_mri import run_prompt10c_pilot_authorization_and_qc


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot-subject", default="sub-047EPKL011005")
    parser.add_argument("--project-id", default=None, help="Brainlife project ID (required when executing)")
    parser.add_argument("--confirm-external-upload", action="store_true")
    parser.add_argument("--confirm-job-submit", action="store_true")
    args = parser.parse_args()

    res = run_prompt10c_pilot_authorization_and_qc(
        pilot_subject=args.pilot_subject,
        brainlife_project_id=args.project_id,
        confirm_external_upload=args.confirm_external_upload,
        confirm_job_submit=args.confirm_job_submit,
    )
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()

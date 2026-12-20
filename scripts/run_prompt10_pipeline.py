"""Antigravity CLI runner for Prompt 10 Stage 1-6 verification and gated pilot execution."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

_SRC_DIR = str(Path(__file__).resolve().parents[1] / "src")
if _SRC_DIR not in sys.path:
    sys.path.insert(0, _SRC_DIR)

from dyslec.preprocessing.prompt10_mri import (
    acquire_ds003126_pilot_subset,
    run_prompt10_stage1_and_stage2_audit,
)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--acquire-pilot-subject",
        default=None,
        help="Optional single pilot subject ID (requires --confirm-pilot-download)",
    )
    parser.add_argument("--raw-dir", default="data/raw/ds003126")
    parser.add_argument("--manifest-dir", default="data/manifests")
    parser.add_argument("--confirm-pilot-download", action="store_true")
    args = parser.parse_args()

    audit = run_prompt10_stage1_and_stage2_audit()
    print(json.dumps(audit["stage2_live_metadata"], indent=2))

    if args.acquire_pilot_subject:
        res = acquire_ds003126_pilot_subset(
            subject_id=args.acquire_pilot_subject,
            raw_dir=args.raw_dir,
            manifest_dir=args.manifest_dir,
            confirm_download=args.confirm_pilot_download,
        )
        print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()

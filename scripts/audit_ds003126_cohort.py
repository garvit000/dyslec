"""Generate ds003126 participant-level and run-level eligibility manifests."""

from __future__ import annotations

import argparse

from dyslec.config import load_yaml_dict
from dyslec.preprocessing import build_ds003126_eligibility_manifests


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", default="configs/preprocessing/ds003126.yaml")
    parser.add_argument("--raw-bids-dir", default=None)
    parser.add_argument("--qc-output-dir", default=None)
    parser.add_argument("--participant-eligibility-path", default=None)
    parser.add_argument("--run-eligibility-path", default=None)
    args = parser.parse_args()

    cfg = load_yaml_dict(args.config)
    if args.raw_bids_dir:
        cfg["raw_bids_dir"] = args.raw_bids_dir
    if args.qc_output_dir:
        cfg["qc_output_dir"] = args.qc_output_dir
    if args.participant_eligibility_path:
        cfg["participant_eligibility_path"] = args.participant_eligibility_path
    if args.run_eligibility_path:
        cfg["run_eligibility_path"] = args.run_eligibility_path

    summary = build_ds003126_eligibility_manifests(cfg)
    print("=== ds003126 COHORT ELIGIBILITY SUMMARY ===")
    for k, v in summary.items():
        print(f"{k}: {v}")


if __name__ == "__main__":
    main()

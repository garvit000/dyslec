"""Generate ds003126 participant-level and run-level eligibility manifests."""

from dyslec.config import load_yaml_dict
from dyslec.preprocessing import build_ds003126_eligibility_manifests


def main() -> None:
    cfg = load_yaml_dict("configs/preprocessing/ds003126.yaml")
    summary = build_ds003126_eligibility_manifests(cfg)
    print("=== ds003126 COHORT ELIGIBILITY SUMMARY ===")
    for k, v in summary.items():
        print(f"{k}: {v}")


if __name__ == "__main__":
    main()

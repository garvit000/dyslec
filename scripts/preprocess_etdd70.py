"""Run ETDD70 eye-tracking preprocessing and quality control."""

from dyslec.config import load_yaml_dict
from dyslec.preprocessing import ETDD70Preprocessor


def main() -> None:
    cfg = load_yaml_dict("configs/preprocessing/etdd70.yaml")
    pre = ETDD70Preprocessor(cfg)
    summary = pre.run()
    print("=== ETDD70 PREPROCESSING SUMMARY ===")
    for k, v in summary.items():
        print(f"{k}: {v}")


if __name__ == "__main__":
    main()

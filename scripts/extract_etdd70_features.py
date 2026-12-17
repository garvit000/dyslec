"""Execute participant-level ETDD70 feature extraction and leakage audit."""

from dyslec.config import load_yaml_dict
from dyslec.features import ETDD70FeatureExtractor


def main() -> None:
    cfg = load_yaml_dict("configs/features/etdd70.yaml")
    extractor = ETDD70FeatureExtractor(cfg)
    summary = extractor.run()
    print("=== ETDD70 FEATURE EXTRACTION SUMMARY ===")
    for k, v in summary.items():
        print(f"{k}: {v}")


if __name__ == "__main__":
    main()

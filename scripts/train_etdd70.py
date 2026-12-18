"""Execute ETDD70 nested cross-validation training and evaluation (Prompt 7A)."""

from __future__ import annotations

import json

from dyslec.config import load_yaml_dict
from dyslec.experiments import ETDD70TrainingRunner


def main() -> None:
    cfg = load_yaml_dict("configs/training/etdd70_prompt7a.yaml")
    runner = ETDD70TrainingRunner(cfg)
    manifest = runner.run()
    print("=== ETDD70 PROMPT 7A TRAINING SUMMARY ===")
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()

"""Execute Prompt 8B ETDD70 advanced model evaluation, ablation, reduction & robustness."""

from __future__ import annotations

import json

from dyslec.config import load_yaml_dict
from dyslec.experiments.prompt8b import Prompt8BEvaluationRunner


def main() -> None:
    cfg = load_yaml_dict("configs/training/etdd70_prompt8b.yaml")
    runner = Prompt8BEvaluationRunner(cfg)
    manifest = runner.run()
    print("=== ETDD70 PROMPT 8B SUMMARY ===")
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()

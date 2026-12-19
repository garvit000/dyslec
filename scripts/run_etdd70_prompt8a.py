"""Execute Prompt 8A SHAP explainability, stability & participant-level permutation testing."""

from __future__ import annotations

import argparse
import json

from dyslec.config import load_yaml_dict
from dyslec.experiments.prompt8a import Prompt8AValidationRunner


def main() -> None:
    parser = argparse.ArgumentParser(description="Run Prompt 8A ETDD70 validation suite.")
    parser.add_argument(
        "--mode",
        choices=["shap_stability", "permutation_pilot", "permutation_n", "all"],
        default="shap_stability",
    )
    parser.add_argument("--n-perms", type=int, default=None)
    args = parser.parse_args()

    cfg = load_yaml_dict("configs/training/etdd70_prompt8a.yaml")
    runner = Prompt8AValidationRunner(cfg)
    result: dict = {}

    if args.mode in {"shap_stability", "all"}:
        result.update(runner.run_shap_and_stability())

    if args.mode == "permutation_pilot":
        n_target = int(cfg["label_permutation"]["pilot_permutations"])
        result["permutation_summary"] = runner.run_label_permutations(n_target)
    elif args.mode in {"permutation_n", "all"}:
        n_target = args.n_perms or int(cfg["label_permutation"]["pilot_permutations"])
        result["permutation_summary"] = runner.run_label_permutations(n_target)

    manifest = runner.write_manifest(result)
    print("=== ETDD70 PROMPT 8A SUMMARY ===")
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()

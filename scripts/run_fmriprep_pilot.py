"""Portable single-participant pilot script for ds003126 (sub-047EPKL011005)."""

from __future__ import annotations

import argparse
from pathlib import Path

from dyslec.config import load_environment_config, load_yaml_dict
from dyslec.preprocessing.fmriprep_runner import FMRIPrepSpec, PortableFMRIPrepBatchRunner
from dyslec.preprocessing.storage import StorageManager


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--env", default="configs/environments/hpc.yaml", help="Environment YAML")
    parser.add_argument("--runtime", choices=("docker", "apptainer"), default="apptainer")
    parser.add_argument("--execute", action="store_true", help="Actually invoke container (default: dry-run)")
    parser.add_argument("--fs-no-reconall", action="store_true", help="Skip FreeSurfer surface recon")
    args = parser.parse_args()

    env_cfg = load_environment_config(args.env)
    pilot_cfg = load_yaml_dict("configs/experiments/mri_pilot.yaml")
    subject_id = pilot_cfg["selected_participant"]

    spec = FMRIPrepSpec(
        runtime=args.runtime,
        bids_dir=Path(env_cfg.raw_data_dir) / "ds003126",
        derivatives_dir=Path(env_cfg.processed_data_dir) / "ds003126" / "fmriprep",
        work_dir=Path(env_cfg.temp_work_dir) / "fmriprep_pilot",
        nthreads=env_cfg.max_cpus,
        omp_nthreads=max(1, env_cfg.max_cpus // 2),
        mem_mb=int(env_cfg.max_ram_gb * 1000),
        fs_no_reconall=args.fs_no_reconall,
    )
    storage = StorageManager(
        protected_paths=[env_cfg.raw_data_dir, env_cfg.manifests_dir, env_cfg.processed_data_dir],
        allowed_temp_dirs=[env_cfg.temp_work_dir],
        min_free_reserve_gb=env_cfg.min_free_disk_gb,
    )
    runner = PortableFMRIPrepBatchRunner(spec=spec, storage_manager=storage)
    res = runner.run_batch([subject_id], dry_run=not args.execute)
    print(res)


if __name__ == "__main__":
    main()

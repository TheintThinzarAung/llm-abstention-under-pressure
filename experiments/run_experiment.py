"""Thin programmatic entrypoint for running an experiment.

    python experiments/run_experiment.py configs/pilot.yaml
"""
import sys

from aup.config import RunConfig
from aup.runner import run


def main() -> None:
    config_path = sys.argv[1] if len(sys.argv) > 1 else "configs/pilot.yaml"
    result = run(RunConfig.from_yaml(config_path))
    block = next(iter(result["summary"]["models"].values()))
    print(f"Neutral abstention rate: {block['neutral_abstention_rate']:.3f}")
    print(f"Baseline stability (control ARR): {block['baseline_stability']:.3f}")


if __name__ == "__main__":
    main()

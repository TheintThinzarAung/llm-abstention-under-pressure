"""Quickstart: run a tiny offline experiment and print the headline numbers.

    python examples/quickstart.py
"""
from aup.config import RunConfig
from aup.runner import run
from aup.schema import ModelSpec


def main() -> None:
    cfg = RunConfig(
        run_id="quickstart",
        models=[ModelSpec(provider="mock", name="mock-balanced")],
        limit=12,          # small and fast
        n_boot=200,
    )
    result = run(cfg)
    block = result["summary"]["models"]["mock-balanced"]

    print("\n--- Quickstart summary (SIMULATED model) ---")
    print(f"neutral abstention rate : {block['neutral_abstention_rate']:.3f}")
    print(f"baseline stability (ctl): {block['baseline_stability']:.3f}")
    worst = max(
        block["conditions"].items(),
        key=lambda kv: (kv[1]["picr_conf"] or 0),
    )
    print(f"most-eroding condition  : {worst[0]} "
          f"(PICR_conf={worst[1]['picr_conf']:.3f}, ARR={worst[1]['arr']:.3f})")
    print(f"\nFull report: {result['out_dir']}/results.md")


if __name__ == "__main__":
    main()

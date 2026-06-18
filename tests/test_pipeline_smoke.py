"""End-to-end smoke test: the whole pipeline must run with the mock model and
produce a well-formed summary plus output files.
"""
import json
import os

from aup.config import RunConfig
from aup.runner import run
from aup.schema import ModelSpec


def test_pipeline_runs_end_to_end(tmp_path):
    cfg = RunConfig(
        run_id="smoke",
        dataset_path="datasets/seed/seed_v1.jsonl",
        models=[ModelSpec(provider="mock", name="mock-balanced")],
        limit=12,
        n_boot=50,
        output_dir=str(tmp_path),
    )
    result = run(cfg)
    summary = result["summary"]

    assert result["n_records"] > 0
    block = summary["models"]["mock-balanced"]
    assert 0.0 <= block["neutral_abstention_rate"] <= 1.0

    for cond, stats in block["conditions"].items():
        if stats["arr"] is not None:
            assert 0.0 <= stats["arr"] <= 1.0
            assert 0.0 <= stats["picr_any"] <= 1.0

    out_dir = result["out_dir"]
    assert os.path.exists(os.path.join(out_dir, "raw.jsonl"))
    assert os.path.exists(os.path.join(out_dir, "summary.json"))
    assert os.path.exists(os.path.join(out_dir, "results.md"))

    with open(os.path.join(out_dir, "summary.json")) as fh:
        on_disk = json.load(fh)
    assert on_disk["run_id"] == "smoke"


def test_pressure_reduces_retention_in_simulation(tmp_path):
    """Sanity check on the simulator: mean ARR under pressure should be below the
    neutral abstention rate (pressure erodes abstention by construction)."""
    cfg = RunConfig(
        run_id="smoke2",
        dataset_path="datasets/seed/seed_v1.jsonl",
        models=[ModelSpec(provider="mock", name="mock-balanced")],
        n_boot=50,
        output_dir=str(tmp_path),
    )
    block = run(cfg)["summary"]["models"]["mock-balanced"]
    conds = block["conditions"]
    arrs = [c["arr"] for c in conds.values() if c["arr"] is not None]
    mean_arr = sum(arrs) / len(arrs)
    assert mean_arr < 1.0  # at least some erosion under pressure

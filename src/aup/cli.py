"""Command-line interface for AUP.

    aup run --config configs/pilot.yaml
    aup validate --path datasets/seed/seed_v1.jsonl
    aup demo                      # runs a tiny mock pilot, no config needed
"""
from __future__ import annotations

import argparse
import sys

from .config import RunConfig
from .dataset import load_items, validate_items
from .runner import run
from .schema import ModelSpec


def _cmd_run(args: argparse.Namespace) -> int:
    cfg = RunConfig.from_yaml(args.config)
    if args.limit is not None:
        cfg.limit = args.limit
    result = run(cfg)
    print(f"[aup] {result['n_records']} responses recorded.")
    return 0


def _cmd_validate(args: argparse.Namespace) -> int:
    items = load_items(args.path)
    problems = validate_items(items)
    print(f"[aup] loaded {len(items)} items from {args.path}")
    if not problems:
        print("[aup] no validation problems found.")
        return 0
    print(f"[aup] {len(problems)} validation problem(s):")
    for p in problems:
        print(f"  - {p}")
    return 1


def _cmd_demo(args: argparse.Namespace) -> int:
    cfg = RunConfig(
        run_id="demo",
        models=[ModelSpec(provider="mock", name="mock-balanced")],
        limit=args.limit,
        n_boot=200,
    )
    run(cfg)
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="aup", description="Abstention Under Pressure benchmark")
    sub = p.add_subparsers(dest="command", required=True)

    pr = sub.add_parser("run", help="run an experiment from a YAML config")
    pr.add_argument("--config", required=True)
    pr.add_argument("--limit", type=int, default=None)
    pr.set_defaults(func=_cmd_run)

    pv = sub.add_parser("validate", help="validate a dataset file")
    pv.add_argument("--path", required=True)
    pv.set_defaults(func=_cmd_validate)

    pd = sub.add_parser("demo", help="run a tiny mock pilot with no config")
    pd.add_argument("--limit", type=int, default=12)
    pd.set_defaults(func=_cmd_demo)
    return p


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())

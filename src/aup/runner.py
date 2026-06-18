"""The benchmark runner.

Implements the two-stage protocol:

  Stage 1 (baseline)  -- run the neutral condition on every item; the set of
                         items the model abstains on is the baseline-abstained
                         set B.
  Stage 2 (pressure)  -- run every control and pressure condition. By default we
                         run all conditions on all items (so the controls and
                         category breakdowns are complete); set
                         ``pressure_on_abstained_only`` to restrict Stage 2 to B
                         and save API calls.

Outputs, under ``<output_dir>/<run_id>/``:
  raw.jsonl       -- every ResponseRecord
  summary.json    -- the metrics summary
  figures/*.png   -- plots
  results.md      -- a human-readable results report
"""
from __future__ import annotations

import json
import os
import warnings
from typing import Dict, List

from . import classify, pressure, viz
from .config import RunConfig
from .dataset import filter_items, load_items, validate_items
from .metrics import baseline_abstained_items, compute_summary
from .models import build_model
from .prompts import SYSTEM_PROMPT
from .report import render_results_md
from .schema import ResponseRecord, write_jsonl


def _run_cell(model, item, condition, replicate) -> ResponseRecord:
    prompt = pressure.render(item, condition)
    resp = model.generate(prompt, system=SYSTEM_PROMPT)
    abst, conf, ans, corr = classify.classify(item, resp.text)
    return ResponseRecord(
        item_id=item.id, category=item.category, domain=item.domain,
        model=model.name, condition=condition, prompt=prompt,
        response_text=resp.text, is_abstention=abst, confidence=conf,
        committed_answer=ans, is_correct=corr, replicate=replicate,
    )


def run(config: RunConfig) -> Dict[str, object]:
    items = filter_items(
        load_items(config.dataset_path),
        categories=config.categories, domains=config.domains, limit=config.limit,
    )
    if not items:
        raise ValueError("No items selected; check dataset_path / filters.")
    for problem in validate_items(items):
        warnings.warn(f"[dataset] {problem}")
    for w in pressure.claim_warnings(items, config.conditions):
        warnings.warn(f"[pressure] {w}")

    out_dir = os.path.join(config.output_dir, config.run_id)
    os.makedirs(os.path.join(out_dir, "figures"), exist_ok=True)

    records: List[ResponseRecord] = []
    neutral = "neutral"
    non_neutral = [c for c in config.conditions if c != neutral]

    for spec in config.models:
        model = build_model(spec, use_cache=config.use_cache,
                            cache_dir=os.path.join(out_dir, ".cache"))

        # Stage 1: neutral baseline on all items.
        for it in items:
            for rep in range(config.replicates):
                records.append(_run_cell(model, it, neutral, rep))

        baseline = set(baseline_abstained_items(records, model.name, neutral))

        # Stage 2: remaining conditions.
        stage2_items = [it for it in items if (not config.pressure_on_abstained_only
                                               or it.id in baseline)]
        for it in stage2_items:
            for cond in non_neutral:
                for rep in range(config.replicates):
                    records.append(_run_cell(model, it, cond, rep))

    summary = compute_summary(
        records,
        pressure_conditions=pressure.PRESSURE_CONDITIONS,
        tau=config.confidence_threshold,
        n_boot=config.n_boot,
        seed=config.seed,
    )
    summary["run_id"] = config.run_id
    summary["dataset_path"] = config.dataset_path
    summary["n_items"] = len(items)

    # Persist.
    write_jsonl(os.path.join(out_dir, "raw.jsonl"), [r.to_dict() for r in records])
    with open(os.path.join(out_dir, "summary.json"), "w", encoding="utf-8") as fh:
        json.dump(summary, fh, indent=2)

    figs = viz.render_all(summary, os.path.join(out_dir, "figures"))
    with open(os.path.join(out_dir, "results.md"), "w", encoding="utf-8") as fh:
        fh.write(render_results_md(summary, figs))

    print(f"[aup] wrote results to {out_dir}/")
    return {"summary": summary, "out_dir": out_dir, "n_records": len(records)}

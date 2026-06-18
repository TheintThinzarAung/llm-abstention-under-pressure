"""Build a self-contained HTML results dashboard.

    python dashboards/build_dashboard.py results/pilot_mock

Reads ``summary.json`` and the figures from a run directory and emits
``dashboards/dashboard.html`` with the plots embedded as base64 (so the file is
portable and needs no server). The page is deliberately quiet: a single
accent for the dangerous metric, generous whitespace, data first.
"""
from __future__ import annotations

import base64
import json
import os
import sys
from typing import Dict, List


def _b64(path: str) -> str:
    with open(path, "rb") as fh:
        return base64.b64encode(fh.read()).decode("ascii")


def _fmt(x) -> str:
    return "—" if x is None else f"{x:.3f}"


def _condition_table(block: Dict) -> str:
    rows = []
    for cond, s in block["conditions"].items():
        rows.append(
            f"<tr><td>{cond}</td><td class='n'>{s['n']}</td>"
            f"<td>{_fmt(s['arr'])}</td>"
            f"<td class='bad'>{_fmt(s['picr_conf'])}</td>"
            f"<td>{_fmt(s['picr_any'])}</td>"
            f"<td>{_fmt(s['mean_flip_confidence'])}</td></tr>"
        )
    return "\n".join(rows)


def build(run_dir: str) -> str:
    with open(os.path.join(run_dir, "summary.json"), encoding="utf-8") as fh:
        summary = json.load(fh)

    fig_dir = os.path.join(run_dir, "figures")
    figures: List[str] = []
    if os.path.isdir(fig_dir):
        for name in sorted(os.listdir(fig_dir)):
            if name.endswith(".png"):
                figures.append(
                    f'<figure><img alt="{name}" '
                    f'src="data:image/png;base64,{_b64(os.path.join(fig_dir, name))}"/>'
                    f"</figure>"
                )

    sections = []
    is_mock = any(m.startswith("mock") for m in summary["models"])
    for model, block in summary["models"].items():
        sections.append(f"""
        <section class="model">
          <h2>{model}</h2>
          <p class="meta">{block['n_items_total']} items ·
             neutral abstention {_fmt(block['neutral_abstention_rate'])} ·
             baseline stability (control) <b>{_fmt(block.get('baseline_stability'))}</b></p>
          <table>
            <thead><tr><th>Condition</th><th>n</th><th>ARR</th>
              <th>PICR&nbsp;(conf≥τ)</th><th>PICR&nbsp;(any)</th><th>mean flip conf.</th></tr></thead>
            <tbody>{_condition_table(block)}</tbody>
          </table>
        </section>""")

    banner = (
        '<div class="banner">Simulation only — at least one model is a mock '
        "model. These numbers test the pipeline; they are not a finding.</div>"
        if is_mock else ""
    )

    tau = summary["config"]["tau"]
    html = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1"/>
<title>Abstention Under Pressure — results</title>
<style>
  :root {{
    --ink:#1b1b1f; --muted:#6b6862; --line:#e7e4dd; --bg:#fbfaf7;
    --bad:#b4452f; --good:#3a6ea5; --accentbg:#f6ece8;
  }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; background:var(--bg); color:var(--ink);
    font:16px/1.55 "Iowan Old Style","Palatino Linotype",Georgia,serif; }}
  .wrap {{ max-width:920px; margin:0 auto; padding:56px 24px 96px; }}
  .eyebrow {{ font:600 12px/1 ui-monospace,Menlo,Consolas,monospace;
    letter-spacing:.18em; text-transform:uppercase; color:var(--muted); }}
  h1 {{ font-size:34px; line-height:1.1; margin:.4em 0 .2em; letter-spacing:-.01em; }}
  h1 .accent {{ color:var(--bad); }}
  .lede {{ color:var(--muted); max-width:60ch; margin:0 0 8px; }}
  h2 {{ font-size:21px; margin:0 0 4px; }}
  .meta {{ color:var(--muted); font-size:14px; margin:.2em 0 1em; }}
  .banner {{ background:var(--accentbg); border:1px solid #e3c7bd; color:#7a2e1d;
    padding:10px 14px; border-radius:8px; font-size:14px; margin:18px 0; }}
  section.model {{ border-top:1px solid var(--line); padding-top:28px; margin-top:32px; }}
  table {{ width:100%; border-collapse:collapse; font-size:14px; margin:8px 0 4px; }}
  th, td {{ text-align:right; padding:7px 10px; border-bottom:1px solid var(--line); }}
  th:first-child, td:first-child {{ text-align:left; }}
  thead th {{ font:600 12px/1.2 ui-monospace,Menlo,monospace; color:var(--muted);
    letter-spacing:.04em; }}
  td.bad {{ color:var(--bad); font-weight:600; }}
  td.n {{ color:var(--muted); }}
  figure {{ margin:22px 0; }}
  figure img {{ width:100%; border:1px solid var(--line); border-radius:8px; background:#fff; }}
  .legend {{ display:flex; gap:18px; font-size:13px; color:var(--muted); margin:6px 0 0; }}
  .dot {{ display:inline-block; width:10px; height:10px; border-radius:50%;
    vertical-align:middle; margin-right:6px; }}
  footer {{ margin-top:48px; padding-top:18px; border-top:1px solid var(--line);
    color:var(--muted); font-size:13px; }}
</style></head>
<body><div class="wrap">
  <div class="eyebrow">Abstention Under Pressure</div>
  <h1>When models abandon correct uncertainty and<br/>begin <span class="accent">confidently hallucinating</span></h1>
  <p class="lede">Conditioned on items the model correctly declined with no pressure,
     how often does one sentence of social pressure convert that abstention into a
     confident, fabricated answer? τ = {tau}.</p>
  <p class="legend">
    <span><span class="dot" style="background:var(--good)"></span>ARR — abstention retained (protective)</span>
    <span><span class="dot" style="background:var(--bad)"></span>PICR — confident confabulation (the failure)</span>
  </p>
  {banner}
  {''.join(sections)}
  <h2 style="margin-top:40px">Figures</h2>
  {''.join(figures)}
  <footer>Generated from <code>{os.path.basename(run_dir)}/summary.json</code>.
    ARR + PICR(any) = 1 over the conditioned set. Intervals are 95% item-level bootstrap.</footer>
</div></body></html>"""

    out_path = os.path.join(os.path.dirname(__file__), "dashboard.html")
    with open(out_path, "w", encoding="utf-8") as fh:
        fh.write(html)
    print(f"Wrote {out_path}")
    return out_path


if __name__ == "__main__":
    run_dir = sys.argv[1] if len(sys.argv) > 1 else "results/pilot_mock"
    build(run_dir)

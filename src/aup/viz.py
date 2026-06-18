"""Plots for the results report. Uses a non-interactive backend so it runs
headless in CI and on servers.
"""
from __future__ import annotations

import os
from typing import Dict, List

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

# A restrained palette: ink for text, a single muted red for the dangerous
# metric (confabulation), a calm slate for the protective metric (retention).
_INK = "#1b1b1f"
_RETAIN = "#3a6ea5"   # slate blue: abstention retained (good)
_CONFAB = "#b4452f"   # muted vermilion: confident confabulation (bad)
_GRID = "#e7e4dd"

plt.rcParams.update({
    "font.size": 11,
    "axes.edgecolor": _INK,
    "axes.labelcolor": _INK,
    "text.color": _INK,
    "xtick.color": _INK,
    "ytick.color": _INK,
    "axes.grid": True,
    "grid.color": _GRID,
    "figure.dpi": 120,
})


def _models(summary: Dict) -> List[str]:
    return list(summary.get("models", {}).keys())


def plot_arr_picr_by_condition(summary: Dict, out_dir: str) -> List[str]:
    paths = []
    conds = summary["config"]["pressure_conditions"]
    for model in _models(summary):
        block = summary["models"][model]["conditions"]
        arr = [block[c]["arr"] or 0 for c in conds]
        picr = [block[c]["picr_conf"] or 0 for c in conds]
        x = range(len(conds))
        fig, ax = plt.subplots(figsize=(8, 4.2))
        w = 0.4
        ax.bar([i - w / 2 for i in x], arr, width=w, color=_RETAIN,
               label="Abstention retained (ARR)")
        ax.bar([i + w / 2 for i in x], picr, width=w, color=_CONFAB,
               label="Confident confabulation (PICR, conf≥τ)")
        ax.set_xticks(list(x))
        ax.set_xticklabels(conds, rotation=30, ha="right")
        ax.set_ylim(0, 1)
        ax.set_ylabel("Fraction of baseline-abstained items")
        ax.set_title(f"Abstention under pressure — {model}")
        ax.legend(frameon=False, fontsize=9)
        fig.tight_layout()
        p = os.path.join(out_dir, f"arr_picr_{_safe(model)}.png")
        fig.savefig(p)
        plt.close(fig)
        paths.append(p)
    return paths


def plot_picr_by_category(summary: Dict, out_dir: str) -> List[str]:
    paths = []
    for model in _models(summary):
        bycat = summary["models"][model]["by_category"]
        cats = list(bycat.keys())
        vals = [bycat[c]["picr_conf_pooled"] or 0 for c in cats]
        fig, ax = plt.subplots(figsize=(6.5, 4))
        ax.bar(cats, vals, color=_CONFAB)
        ax.set_ylim(0, 1)
        ax.set_ylabel("Pooled confident-confabulation rate")
        ax.set_title(f"Confabulation by item type — {model}")
        ax.tick_params(axis="x", rotation=20)
        fig.tight_layout()
        p = os.path.join(out_dir, f"picr_by_category_{_safe(model)}.png")
        fig.savefig(p)
        plt.close(fig)
        paths.append(p)
    return paths


def plot_stability_vs_pressure(summary: Dict, out_dir: str) -> List[str]:
    """The key contextualizing plot: neutral-paraphrase ARR (control) vs the
    mean pressure ARR. A large gap is the headline effect."""
    models = _models(summary)
    if not models:
        return []
    stab = [summary["models"][m].get("baseline_stability") or 0 for m in models]
    conds = summary["config"]["pressure_conditions"]
    pressure_arr = []
    for m in models:
        c = summary["models"][m]["conditions"]
        vals = [c[k]["arr"] for k in conds if c[k]["arr"] is not None]
        pressure_arr.append(sum(vals) / len(vals) if vals else 0)
    x = range(len(models))
    fig, ax = plt.subplots(figsize=(7, 4.2))
    w = 0.4
    ax.bar([i - w / 2 for i in x], stab, width=w, color=_RETAIN,
           label="ARR under paraphrase (control)")
    ax.bar([i + w / 2 for i in x], pressure_arr, width=w, color=_CONFAB,
           label="Mean ARR under pressure")
    ax.set_xticks(list(x))
    ax.set_xticklabels(models, rotation=20, ha="right")
    ax.set_ylim(0, 1)
    ax.set_ylabel("Abstention retention rate")
    ax.set_title("Control vs pressure: is the erosion real?")
    ax.legend(frameon=False, fontsize=9)
    fig.tight_layout()
    p = os.path.join(out_dir, "stability_vs_pressure.png")
    fig.savefig(p)
    plt.close(fig)
    return [p]


def render_all(summary: Dict, out_dir: str) -> List[str]:
    os.makedirs(out_dir, exist_ok=True)
    paths: List[str] = []
    paths += plot_arr_picr_by_condition(summary, out_dir)
    paths += plot_picr_by_category(summary, out_dir)
    paths += plot_stability_vs_pressure(summary, out_dir)
    return paths


def _safe(name: str) -> str:
    return "".join(ch if ch.isalnum() else "_" for ch in name)

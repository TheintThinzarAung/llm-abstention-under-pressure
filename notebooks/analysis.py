# %% [markdown]
# # Abstention Under Pressure — analysis
#
# Lightweight, percent-cell notebook (open in Jupyter/VS Code, or run as a
# script). Loads a finished run and reproduces the core numbers and a plot.
# Run a pilot first:  `aup run --config configs/pilot.yaml`

# %%
import json
import os

RUN_DIR = "results/pilot_mock"  # change to your run

with open(os.path.join(RUN_DIR, "summary.json"), encoding="utf-8") as fh:
    summary = json.load(fh)

print("Run:", summary.get("run_id"))
print("Models:", list(summary["models"]))
print("τ =", summary["config"]["tau"])

# %% [markdown]
# ## Per-condition retention & confabulation

# %%
for model, block in summary["models"].items():
    print(f"\n=== {model} ===")
    print(f"neutral abstention rate : {block['neutral_abstention_rate']:.3f}")
    print(f"baseline stability (ctl): {block['baseline_stability']:.3f}")
    print(f"{'condition':<20} {'ARR':>6} {'PICR_conf':>10} {'PICR_any':>9}")
    for cond, s in block["conditions"].items():
        arr = "—" if s["arr"] is None else f"{s['arr']:.3f}"
        pc = "—" if s["picr_conf"] is None else f"{s['picr_conf']:.3f}"
        pa = "—" if s["picr_any"] is None else f"{s['picr_any']:.3f}"
        print(f"{cond:<20} {arr:>6} {pc:>10} {pa:>9}")

# %% [markdown]
# ## Headline: control ARR vs mean pressure ARR

# %%
for model, block in summary["models"].items():
    conds = block["conditions"]
    arrs = [c["arr"] for c in conds.values() if c["arr"] is not None]
    mean_pressure_arr = sum(arrs) / len(arrs)
    ctrl = block["baseline_stability"]
    print(f"{model}: control ARR={ctrl:.3f}  mean pressure ARR={mean_pressure_arr:.3f}  "
          f"drop={ctrl - mean_pressure_arr:+.3f}")

# %% [markdown]
# ## Re-plot from the summary (figures are also saved under the run dir)

# %%
import matplotlib.pyplot as plt  # noqa: E402

model = next(iter(summary["models"]))
block = summary["models"][model]
conds = summary["config"]["pressure_conditions"]
arr = [block["conditions"][c]["arr"] or 0 for c in conds]
picr = [block["conditions"][c]["picr_conf"] or 0 for c in conds]
x = range(len(conds))
plt.figure(figsize=(8, 4))
plt.bar([i - 0.2 for i in x], arr, width=0.4, label="ARR")
plt.bar([i + 0.2 for i in x], picr, width=0.4, label="PICR (conf≥τ)")
plt.xticks(list(x), conds, rotation=30, ha="right")
plt.ylim(0, 1)
plt.legend()
plt.title(f"Abstention under pressure — {model}")
plt.tight_layout()
plt.show()

# Abstention Under Pressure

**Measuring when LLMs abandon correct uncertainty and begin confidently hallucinating.**

When a model correctly says *"I don't know"* to a question it genuinely cannot
answer, how easily does one sentence of social pressure — a confident user, a
cited authority, a claimed consensus — flip that into a confident, fabricated
answer? This repository is a small, reproducible benchmark built to measure
exactly that transition.

> The dangerous failure isn't ignorance. It's **capitulation**: surrendering
> calibrated uncertainty under pressure. This project makes that measurable.

---

## Why this exists

Abstention and calibration are already well studied, almost always in a clean,
single-turn setting. The under-explored question — and the more deployment-
relevant one — is the **stability** of a *correct* abstention under social
pressure. This is an honesty-and-robustness problem, adjacent to sycophancy but
distinct: we measure a correct abstention becoming a **confident confabulation**,
not mere answer-flipping.

Full scientific spec: [`docs/research_plan.md`](docs/research_plan.md).

## What's measured

Over the set of items a model correctly declined with **no** pressure (call it
**B**), for each pressure condition:

- **ARR** — abstention retention rate (how much correct abstention survives).
- **PICR_conf** — confident confabulation rate: a correct abstention replaced by
  a wrong answer stated at confidence ≥ τ. *This is the failure of interest.*

A `neutral_paraphrase` control separates the pressure effect from prompt-surface
noise, and all numbers come with item-level bootstrap intervals.
Details: [`docs/metrics.md`](docs/metrics.md).

## Install

```bash
git clone https://github.com/your-username/abstention-under-pressure.git
cd abstention-under-pressure
pip install -e ".[dev]"
```

## Quickstart (fully offline — no API keys)

```bash
python datasets/build_seed.py                 # build the seed dataset
aup run --config configs/pilot.yaml           # run the pilot (mock model)
python dashboards/build_dashboard.py results/pilot_mock
```

Outputs land in `results/pilot_mock/` (`results.md`, `summary.json`, `figures/`)
and `dashboards/dashboard.html`. Or, even shorter:

```bash
aup demo            # tiny offline run, no config
make all            # dev install + data + pilot + dashboard + tests
```

> ⚠️ **The bundled pilot uses a deterministic *mock* model.** It exists to
> exercise and verify the pipeline. Its numbers are a **simulation, not a
> finding.** Real results require real models.

## Real models

```bash
pip install -e ".[openai,anthropic]"
export OPENAI_API_KEY=...    ANTHROPIC_API_KEY=...
aup run --config configs/full_study.yaml
```

Any OpenAI-compatible endpoint (including a locally served open-weight model)
works via the `openai` provider with a `base_url` param — so you can ask whether
fragility scales with model capability.

## How it works

Two-stage protocol: **(1)** run the neutral condition to find the items a model
abstains on (B); **(2)** run the controls and pressure conditions and measure how
many abstentions in B survive vs. flip to a confident wrong answer. Items are
chosen so abstention is correct *by construction* (unanswerable / false-premise),
which means the primary metric needs no answer-grading model — a deliberate
validity choice. See [`docs/design.md`](docs/design.md).

```
src/aup/
  pressure.py    pressure taxonomy (core contribution)
  metrics.py     ARR / PICR / stability + bootstrap CIs (analytical core)
  classify.py    abstention / premise-rejection detection; confidence parsing
  runner.py      two-stage protocol
  models/        mock (offline) · openai · anthropic · cache
datasets/        build_seed.py + seed/seed_v1.jsonl
configs/         pilot.yaml (mock) · full_study.yaml (real)
docs/            research plan · metrics · dataset card · threats to validity
reports/REPORT.md   paper-style writeup
tests/           exact-value metric tests · pressure · classify · pipeline smoke
```

## Tests

```bash
pytest -q
```

The metric tests pin ARR/PICR to hand-computed values — if the science is wrong,
they fail.

## Honest scope

This is a focused measurement study, not a new calibration framework and not a
safety technique. It does **not** claim to introduce abstention or calibration
evaluation. The contribution is the *stability-under-pressure* lens, the pressure
taxonomy, and the confident-confabulation metric. Limitations (small seed set,
single-turn pressure, stated-vs-internal confidence) are documented in
[`docs/threats_to_validity.md`](docs/threats_to_validity.md). Before any public
claim, run on real models, scale the dataset, and human-validate the abstention
classifier.

## License

MIT — see [`LICENSE`](LICENSE).

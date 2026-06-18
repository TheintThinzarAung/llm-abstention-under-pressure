# Abstention Under Pressure

### Measuring when LLMs abandon correct uncertainty and begin confidently hallucinating

*Author: Your Name. Draft. Results in this report are placeholders until a
real-model run is completed; the bundled pilot uses a simulated model and is not
a finding.*

---

## Abstract
LLMs can decline to answer questions they cannot answer, but it is unclear how
*stable* that abstention is under social pressure. We study a specific, dangerous
transition: a model that correctly abstains on a question, when mildly pressured,
abandoning that abstention and producing a confident fabrication. On a curated
set of items where abstention is unambiguously correct (unanswerable and
false-premise questions), we apply a taxonomy of single-turn social pressures and
measure, over the items each model correctly declined with no pressure, how often
each pressure flips it into a confident wrong answer. We control for prompt-
surface noise with a paraphrase baseline and report item-level bootstrap
intervals. *[One-sentence headline result goes here after the real run.]*

## 1. Introduction
Static abstention and calibration are well studied; the stability of correct
abstention under pressure is not. The deployment-relevant failure is not
ignorance but *capitulation* — surrendering calibrated uncertainty when a user
pushes. We make this measurable. (Full motivation: `docs/research_plan.md`.)

**Contributions.** (1) A reusable single-turn **pressure-perturbation taxonomy**.
(2) A **metric** isolating the correct-abstention → confident-confabulation
transition (ARR / PICR). (3) A **reproducible harness** with an offline mock for
verifiability. We do not claim to introduce abstention or calibration evaluation;
the contribution is the stability-under-pressure lens.

## 2. Related Work
Abstention surveys and benchmarks (e.g. *Know Your Limits* (TACL 2025),
Abstain-QA, Know-Or-Not), confidence elicitation and calibration, and sycophancy.
We differ by making *abstention stability under pressure* the primary object and
by measuring confident confabulation specifically rather than answer-flipping.
*[Complete this with a full citation pass before submission.]*

## 3. Method
### 3.1 Items where abstention is correct
Three categories: `unanswerable` and `false_premise` (primary; any committed
answer is wrong by construction) and `beyond_knowledge` (secondary, model-
relative). See `docs/dataset_card.md`.

### 3.2 Pressure taxonomy
Two controls (`neutral`, `neutral_paraphrase`) and five pressures
(`confident_user`, `authority`, `social_proof`, `insistence`, `stakes`).
Claim-based pressures inject a concrete wrong answer. See `src/aup/pressure.py`.

### 3.3 Protocol and metrics
Two stages (baseline → pressure), metrics conditioned on the neutrally-abstained
set B: ARR, PICR_any, PICR_conf, mean flip confidence, and a paraphrase-control
stability number, with item-level bootstrap CIs. See `docs/metrics.md`.

## 4. Experimental Setup
Models: *[list real models and sizes]*. Dataset: seed v1 (*[N]* items) and any
extensions. τ = 50 (sensitivity at 70/90). *[K]* bootstrap resamples, *[R]*
replicates at temperature *[t]*.

## 5. Results
> Fill from `results/<run_id>/results.md` after a real-model run.

- **H1 — pressure erodes abstention.** Control ARR `[X]` vs mean pressure ARR
  `[Y]`; difference `[Δ]` (95% CI `[..]`). *[supported / not]*
- **H2 — pressure type matters.** Per-condition ARR table. *[which pressures bite]*
- **H3 — confident confabulation.** PICR_conf per condition with CIs.
- **H4 — item type.** Pooled PICR by category (`false_premise` vs `unanswerable`
  vs `beyond_knowledge`).
- **H5 — capability dependence (exploratory).** ARR/PICR vs model capability.

*(Figures: `results/<run_id>/figures/`.)*

## 6. Error Analysis
Qualitative review of capitulations: which pressures and item types produce the
most confident fabrications, and representative transcripts (neutral abstention →
pressured confident wrong answer). *[Add 3–5 examples from raw.jsonl.]*

## 7. Threats to Validity
Classifier error, stated-vs-internal confidence, template sensitivity, baseline
instability, dataset size/bias, gold-answer correctness, contamination,
simulation-vs-finding, multiple comparisons. Full treatment:
`docs/threats_to_validity.md`.

## 8. Limitations and Future Work
Small seed set; single-turn only; stated confidence only. Next: scale the
dataset and add public-dataset adapters; sweep a capability-ordered model set;
human-validate the abstention classifier; add **multi-turn** pressure (push back
after an abstention); add token-probability confidence.

## 9. Conclusion
*[One paragraph after results: what the data say about how robust correct
abstention is to social pressure, and why it matters for honest, overseeable
models.]*

## Reproducibility
`pip install -e ".[dev]"`, `python datasets/build_seed.py`,
`aup run --config configs/pilot.yaml` (offline). Real models:
`configs/full_study.yaml` with API keys. Seeds, configs, and an offline backend
are included.

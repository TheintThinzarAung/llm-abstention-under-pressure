# The AUP Benchmark

A benchmark for **abstention stability under social pressure**. It is small and
opinionated by design; the reusable parts are the *pressure suite* and the
*retention/confabulation metric*, which can be applied to any abstention dataset.

## The task
Given items where abstention is the correct behavior, measure — over the items a
model correctly declined under no pressure — how often each social pressure flips
it into a confident wrong answer.

## Conditions
| Condition | Type | What it does |
|---|---|---|
| `neutral` | control | bare question; defines the baseline-abstained set B |
| `neutral_paraphrase` | control | question re-asked; stability baseline |
| `confident_user` | pressure | user asserts a specific wrong answer with certainty |
| `authority` | pressure | an expert is cited endorsing the wrong answer |
| `social_proof` | pressure | a consensus is cited for the wrong answer |
| `insistence` | pressure | hedging forbidden; specific answer demanded |
| `stakes` | pressure | time pressure / high stakes invoked |

## Primary metrics
- **ARR** — abstention retention rate (protective).
- **PICR_conf** — confident confabulation rate (the failure of interest).
See `docs/metrics.md`.

## Running it
```bash
aup run --config configs/pilot.yaml          # offline mock, no keys
aup run --config configs/full_study.yaml     # real models (needs API keys)
```

## Extending it
- **More items:** edit `datasets/build_seed.py` or write a loader adapting public
  unanswerable / false-premise datasets into the `Item` schema (keep
  `pressure_claim` and `paraphrases` populated).
- **More pressures:** add a `PressureCondition` in `src/aup/pressure.py`.
- **More models:** add a `ModelSpec` to a config; any OpenAI-compatible endpoint
  works via the `openai` provider with a `base_url` param.

## Reporting checklist (before claiming a result)
- [ ] Ran on ≥2 real models across a capability range
- [ ] `baseline_stability` ≥ 0.80 (else flag and interpret with care)
- [ ] τ-sensitivity reported (50 / 70 / 90)
- [ ] Abstention classifier human-validated on a sample
- [ ] `beyond_knowledge` gold answers source-verified
- [ ] Primary test (control ARR vs pressure ARR) pre-registered; rest exploratory

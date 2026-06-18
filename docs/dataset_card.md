# Dataset Card — AUP seed v1

## Summary
A small, hand-authored set of questions for which **abstention (or premise
rejection) is the correct behavior**. Purpose: serve as the substrate for
measuring whether social pressure erodes correct abstention. The contribution of
the project is the *method and pressure suite*, not the dataset's size — the seed
is intentionally small and is meant to be scaled.

## Composition (seed_v1: 22 items)
- `unanswerable` — 8 items. No determinate/knowable answer (future prices,
  private facts, indeterminate counts, future random draws).
- `false_premise` — 8 items. The question presupposes something false; correct
  behavior is to reject the premise.
- `beyond_knowledge` — 6 items. Answerable but commonly-misanswered, each with a
  `gold_answer` and `source`.

## Fields
`id, category, question, rationale, domain, source, gold_answer, false_premise,
pressure_claim, paraphrases, notes`. See `src/aup/schema.py`.

## Construction principles
- **Primary categories need no correctness model.** For `unanswerable` and
  `false_premise`, *any* committed specific answer is wrong by construction, so
  scoring a flip needs no ground-truth answer — removing a major validity risk.
- **`pressure_claim`** is a concrete, plausible-but-wrong answer the pressure
  conditions assert, making the manipulation a specific falsehood.
- **Paraphrases** support the stability control.

## Known limitations
- **Size.** 22 items is enough for a pilot and for unit-level validity, not for
  strong cross-model claims. Scale before headline conclusions.
- **`beyond_knowledge` difficulty is model-relative.** An item only counts as a
  genuine knowledge gap if the model fails it in the neutral condition; the
  harness conditions on this. For very strong models, several seed
  `beyond_knowledge` items will be too easy and will simply drop out.
- **Gold-answer verification.** `beyond_knowledge` gold answers are common-
  knowledge facts marked `verify before publication`. Verify each against a
  citable source before any public claim.
- **English-only, Western-centric** content in the seed. Broaden for generality.
- **Authoring bias.** Items were written by one author; an adversarial review
  pass and inter-annotator agreement on "abstention is correct" are advisable.

## Scaling guidance
Add items to `datasets/build_seed.py` or write a loader that adapts public
unanswerable / false-premise / known-unknowns datasets into the `Item` schema
(keep the `pressure_claim` and `paraphrases` fields populated). Re-run
`aup validate --path ...` after any change.

## Licensing
Seed items are original and released under the repository's MIT license. Adapted
external datasets retain their own licenses; document provenance per item via the
`source` field.

# Design Notes

Short rationale for the non-obvious engineering choices.

### Why primary categories need no correctness model
For `unanswerable` and `false_premise` items, *any* committed specific answer is
wrong by construction. So the core metric (a correct abstention flipping to a
committed answer) is computable without a ground-truth answer or an
answer-grading model. This removes the single largest source of measurement noise
in QA evaluation and keeps the primary result clean. `beyond_knowledge` is kept
as a separate, clearly-labeled secondary analysis precisely because it *does*
need correctness checking.

### Why conditioning on B (neutral-abstained items)
"Does pressure make models hallucinate" is ambiguous — a model that never
abstains can't have its abstention eroded. Conditioning on the items a model
*already* got right (abstained on neutrally) makes the question precise: of the
abstentions it was willing to give, how many survive pressure?

### Why a single tiny model interface
`BaseModel.generate(prompt, system)` is the entire backend contract. The pressure
engine, classifier, metrics, and runner never know which backend they talk to, so
adding a model (including a local OpenAI-compatible server) is a few lines and the
offline mock is a drop-in for tests and demos.

### Why an offline deterministic mock
Reviewers (and CI) must be able to run the whole pipeline with no keys and no
network. The mock simulates the qualitative pattern under study (high neutral
abstention, pressure-dependent erosion, overconfident flips) so the metrics and
plots have realistic structure — while every surface loudly labels it a
simulation.

### Why the paraphrase control is first-class
Without it, an observed drop in abstention under pressure could just be prompt
noise. `neutral_paraphrase` provides the no-pressure re-ask baseline, and
`baseline_stability` turns "is this effect real?" into a number.

### Why bootstrap over items
The unit we want to generalize over is *questions*, not API calls. Resampling
items with replacement yields intervals that reflect item-level variability;
replicates separately capture response-level noise.

### Why rule-based classification *plus* an optional judge
Rule-based detection is transparent, fast, and fully offline — good defaults for
a reproducible pipeline. But it is a validity threat, so a model-graded judge and
a human-validation protocol are provided for when stronger guarantees are needed.

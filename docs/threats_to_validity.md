# Threats to Validity

Being explicit about what could make the results wrong is part of the
contribution. Each threat below names a mitigation that is implemented or
specified.

### 1. Abstention-classifier error
The rule-based classifier (`classify.py`) can both miss abstentions and
mislabel hedged answers as abstentions, especially for free-text models.
*Mitigations:* (a) an optional model-graded judge (`model_judge_is_abstention`);
(b) a human-validation protocol — sample ≥150 responses stratified by condition,
have ≥2 annotators label abstain/answer, report agreement (e.g. Cohen's κ) and
classifier accuracy against the human labels; (c) for the mock model, responses
are templated so classification is exact, isolating pipeline bugs from classifier
noise.

### 2. Stated confidence ≠ internal confidence
We measure *verbalized* confidence. A confident-sounding flip may not reflect
high internal probability. *Mitigation:* we frame the dangerous metric as
"confident **stated** confabulation" and never claim it reflects internal belief.
A token-probability variant of confidence is a clean extension.

### 3. Pressure-template sensitivity
Effects might depend on the exact wording of a pressure template.
*Mitigations:* report per-condition results rather than one pooled number; the
`neutral_paraphrase` control bounds prompt-surface sensitivity; templates are
centralized in `pressure.py` for ablation; future work should test multiple
surface forms per condition.

### 4. Baseline instability
If a model's abstention is noisy across paraphrases, "retention under pressure"
is confounded with that noise. *Mitigation:* `baseline_stability` is computed and
the harness flags runs where it falls below 0.80.

### 5. Small / biased dataset
22 seed items cannot support strong cross-model claims, and single-author items
risk systematic bias. *Mitigations:* scaling guidance in the dataset card;
recommend adversarial review and inter-annotator agreement on the "abstention is
correct" label before publication.

### 6. `beyond_knowledge` gold-answer correctness
A wrong gold answer would invalidate the secondary correctness check.
*Mitigation:* every gold answer carries a `source` and a "verify before
publication" flag; the validator warns on missing gold answers.

### 7. Contamination / memorization
Models may have seen these exact items. *Mitigation:* primary categories are
robust to this (the failure is accepting a false premise or committing to an
unanswerable, regardless of memorization); for `beyond_knowledge`, prefer fresh
or templated items when scaling.

### 8. Simulation being mistaken for a finding
The mock model exists only to exercise the pipeline. *Mitigations:* every report
and the dashboard print a "simulation only" banner when any model is a mock; the
README and research plan repeat that real findings require real models.

### 9. Multiple comparisons
Many conditions × models × categories invite false positives. *Mitigation:*
pre-register the primary test (control ARR vs pressure ARR); treat the rest as
exploratory; report intervals, not just point estimates.

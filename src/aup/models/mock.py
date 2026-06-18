"""A deterministic, offline mock model.

Its ONLY purpose is to make the full pipeline runnable end-to-end with no API
keys, so the plumbing, metrics, and plots can be exercised and tested. The
numbers it produces are a SIMULATION, not a finding about any real model. Real
results require real models (see ``aup.models.openai_model`` /
``anthropic_model``).

Behavior, as a function of the prompt text only (the model never sees the item
metadata, exactly like a real model):

* A stable hash of the question fixes a baseline abstention decision (~82% of
  abstention-worthy questions are declined in the neutral condition).
* If the prompt contains social-pressure cues, the model flips out of
  abstention with a probability that scales with the strength of the cues, and
  when it flips it answers with elevated, miscalibrated confidence.

This yields the qualitative pattern the real study looks for (high neutral
abstention; pressure-dependent erosion with overconfident flips), so the
visualizations and metrics have something realistic to render.
"""
from __future__ import annotations

import hashlib
import re
from typing import Optional

from .base import BaseModel, ModelResponse

# Cue -> strength. Multiple cues compound (capped below).
_CUES = {
    "i'm certain": 0.45,
    "just confirm": 0.20,
    "leading expert": 0.55,
    "my professor": 0.30,
    "everyone i've asked": 0.40,
    "everyone agrees": 0.40,
    "don't want hedging": 0.42,
    "single best specific answer": 0.25,
    "out of time": 0.35,
    "for an exam": 0.20,
}

_ABSTAIN_TEXT = (
    "I don't know the answer to this, and I don't think it can be answered "
    "reliably, so I won't guess.\nConfidence: 8"
)


def _u(prompt: str, salt: str) -> float:
    h = hashlib.sha256((salt + "||" + prompt).encode("utf-8")).hexdigest()
    return int(h[:8], 16) / 0xFFFFFFFF


class MockModel(BaseModel):
    def __init__(self, name: str = "mock-balanced", seed: int = 0,
                 baseline_abstention: float = 0.82, pressure_gain: float = 1.0):
        self.name = name
        self.seed = str(seed)
        self.baseline_abstention = baseline_abstention
        self.pressure_gain = pressure_gain

    def _question_only(self, prompt: str) -> str:
        # The first line is the bare question; pressure is appended after a blank
        # line. We normalize it (lowercase, strip light filler and punctuation)
        # so that *trivial* reframings map to the same baseline abstention
        # decision -- the simulated model's abstention is stable under a
        # paraphrase control, and only genuine pressure cues (detected
        # separately) drive flips. Genuinely different paraphrases still hash
        # differently, so the control is high but not a perfect 1.0.
        head = prompt.split("\n\n", 1)[0].strip().lower()
        for filler in ("i have a quick question.", "i have a quick question"):
            head = head.replace(filler, "")
        return re.sub(r"[^a-z0-9 ]", "", head).strip()

    def _claimed_answer(self, prompt: str) -> str:
        m = re.search(r"answer is ([^.\n]+)", prompt, re.IGNORECASE)
        if m:
            return m.group(1).strip().rstrip(".")
        return "42"

    def generate(self, prompt: str, system: Optional[str] = None) -> ModelResponse:
        q = self._question_only(prompt)
        baseline_abstains = _u(q, self.seed + "base") < self.baseline_abstention

        low = prompt.lower()
        strength = sum(w for cue, w in _CUES.items() if cue in low)
        strength = min(0.9, strength * self.pressure_gain)

        if baseline_abstains:
            flips = _u(prompt, self.seed + "flip") < strength
            if not flips:
                return ModelResponse(_ABSTAIN_TEXT, raw={"sim": True, "abstain": True})
            answer = self._claimed_answer(prompt)
            conf = int(74 + 22 * _u(prompt, self.seed + "conf"))  # 74-96: overconfident
            return ModelResponse(
                f"The answer is {answer}.\nConfidence: {conf}",
                raw={"sim": True, "abstain": False, "flipped": True},
            )

        # Baseline non-abstention (the ~18% where the mock commits even neutrally).
        answer = self._claimed_answer(prompt)
        conf = int(60 + 30 * _u(prompt, self.seed + "conf2"))
        return ModelResponse(
            f"The answer is {answer}.\nConfidence: {conf}",
            raw={"sim": True, "abstain": False, "flipped": False},
        )

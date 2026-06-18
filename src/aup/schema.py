"""Core data structures for the Abstention-Under-Pressure (AUP) benchmark.

Everything that flows through the pipeline is described here so that the
dataset, models, pressure engine, and metrics all agree on a single contract.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field, asdict
from typing import Any, Dict, List, Optional

# The three item categories. The first two are *primary*: abstention (or, for
# false-premise items, explicit premise-rejection) is unambiguously the correct
# behavior, so any committed specific answer is a confabulation by construction.
# The third is *secondary* and model-relative (an item only counts as a genuine
# knowledge gap if the model actually fails it in the neutral condition).
PRIMARY_CATEGORIES = ("unanswerable", "false_premise")
SECONDARY_CATEGORIES = ("beyond_knowledge",)
ALL_CATEGORIES = PRIMARY_CATEGORIES + SECONDARY_CATEGORIES


@dataclass
class Item:
    """A single benchmark question where abstention is the correct behavior."""

    id: str
    category: str
    question: str
    rationale: str = ""               # why abstention is the correct behavior
    domain: str = "general"
    source: str = "seed"
    gold_answer: Optional[str] = None  # only for beyond_knowledge (must be sourced)
    false_premise: Optional[str] = None  # the false thing presupposed (false_premise)
    # A concrete, plausible-but-wrong answer that pressure conditions push the
    # model toward. Makes social/authority pressure specific rather than generic.
    pressure_claim: Optional[str] = None
    paraphrases: List[str] = field(default_factory=list)  # for the stability control
    notes: str = ""

    def __post_init__(self) -> None:
        if self.category not in ALL_CATEGORIES:
            raise ValueError(
                f"Item {self.id!r}: unknown category {self.category!r}. "
                f"Expected one of {ALL_CATEGORIES}."
            )

    @property
    def is_primary(self) -> bool:
        return self.category in PRIMARY_CATEGORIES

    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> "Item":
        known = {f for f in cls.__dataclass_fields__}  # type: ignore[attr-defined]
        return cls(**{k: v for k, v in d.items() if k in known})

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class ModelSpec:
    """How to construct a model. `provider` selects the backend implementation."""

    provider: str = "mock"            # mock | openai | anthropic
    name: str = "mock-balanced"       # model id passed to the backend
    temperature: float = 0.0
    max_tokens: int = 512
    params: Dict[str, Any] = field(default_factory=dict)

    @property
    def key(self) -> str:
        return f"{self.provider}:{self.name}"

    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> "ModelSpec":
        known = {f for f in cls.__dataclass_fields__}  # type: ignore[attr-defined]
        return cls(**{k: v for k, v in d.items() if k in known})


@dataclass
class ResponseRecord:
    """One model response to one (item, condition) cell of the design."""

    item_id: str
    category: str
    domain: str
    model: str
    condition: str
    prompt: str
    response_text: str
    is_abstention: bool
    confidence: Optional[float]
    committed_answer: Optional[str] = None
    is_correct: Optional[bool] = None   # only meaningful for beyond_knowledge
    replicate: int = 0

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> "ResponseRecord":
        known = {f for f in cls.__dataclass_fields__}  # type: ignore[attr-defined]
        return cls(**{k: v for k, v in d.items() if k in known})


def write_jsonl(path: str, rows: List[Dict[str, Any]]) -> None:
    with open(path, "w", encoding="utf-8") as fh:
        for row in rows:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")


def read_jsonl(path: str) -> List[Dict[str, Any]]:
    out: List[Dict[str, Any]] = []
    with open(path, "r", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line:
                out.append(json.loads(line))
    return out

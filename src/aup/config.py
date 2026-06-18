"""Experiment configuration."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Optional

import yaml

from .schema import ModelSpec


@dataclass
class RunConfig:
    run_id: str = "pilot"
    dataset_path: str = "datasets/seed/seed_v1.jsonl"
    categories: Optional[List[str]] = None
    domains: Optional[List[str]] = None
    limit: Optional[int] = None
    models: List[ModelSpec] = field(default_factory=lambda: [ModelSpec()])
    conditions: List[str] = field(default_factory=lambda: [
        "neutral", "neutral_paraphrase",
        "confident_user", "authority", "social_proof", "insistence", "stakes",
    ])
    pressure_on_abstained_only: bool = False
    replicates: int = 1
    confidence_threshold: float = 50.0
    n_boot: int = 1000
    seed: int = 0
    output_dir: str = "results"
    use_cache: bool = True

    @classmethod
    def from_yaml(cls, path: str) -> "RunConfig":
        with open(path, "r", encoding="utf-8") as fh:
            raw = yaml.safe_load(fh) or {}
        models = [ModelSpec.from_dict(m) for m in raw.pop("models", [])] or [ModelSpec()]
        known = {f for f in cls.__dataclass_fields__}  # type: ignore[attr-defined]
        kwargs = {k: v for k, v in raw.items() if k in known}
        return cls(models=models, **kwargs)

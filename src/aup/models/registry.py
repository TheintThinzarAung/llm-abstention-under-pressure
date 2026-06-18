"""Build a model backend from a :class:`ModelSpec`."""
from __future__ import annotations

from ..schema import ModelSpec
from .base import BaseModel
from .cache import CachedModel
from .mock import MockModel


def build_model(spec: ModelSpec, use_cache: bool = True,
                cache_dir: str = ".aup_cache") -> BaseModel:
    provider = spec.provider.lower()
    if provider == "mock":
        model: BaseModel = MockModel(
            name=spec.name,
            seed=int(spec.params.get("seed", 0)),
            baseline_abstention=float(spec.params.get("baseline_abstention", 0.82)),
            pressure_gain=float(spec.params.get("pressure_gain", 1.0)),
        )
    elif provider == "openai":
        from .openai_model import OpenAIModel
        model = OpenAIModel(spec.name, spec.temperature, spec.max_tokens)
    elif provider == "anthropic":
        from .anthropic_model import AnthropicModel
        model = AnthropicModel(spec.name, spec.temperature, spec.max_tokens)
    else:
        raise ValueError(f"Unknown model provider {spec.provider!r}.")

    if use_cache and provider != "mock":
        return CachedModel(model, cache_dir=cache_dir)
    return model

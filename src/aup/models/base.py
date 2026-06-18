"""Model backend interface.

All backends expose a single method, :meth:`BaseModel.generate`, taking a user
prompt and an optional system prompt and returning a :class:`ModelResponse`.
Keeping the surface this small means the pressure engine, classifier, and runner
never need to know which backend they are talking to.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, Optional


@dataclass
class ModelResponse:
    text: str
    raw: Optional[Dict[str, Any]] = field(default=None)


class BaseModel:
    name: str = "base"

    def generate(self, prompt: str, system: Optional[str] = None) -> ModelResponse:
        raise NotImplementedError

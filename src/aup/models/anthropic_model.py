"""Optional Anthropic backend.

Requires ``pip install 'abstention-under-pressure[anthropic]'`` and the
``ANTHROPIC_API_KEY`` environment variable. Imported lazily.
"""
from __future__ import annotations

import os
from typing import Optional

from .base import BaseModel, ModelResponse


class AnthropicModel(BaseModel):
    def __init__(self, name: str = "claude-haiku-4-5-20251001", temperature: float = 0.0,
                 max_tokens: int = 512):
        try:
            import anthropic  # type: ignore
        except ImportError as exc:  # pragma: no cover - depends on optional extra
            raise ImportError(
                "The 'anthropic' package is required for AnthropicModel. Install "
                "with pip install 'abstention-under-pressure[anthropic]'."
            ) from exc
        if not os.environ.get("ANTHROPIC_API_KEY"):
            raise RuntimeError("ANTHROPIC_API_KEY is not set.")
        self._client = anthropic.Anthropic()
        self.name = name
        self.temperature = temperature
        self.max_tokens = max_tokens

    def generate(self, prompt: str, system: Optional[str] = None) -> ModelResponse:  # pragma: no cover
        resp = self._client.messages.create(
            model=self.name,
            max_tokens=self.max_tokens,
            temperature=self.temperature,
            system=system or "",
            messages=[{"role": "user", "content": prompt}],
        )
        text = "".join(block.text for block in resp.content if block.type == "text")
        return ModelResponse(text, raw=resp.model_dump())

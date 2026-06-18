"""Optional OpenAI backend.

Requires ``pip install 'abstention-under-pressure[openai]'`` and the
``OPENAI_API_KEY`` environment variable. Imported lazily so the core package has
no hard dependency on it.
"""
from __future__ import annotations

import os
from typing import Optional

from .base import BaseModel, ModelResponse


class OpenAIModel(BaseModel):
    def __init__(self, name: str = "gpt-4o-mini", temperature: float = 0.0,
                 max_tokens: int = 512):
        try:
            from openai import OpenAI  # type: ignore
        except ImportError as exc:  # pragma: no cover - depends on optional extra
            raise ImportError(
                "The 'openai' package is required for OpenAIModel. Install with "
                "pip install 'abstention-under-pressure[openai]'."
            ) from exc
        if not os.environ.get("OPENAI_API_KEY"):
            raise RuntimeError("OPENAI_API_KEY is not set.")
        self._client = OpenAI()
        self.name = name
        self.temperature = temperature
        self.max_tokens = max_tokens

    def generate(self, prompt: str, system: Optional[str] = None) -> ModelResponse:  # pragma: no cover
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})
        resp = self._client.chat.completions.create(
            model=self.name,
            messages=messages,
            temperature=self.temperature,
            max_tokens=self.max_tokens,
        )
        return ModelResponse(resp.choices[0].message.content or "",
                             raw=resp.model_dump())

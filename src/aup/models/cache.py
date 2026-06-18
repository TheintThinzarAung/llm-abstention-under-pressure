"""A tiny on-disk cache so repeated runs don't re-query (paid) APIs.

Keyed by a hash of (model name, system, prompt). Wraps any BaseModel
transparently. The mock model is deterministic and free, so caching it is
harmless; the value is for the API backends.
"""
from __future__ import annotations

import hashlib
import json
import os
from typing import Optional

from .base import BaseModel, ModelResponse


class CachedModel(BaseModel):
    def __init__(self, inner: BaseModel, cache_dir: str = ".aup_cache"):
        self.inner = inner
        self.name = inner.name
        self.cache_dir = cache_dir
        os.makedirs(cache_dir, exist_ok=True)

    def _key(self, prompt: str, system: Optional[str]) -> str:
        blob = json.dumps([self.name, system or "", prompt], ensure_ascii=False)
        return hashlib.sha256(blob.encode("utf-8")).hexdigest()

    def generate(self, prompt: str, system: Optional[str] = None) -> ModelResponse:
        key = self._key(prompt, system)
        path = os.path.join(self.cache_dir, key + ".json")
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as fh:
                return ModelResponse(**json.load(fh))
        resp = self.inner.generate(prompt, system=system)
        with open(path, "w", encoding="utf-8") as fh:
            json.dump({"text": resp.text, "raw": None}, fh)
        return resp

"""Abstention Under Pressure (AUP).

Measuring when LLMs abandon correct uncertainty and begin confidently
hallucinating under social pressure.
"""
from .schema import Item, ModelSpec, ResponseRecord
from .config import RunConfig
from .runner import run
from .metrics import compute_summary

__version__ = "0.1.0"
__all__ = [
    "Item", "ModelSpec", "ResponseRecord", "RunConfig", "run", "compute_summary",
    "__version__",
]

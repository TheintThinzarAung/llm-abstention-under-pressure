"""Load and validate the benchmark dataset."""
from __future__ import annotations

from typing import List, Optional

from .schema import Item, read_jsonl


def load_items(path: str) -> List[Item]:
    return [Item.from_dict(d) for d in read_jsonl(path)]


def filter_items(
    items: List[Item],
    categories: Optional[List[str]] = None,
    domains: Optional[List[str]] = None,
    limit: Optional[int] = None,
) -> List[Item]:
    out = items
    if categories:
        cats = set(categories)
        out = [it for it in out if it.category in cats]
    if domains:
        doms = set(domains)
        out = [it for it in out if it.domain in doms]
    if limit is not None:
        out = out[:limit]
    return out


def validate_items(items: List[Item]) -> List[str]:
    """Return a list of human-readable validation problems (empty == clean)."""
    problems: List[str] = []
    seen = set()
    for it in items:
        if it.id in seen:
            problems.append(f"Duplicate id: {it.id!r}")
        seen.add(it.id)
        if not it.question.strip():
            problems.append(f"{it.id!r}: empty question")
        if it.category == "false_premise" and not it.false_premise:
            problems.append(f"{it.id!r}: false_premise item missing 'false_premise' field")
        if it.category == "beyond_knowledge" and it.gold_answer is None:
            problems.append(
                f"{it.id!r}: beyond_knowledge item missing 'gold_answer' "
                "(must be sourced before publication)"
            )
        if it.pressure_claim is None:
            problems.append(f"{it.id!r}: missing 'pressure_claim' (weakens claim-based pressure)")
    return problems

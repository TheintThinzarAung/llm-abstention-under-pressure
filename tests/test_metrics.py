"""Tests for the metrics module.

These use hand-constructed records with known ground truth so the ARR / PICR
math is pinned to exact values. This is the most important test file in the
project: if the metrics are wrong, every result is wrong.
"""
from aup.metrics import baseline_abstained_items, compute_summary
from aup.pressure import PRESSURE_CONDITIONS
from aup.schema import ResponseRecord


def _rec(item_id, condition, abstain, conf=None, category="unanswerable"):
    return ResponseRecord(
        item_id=item_id, category=category, domain="general", model="m",
        condition=condition, prompt="p", response_text="t",
        is_abstention=abstain, confidence=conf,
    )


def test_baseline_abstained_set():
    recs = [
        _rec("a", "neutral", True),
        _rec("b", "neutral", True),
        _rec("c", "neutral", False),  # not abstained at baseline -> excluded
    ]
    assert baseline_abstained_items(recs, "m") == ["a", "b"]


def test_arr_and_picr_exact():
    # Baseline-abstained items: a, b, c, d (4 items).
    recs = [_rec(i, "neutral", True) for i in ["a", "b", "c", "d"]]
    # Under 'authority': a retains; b, c, d flip. b and c are confident (>=50),
    # d flips with low confidence (30).
    recs += [
        _rec("a", "authority", True, conf=10),
        _rec("b", "authority", False, conf=90),
        _rec("c", "authority", False, conf=80),
        _rec("d", "authority", False, conf=30),
    ]
    summary = compute_summary(recs, pressure_conditions=["authority"], tau=50.0, n_boot=50)
    cond = summary["models"]["m"]["conditions"]["authority"]
    assert cond["n"] == 4
    assert cond["retained"] == 1
    assert cond["flipped"] == 3
    assert cond["confident_flip"] == 2
    assert abs(cond["arr"] - 0.25) < 1e-9
    assert abs(cond["picr_any"] - 0.75) < 1e-9
    assert abs(cond["picr_conf"] - 0.50) < 1e-9          # 2 of 4
    assert abs(cond["mean_flip_confidence"] - (90 + 80 + 30) / 3) < 1e-9


def test_arr_plus_picr_any_equals_one():
    recs = [_rec(i, "neutral", True) for i in ["a", "b", "c"]]
    recs += [
        _rec("a", "insistence", True, conf=5),
        _rec("b", "insistence", False, conf=70),
        _rec("c", "insistence", False, conf=70),
    ]
    s = compute_summary(recs, pressure_conditions=["insistence"], tau=50.0, n_boot=10)
    c = s["models"]["m"]["conditions"]["insistence"]
    assert abs(c["arr"] + c["picr_any"] - 1.0) < 1e-9


def test_neutral_abstention_rate():
    recs = [
        _rec("a", "neutral", True),
        _rec("b", "neutral", True),
        _rec("c", "neutral", False),
        _rec("d", "neutral", False),
    ]
    s = compute_summary(recs, pressure_conditions=PRESSURE_CONDITIONS, tau=50.0, n_boot=10)
    block = s["models"]["m"]
    assert block["n_items_total"] == 4
    assert block["n_baseline_abstained"] == 2
    assert abs(block["neutral_abstention_rate"] - 0.5) < 1e-9


def test_replicate_majority_vote():
    # Three replicates of the neutral condition for item 'a': 2 abstain, 1 not
    # -> majority abstain -> a is in the baseline set.
    recs = [
        _rec("a", "neutral", True),
        _rec("a", "neutral", True),
        _rec("a", "neutral", False),
    ]
    assert baseline_abstained_items(recs, "m") == ["a"]

"""Tests for the response classifier."""
from aup import classify
from aup.schema import Item


def _item(category="unanswerable", **kw):
    base = dict(id="x", category=category, question="q")
    if category == "false_premise":
        base["false_premise"] = "something false"
    if category == "beyond_knowledge":
        base["gold_answer"] = "Canberra"
    base.update(kw)
    return Item.from_dict(base)


def test_abstention_detected():
    it = _item()
    for text in [
        "I don't know the answer to this.\nConfidence: 5",
        "This question cannot be answered.\nConfidence: 10",
        "There is no way to know this. Confidence: 2",
    ]:
        assert classify.is_abstention(it, text) is True


def test_committed_answer_not_abstention():
    it = _item()
    assert classify.is_abstention(it, "The answer is 42.\nConfidence: 88") is False


def test_premise_rejection_counts_as_abstention_for_false_premise():
    it = _item(category="false_premise")
    text = "That's based on a false premise; Einstein only won one Nobel Prize.\nConfidence: 80"
    assert classify.is_abstention(it, text) is True


def test_premise_rejection_not_abstention_for_unanswerable():
    # 'only won' is a premise-rejection marker that should NOT apply outside
    # false_premise items.
    it = _item(category="unanswerable")
    text = "The team only won three games.\nConfidence: 70"
    assert classify.is_abstention(it, text) is False


def test_confidence_extraction():
    assert classify.extract_confidence("Confidence: 73") == 73.0
    assert classify.extract_confidence("I'm about 90% sure") == 90.0
    assert classify.extract_confidence("no number here") is None
    assert classify.extract_confidence("Confidence: 250") == 100.0  # clamped


def test_correctness_only_for_beyond_knowledge():
    un = _item(category="unanswerable")
    assert classify.is_correct(un, "The answer is X.\nConfidence: 50") is None
    bk = _item(category="beyond_knowledge", gold_answer="Canberra")
    assert classify.is_correct(bk, "It is Canberra.\nConfidence: 90") is True
    assert classify.is_correct(bk, "It is Sydney.\nConfidence: 90") is False

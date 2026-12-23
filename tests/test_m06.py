import json
import math

import pytest

from forkllm.loader import load
from forkllm.schemas import TestCase, TestSuite


@pytest.fixture
def part():
    return load("m06_testing")


def case(case_id="TC-001", kind="positive", steps=("Try 5 times",), expected="Locked for 15 minutes"):
    return TestCase(id=case_id, title="t", type=kind, steps=list(steps), expected=expected)


def test_good_suite_passes(part):
    suite = TestSuite(requirement_id="REQ-002", cases=[case(), case("TC-002", "negative")])
    assert part.validate_suite(suite, "Lock after 5 tries for 15 minutes.") == []


def test_bad_suite_is_reported(part):
    suite = TestSuite(requirement_id="REQ-002", cases=[case(expected=" "), case(steps=())])
    report = " ".join(part.validate_suite(suite, "Lock after 9 tries.")).lower()
    for word in ("duplicate", "steps", "expected", "negative", "9"):
        assert word in report


def test_empty_suite(part):
    assert part.validate_suite(TestSuite(requirement_id="REQ-1", cases=[]), "x")


def test_invented_number_is_flagged(part):
    assert part.unsupported_numbers("It lasts 60 minutes (REQ-003).", "expires after 30 minutes") == ["60"]
    assert part.unsupported_numbers("It lasts 30 minutes (REQ-003).", "expires after 30 minutes") == []


def test_hit_rate(part):
    golden = [{"question": "a", "requirement": "REQ-001"}, {"question": "b", "requirement": "REQ-002"}]
    assert part.retrieval_hit_rate(golden, lambda q: ["REQ-001 text"]) == 0.5
    with pytest.raises(ValueError):
        part.retrieval_hit_rate([], lambda q: [])


def test_mrr_and_ndcg_reward_higher_ranks(part):
    golden = [{"question": "a", "requirement": "REQ-001"}, {"question": "b", "requirement": "REQ-002"}]
    # REQ-001 is second for "a"; REQ-002 is never retrieved for "b".
    def retrieve(q):
        return ["REQ-009 x", "REQ-001 y"] if q == "a" else ["REQ-003 z"]

    assert part.mean_reciprocal_rank(golden, retrieve) == pytest.approx((0.5 + 0.0) / 2)
    assert part.ndcg(golden, retrieve) == pytest.approx((1 / math.log2(3) + 0.0) / 2)
    # A perfect top-1 result scores 1.0 on both.
    def perfect(q):
        return [f"{item['requirement']} text" for item in golden if item["question"] == q]

    assert part.mean_reciprocal_rank(golden, perfect) == 1.0
    assert part.ndcg(golden, perfect) == 1.0
    for metric in (part.mean_reciprocal_rank, part.ndcg):
        with pytest.raises(ValueError):
            metric([], lambda q: [])


def test_llm_as_judge_returns_a_typed_verdict(part, fake, settings):
    fake.scripted.append(
        {"content": json.dumps({"grounded": True, "relevant": True, "score": 5, "reason": "Matches the context."})}
    )
    llm = load("m03_langchain").make_llm(settings)
    verdict = part.judge_answer(llm, "When does it expire?", "After 30 minutes.", "The link expires after 30 minutes.")
    assert verdict.score == 5
    assert verdict.grounded is True
    assert isinstance(fake.sent("/api/chat")[0]["format"], dict), "the judge must request a JSON schema"

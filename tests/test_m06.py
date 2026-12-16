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

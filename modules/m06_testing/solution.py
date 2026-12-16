"""Module 06: checks for output that changes from run to run."""
from __future__ import annotations

import re
from collections.abc import Callable

from forkllm.schemas import TestSuite

_NUMBER = re.compile(r"\d+")
_REQUIREMENT_ID = re.compile(r"REQ-\d+")


def validate_suite(suite: TestSuite, requirement_text: str) -> list[str]:
    """Return a list of problems. An empty list means the suite passed."""
    problems: list[str] = []
    if not suite.cases:
        return ["No test cases."]
    ids = [case.id for case in suite.cases]
    if len(ids) != len(set(ids)):
        problems.append("Duplicate test case ids.")
    for case in suite.cases:
        if not case.steps or not all(step.strip() for step in case.steps):
            problems.append(f"{case.id}: missing steps.")
        if not case.expected.strip():
            problems.append(f"{case.id}: missing expected result.")
    if not any(case.type == "negative" for case in suite.cases):
        problems.append("No negative case.")
    covered = " ".join(
        " ".join([case.title, *case.steps, case.expected]) for case in suite.cases
    )
    for number in sorted(set(_NUMBER.findall(requirement_text)), key=int):
        if number not in _NUMBER.findall(covered):
            problems.append(f"The value {number} from the requirement is never tested.")
    return problems


def unsupported_numbers(answer: str, context: str) -> list[str]:
    """Numbers in the answer that are not in the context: a warning sign of invention."""
    answer_numbers = _NUMBER.findall(_REQUIREMENT_ID.sub("", answer))
    known = set(_NUMBER.findall(context))
    return sorted({n for n in answer_numbers if n not in known}, key=int)


def retrieval_hit_rate(golden: list[dict], retrieve: Callable[[str], list[str]]) -> float:
    """Share of questions whose expected requirement id appears in the retrieved text."""
    if not golden:
        raise ValueError("The golden set is empty.")
    hits = sum(
        any(item["requirement"] in chunk for chunk in retrieve(item["question"])) for item in golden
    )
    return hits / len(golden)


def main() -> None:
    print(unsupported_numbers("The link lasts 60 minutes (REQ-003).", "expires after 30 minutes"))


if __name__ == "__main__":
    main()

"""Module 06 exercise: checks for output that changes from run to run.

Fill in every TODO, then run:  python run.py check 6
"""
from __future__ import annotations

import re
from collections.abc import Callable

from forkllm.schemas import TestSuite


def validate_suite(suite: TestSuite, requirement_text: str) -> list[str]:
    """Return a list of problem messages; [] means the suite passed.

    Report: no cases, duplicate ids, missing steps, missing expected result,
    no negative case, and any number in the requirement that no case mentions.
    """
    # TODO 1
    raise NotImplementedError("✏️ TODO 1: validate_suite")


def unsupported_numbers(answer: str, context: str) -> list[str]:
    """Numbers in the answer that are not in the context (ignore REQ-123 ids)."""
    # TODO 2
    raise NotImplementedError("✏️ TODO 2: unsupported_numbers")


def retrieval_hit_rate(golden: list[dict], retrieve: Callable[[str], list[str]]) -> float:
    """golden items look like {"question": ..., "requirement": "REQ-001"}.

    retrieve(question) returns a list of chunk texts. Raise ValueError if
    golden is empty.
    """
    # TODO 3
    raise NotImplementedError("✏️ TODO 3: retrieval_hit_rate")


def main() -> None:
    print(unsupported_numbers("The link lasts 60 minutes (REQ-003).", "expires after 30 minutes"))


if __name__ == "__main__":
    main()

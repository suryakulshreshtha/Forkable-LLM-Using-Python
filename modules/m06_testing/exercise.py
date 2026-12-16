"""Module 06 exercise: checks for output that changes from run to run.

Fill in every TODO, then run:  python run.py check 6
"""
from __future__ import annotations

import json
import math
import re
from collections.abc import Callable

from langchain_core.prompts import ChatPromptTemplate

from forkllm.schemas import Judgement, TestSuite

JUDGE_SYSTEM = (
    "You are a strict grader. Judge the answer ONLY against the context below. "
    "If the answer states anything the context does not support, it is not grounded. "
    "Reply with JSON that matches this schema:\n{schema}"
)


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

    retrieve(question) returns a list of chunk texts, best first. Return the
    share of questions whose requirement id appears in the retrieved text.
    Raise ValueError if golden is empty.
    """
    # TODO 3
    raise NotImplementedError("✏️ TODO 3: retrieval_hit_rate")


def mean_reciprocal_rank(golden: list[dict], retrieve: Callable[[str], list[str]]) -> float:
    """Average of 1/rank, where rank is the position (1-based) of the first
    chunk that belongs to the wanted requirement. Missing counts as 0.
    Raise ValueError if golden is empty.
    """
    # TODO 4
    raise NotImplementedError("✏️ TODO 4: mean_reciprocal_rank")


def ndcg(golden: list[dict], retrieve: Callable[[str], list[str]]) -> float:
    """Like MRR but credit 1 / log2(rank + 1) instead of 1 / rank.
    Raise ValueError if golden is empty.
    """
    # TODO 5
    raise NotImplementedError("✏️ TODO 5: ndcg")


def judge_answer(llm, question: str, answer: str, context: str) -> Judgement:
    """Grade one answer against its context using the model itself.

    Build a prompt from JUDGE_SYSTEM (fill {schema} with Judgement's JSON
    schema), then llm.with_structured_output(Judgement, method="json_schema").
    """
    # TODO 6
    raise NotImplementedError("✏️ TODO 6: judge_answer")


def main() -> None:
    print(unsupported_numbers("The link lasts 60 minutes (REQ-003).", "expires after 30 minutes"))


if __name__ == "__main__":
    main()

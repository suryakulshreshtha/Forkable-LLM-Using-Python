"""Module 06: checks for output that changes from run to run."""
from __future__ import annotations

import json
import math
import re
from collections.abc import Callable

from langchain_core.prompts import ChatPromptTemplate

from forkllm.schemas import Judgement, TestSuite

_NUMBER = re.compile(r"\d+")
_REQUIREMENT_ID = re.compile(r"REQ-\d+")

JUDGE_SYSTEM = (
    "You are a strict grader. Judge the answer ONLY against the context below. "
    "If the answer states anything the context does not support, it is not grounded. "
    "Reply with JSON that matches this schema:\n{schema}"
)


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


def _first_relevant_rank(item: dict, retrieve: Callable[[str], list[str]]) -> int | None:
    """1-based position of the first retrieved chunk that belongs to the wanted requirement."""
    chunks = retrieve(item["question"])
    return next((i for i, chunk in enumerate(chunks, start=1) if item["requirement"] in chunk), None)


def retrieval_hit_rate(golden: list[dict], retrieve: Callable[[str], list[str]]) -> float:
    """Share of questions whose expected requirement id appears anywhere in the retrieved text."""
    if not golden:
        raise ValueError("The golden set is empty.")
    hits = sum(_first_relevant_rank(item, retrieve) is not None for item in golden)
    return hits / len(golden)


def mean_reciprocal_rank(golden: list[dict], retrieve: Callable[[str], list[str]]) -> float:
    """Reward putting the right chunk near the top: credit 1/rank, averaged over questions."""
    if not golden:
        raise ValueError("The golden set is empty.")
    total = sum(1.0 / rank for item in golden if (rank := _first_relevant_rank(item, retrieve)))
    return total / len(golden)


def ndcg(golden: list[dict], retrieve: Callable[[str], list[str]]) -> float:
    """Like MRR but with a gentler log discount. One relevant item per question, so ideal is 1."""
    if not golden:
        raise ValueError("The golden set is empty.")
    total = sum(1.0 / math.log2(rank + 1) for item in golden if (rank := _first_relevant_rank(item, retrieve)))
    return total / len(golden)


def judge_answer(llm, question: str, answer: str, context: str) -> Judgement:
    """LLM as a judge: grade one answer against its context, as a typed verdict.

    The judge is itself a model, so treat its score as a signal, not a final word.
    """
    prompt = ChatPromptTemplate.from_messages(
        [(("system"), JUDGE_SYSTEM), ("human", "Context:\n{context}\n\nQuestion: {question}\n\nAnswer: {answer}")]
    ).partial(schema=json.dumps(Judgement.model_json_schema()))
    chain = prompt | llm.with_structured_output(Judgement, method="json_schema")
    return chain.invoke({"question": question, "answer": answer, "context": context})


def main() -> None:
    print(unsupported_numbers("The link lasts 60 minutes (REQ-003).", "expires after 30 minutes"))


if __name__ == "__main__":
    main()

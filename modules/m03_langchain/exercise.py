"""Module 03 exercise: prompt templates and structured output with LangChain.

Fill in every TODO, then run:  python run.py check 3
"""
from __future__ import annotations

import json

from langchain_core.prompts import ChatPromptTemplate
from langchain_ollama import ChatOllama

from forkllm.client import preflight
from forkllm.config import Settings, load_settings
from forkllm.schemas import TestSuite


def build_prompt() -> ChatPromptTemplate:
    """A prompt with two blanks: {requirement_id} and {requirement_text}.

    Use a system message (a QA engineer role) and a human message that reads
    "Requirement {requirement_id}: {requirement_text}".
    """
    # TODO 1 (hint: ChatPromptTemplate.from_messages([("system", ...), ("human", ...)]))
    raise NotImplementedError("✏️ TODO 1: build_prompt")


def make_llm(settings: Settings) -> ChatOllama:
    """Return a ChatOllama for settings.chat_model at settings.host, temperature 0."""
    # TODO 2
    raise NotImplementedError("✏️ TODO 2: make_llm")


def draft_test_cases(llm: ChatOllama, requirement_id: str, requirement_text: str) -> TestSuite:
    """Return a validated TestSuite object."""
    # TODO 3 (hint: build_prompt() | llm.with_structured_output(TestSuite, method="json_schema"))
    # Overwrite requirement_id with the value you already know.
    raise NotImplementedError("✏️ TODO 3: draft_test_cases")


def main() -> None:
    settings = load_settings()
    preflight(settings)
    suite = draft_test_cases(make_llm(settings), "REQ-002", "After 5 failed sign-ins the account locks.")
    print(suite.model_dump_json(indent=2))


if __name__ == "__main__":
    main()

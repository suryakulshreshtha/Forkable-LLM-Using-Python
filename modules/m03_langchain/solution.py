"""Module 03: prompt templates and structured output with LangChain."""
from __future__ import annotations

import json

from langchain_core.prompts import ChatPromptTemplate
from langchain_ollama import ChatOllama

from forkllm.client import preflight
from forkllm.config import Settings, load_settings
from forkllm.schemas import TestSuite

SYSTEM = (
    "You are a senior QA engineer. Write test cases only for behaviour stated in the requirement. "
    "Include positive, negative and boundary cases. "
    "Reply with JSON that matches this schema:\n{schema}"
)


def build_prompt() -> ChatPromptTemplate:
    """A reusable prompt with two blanks: requirement_id and requirement_text."""
    prompt = ChatPromptTemplate.from_messages(
        [("system", SYSTEM), ("human", "Requirement {requirement_id}: {requirement_text}")]
    )
    return prompt.partial(schema=json.dumps(TestSuite.model_json_schema()))


def make_llm(settings: Settings) -> ChatOllama:
    return ChatOllama(model=settings.chat_model, base_url=settings.host, temperature=0, num_ctx=settings.num_ctx)


def draft_test_cases(llm: ChatOllama, requirement_id: str, requirement_text: str) -> TestSuite:
    """Return a validated TestSuite object, not a blob of text."""
    chain = build_prompt() | llm.with_structured_output(TestSuite, method="json_schema")
    suite = chain.invoke({"requirement_id": requirement_id, "requirement_text": requirement_text})
    suite.requirement_id = requirement_id  # we already know this; do not trust the model for it
    return suite


def main() -> None:
    settings = load_settings()
    preflight(settings)
    suite = draft_test_cases(make_llm(settings), "REQ-002", "After 5 failed sign-ins the account locks for 15 minutes.")
    print(suite.model_dump_json(indent=2))


if __name__ == "__main__":
    main()

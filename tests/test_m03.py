import pytest

from forkllm.loader import load
from forkllm.schemas import TestSuite


@pytest.fixture
def part():
    return load("m03_langchain")


def test_prompt_has_both_blanks(part):
    messages = part.build_prompt().invoke({"requirement_id": "REQ-9", "requirement_text": "Lock after 5 tries"}).to_messages()
    assert messages[0].type == "system"
    assert "REQ-9" in messages[-1].content and "Lock after 5 tries" in messages[-1].content


def test_llm_points_at_your_machine(part, settings):
    llm = part.make_llm(settings)
    assert llm.model == settings.chat_model
    assert llm.base_url == settings.host
    assert llm.temperature == 0


def test_structured_output(part, fake, settings):
    suite = part.draft_test_cases(part.make_llm(settings), "REQ-002", "Lock after 5 failed sign-ins.")
    assert isinstance(suite, TestSuite)
    assert suite.requirement_id == "REQ-002"
    assert suite.cases
    assert isinstance(fake.sent("/api/chat")[0]["format"], dict), "a JSON schema must be sent as 'format'"

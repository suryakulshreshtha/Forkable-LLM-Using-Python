import pytest
from langchain_ollama import ChatOllama

from forkllm.client import make_client
from forkllm.loader import load
from forkllm.spec import SAMPLE_SPEC, parse_requirements

MODEL = "ministral-3:3b"


@pytest.fixture
def part():
    return load("m05_agents")


@pytest.fixture
def tools(part):
    requirements = parse_requirements(SAMPLE_SPEC.read_text(encoding="utf-8"))
    return {t.__name__: t for t in part.make_tools(requirements)}


def test_tools(tools):
    assert "30 minutes" in tools["get_requirement"]("req-003")
    assert tools["get_requirement"]("REQ-999").startswith("No requirement")
    assert "REQ-001" in tools["search_requirements"]("PASSWORD")
    assert tools["boundary_values"]("5", "120") == "invalid: 4, 121; valid: 5, 6, 119, 120"


def test_loop_runs_a_tool(part, tools, fake, settings):
    text, trace = part.run_tool_loop(make_client(settings), MODEL, "Show REQ-002", list(tools.values()))
    assert trace == ["get_requirement"]
    assert "15 minutes" in text


def test_loop_survives_an_invented_tool(part, tools, fake, settings):
    fake.scripted = [
        {"tool_calls": [{"function": {"name": "delete_everything", "arguments": {}}}]},
        {"content": "done"},
    ]
    text, trace = part.run_tool_loop(make_client(settings), MODEL, "hi", list(tools.values()))
    assert (text, trace) == ("done", ["delete_everything"])
    assert "Unknown tool" in fake.sent("/api/chat")[-1]["messages"][-1]["content"]


def test_loop_has_a_step_limit(part, tools, fake, settings):
    call = {"tool_calls": [{"function": {"name": "search_requirements", "arguments": {"keyword": "a"}}}]}
    fake.scripted = [dict(call) for _ in range(10)]
    text, trace = part.run_tool_loop(make_client(settings), MODEL, "loop", list(tools.values()), max_steps=2)
    assert text.startswith("Stopped") and len(trace) == 2


def test_agent(part, tools, fake, settings):
    llm = ChatOllama(model=settings.chat_model, base_url=settings.host)
    agent = part.build_agent(llm, list(tools.values()))
    assert "30 minutes" in part.ask_agent(agent, "Show REQ-003")

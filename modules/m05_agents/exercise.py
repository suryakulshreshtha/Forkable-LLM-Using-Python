"""Module 05 exercise: tool calling by hand, then an agent.

Fill in every TODO, then run:  python run.py check 5
"""
from __future__ import annotations

import sys
from collections.abc import Callable

import ollama
from langchain.agents import create_agent
from langchain_ollama import ChatOllama

from forkllm.client import make_client, preflight
from forkllm.config import load_settings, require_approved
from forkllm.spec import SAMPLE_SPEC, parse_requirements

SYSTEM = "You help testers. Use the tools for facts and for calculations. Never invent requirement text."


def make_tools(requirements: dict[str, str]) -> list[Callable]:
    """Return [get_requirement, search_requirements, boundary_values]."""

    def get_requirement(requirement_id: str) -> str:
        """Return the text of one requirement.

        Args:
            requirement_id: An id such as REQ-003.
        """
        # TODO 1: return the text, or a message that starts "No requirement"
        raise NotImplementedError("✏️ TODO 1: get_requirement")

    def search_requirements(keyword: str) -> str:
        """List the ids of requirements that contain a keyword.

        Args:
            keyword: One word to look for, such as password.
        """
        # TODO 2: comma-separated ids, ignoring case, or "No matches."
        raise NotImplementedError("✏️ TODO 2: search_requirements")

    def boundary_values(minimum: int, maximum: int) -> str:
        """Give boundary-value test inputs for an inclusive whole-number range.

        Args:
            minimum: Smallest allowed value.
            maximum: Largest allowed value.
        """
        # TODO 3: "invalid: min-1, max+1; valid: min, min+1, max-1, max"
        # Models may send numbers as text, so convert with int().
        raise NotImplementedError("✏️ TODO 3: boundary_values")

    return [get_requirement, search_requirements, boundary_values]


def run_tool_loop(
    client: ollama.Client,
    model: str,
    question: str,
    tools: list[Callable],
    max_steps: int = 5,
    options: dict | None = None,
) -> tuple[str, list[str]]:
    """Return (final answer, names of requested tools)."""
    require_approved(model, "chat")
    # TODO 4:
    #   loop at most max_steps times:
    #     response = client.chat(model=..., messages=..., tools=tools)
    #     append response.message
    #     no tool_calls?  return its content and the trace
    #     otherwise run each call and append
    #       {"role": "tool", "tool_name": name, "content": result}
    #     an unknown tool name must produce "Unknown tool: <name>", not a crash
    #   if the loop runs out, return a message starting "Stopped"
    raise NotImplementedError("✏️ TODO 4: run_tool_loop")


def build_agent(llm: ChatOllama, tools: list[Callable]):
    # TODO 5 (hint: create_agent(llm, tools, system_prompt=SYSTEM))
    raise NotImplementedError("✏️ TODO 5: build_agent")


def ask_agent(agent, question: str) -> str:
    # TODO 6: invoke with {"messages": [...]} and return the last message's content
    raise NotImplementedError("✏️ TODO 6: ask_agent")


def main() -> None:
    settings = load_settings()
    preflight(settings)
    tools = make_tools(parse_requirements(SAMPLE_SPEC.read_text(encoding="utf-8")))
    question = " ".join(sys.argv[1:]) or "What does REQ-004 say?"
    print(run_tool_loop(make_client(settings), settings.chat_model, question, tools))


if __name__ == "__main__":
    main()

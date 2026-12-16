"""Module 05: tool calling by hand, then an agent."""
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
    """The tools are ordinary functions. Their docstrings tell the model when to use them."""

    def get_requirement(requirement_id: str) -> str:
        """Return the text of one requirement.

        Args:
            requirement_id: An id such as REQ-003.
        """
        return requirements.get(requirement_id.upper(), f"No requirement called {requirement_id}.")

    def search_requirements(keyword: str) -> str:
        """List the ids of requirements that contain a keyword.

        Args:
            keyword: One word to look for, such as password.
        """
        hits = [rid for rid, text in requirements.items() if keyword.lower() in text.lower()]
        return ", ".join(hits) or "No matches."

    def boundary_values(minimum: int, maximum: int) -> str:
        """Give boundary-value test inputs for an inclusive whole-number range.

        Args:
            minimum: Smallest allowed value.
            maximum: Largest allowed value.
        """
        low, high = int(minimum), int(maximum)
        if low > high:
            return "minimum must not be larger than maximum"
        return f"invalid: {low - 1}, {high + 1}; valid: {low}, {low + 1}, {high - 1}, {high}"

    return [get_requirement, search_requirements, boundary_values]


def run_tool_loop(
    client: ollama.Client,
    model: str,
    question: str,
    tools: list[Callable],
    max_steps: int = 5,
    options: dict | None = None,
) -> tuple[str, list[str]]:
    """Ask, run the tools the model requests, feed results back, repeat.

    Returns (final answer, names of the tools that were requested).
    """
    require_approved(model, "chat")
    by_name = {tool.__name__: tool for tool in tools}
    messages: list = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": question}]
    trace: list[str] = []
    for _ in range(max_steps):
        response = client.chat(model=model, messages=messages, tools=tools, options=options)
        messages.append(response.message)
        if not response.message.tool_calls:
            return response.message.content or "", trace
        for call in response.message.tool_calls:
            name = call.function.name
            trace.append(name)
            if name not in by_name:  # models sometimes invent tool names
                result = f"Unknown tool: {name}"
            else:
                try:
                    result = str(by_name[name](**call.function.arguments))
                except (TypeError, ValueError) as exc:
                    result = f"Tool error: {exc}"
            messages.append({"role": "tool", "tool_name": name, "content": result})
    return "Stopped: too many tool calls.", trace


def build_agent(llm: ChatOllama, tools: list[Callable]):
    """The same loop, managed for you by LangChain."""
    return create_agent(llm, tools, system_prompt=SYSTEM)


def ask_agent(agent, question: str) -> str:
    result = agent.invoke({"messages": [{"role": "user", "content": question}]}, config={"recursion_limit": 12})
    return str(result["messages"][-1].content)


def main() -> None:
    settings = load_settings()
    client = make_client(settings)
    preflight(settings, client)
    requirements = parse_requirements(SAMPLE_SPEC.read_text(encoding="utf-8"))
    tools = make_tools(requirements)
    question = " ".join(sys.argv[1:]) or "What does REQ-004 say about title length?"
    text, trace = run_tool_loop(client, settings.chat_model, question, tools)
    print(f"🔧 By hand -> tools used: {trace}\n{text}\n")
    llm = ChatOllama(model=settings.chat_model, base_url=settings.host, temperature=0, num_ctx=settings.num_ctx)
    print("🤖 Agent ->", ask_agent(build_agent(llm, tools), question))


if __name__ == "__main__":
    main()

"""Smoke test against the REAL Ollama on this machine.

PASS = it worked.  WARN = the code worked but the model's answer was not what
we hoped for.  FAIL = something is broken.
"""
from __future__ import annotations

import json
import platform
import time
import urllib.request
from collections.abc import Callable
from importlib import metadata
from pathlib import Path

from capstone.app import GOLDEN
from forkllm.client import make_client, preflight
from forkllm.config import load_settings
from forkllm.loader import load
from forkllm.spec import SAMPLE_SPEC, parse_requirements

OUTPUT = Path(__file__).resolve().parent.parent / "output"
PACKAGES = ["ollama", "openai", "langchain", "langchain-core", "langchain-ollama", "langgraph", "pydantic", "numpy"]


class Warn(Exception):
    """The plumbing works, but the model's answer deserves a look."""


def run_checks() -> list[tuple[str, str, str, float]]:
    settings = load_settings()
    client = make_client(settings)
    api = load("m02_python_access")
    chain = load("m03_langchain")
    rag = load("m04_rag")
    agents = load("m05_agents")
    quality = load("m06_testing")
    requirements = parse_requirements(SAMPLE_SPEC.read_text(encoding="utf-8"))
    prompt = "Reply with one short sentence about software testing."
    cache: dict = {}

    def server() -> str:
        with urllib.request.urlopen(f"{settings.host}/api/version", timeout=10) as response:
            return "Ollama " + json.load(response)["version"]

    def models() -> str:
        preflight(settings, client)
        judge = f", judge {settings.judge_model}" if settings.judge_model != settings.chat_model else ""
        return f"{settings.chat_model} + {settings.embed_model}{judge}"

    def not_empty(text: str) -> str:
        if not text.strip():
            raise Warn("empty answer")
        return f"{len(text)} characters"

    def library() -> str:
        return not_empty(api.ask_library(client, settings.chat_model, prompt))

    def stream() -> str:
        pieces = list(api.stream_library(client, settings.chat_model, [{"role": "user", "content": prompt}]))
        return f"{len(pieces)} pieces, " + not_empty("".join(pieces))

    def rest() -> str:
        return not_empty(api.ask_rest(settings.host, settings.chat_model, prompt))

    def openai_way() -> str:
        return not_empty(api.ask_openai(settings.host, settings.chat_model, prompt))

    def structured() -> str:
        suite = chain.draft_test_cases(chain.make_llm(settings), "REQ-002", requirements["REQ-002"])
        problems = quality.validate_suite(suite, requirements["REQ-002"])
        if problems:
            raise Warn("; ".join(problems))
        return f"{len(suite.cases)} valid cases"

    def retrieval() -> str:
        chunks = rag.split_document(rag.load_document(SAMPLE_SPEC), SAMPLE_SPEC.name)
        cache["store"] = rag.build_store(chunks, rag.make_embeddings(settings))
        golden = json.loads(GOLDEN.read_text(encoding="utf-8"))
        rate = quality.retrieval_hit_rate(
            golden, lambda q: [d.page_content for d in rag.retrieve(cache["store"], q, 3)]
        )
        if rate < 1.0:
            raise Warn(f"hit rate {rate:.0%}")
        return f"hit rate {rate:.0%}"

    def rag_answer() -> str:
        llm = chain.make_llm(settings)
        text, _ = rag.answer(llm, cache["store"], "How long are audit records kept?")
        if "365" not in text:
            raise Warn(f"expected 365, got: {text[:80]}")
        return "correct (365 days)"

    def tool_loop() -> str:
        tools = agents.make_tools(requirements)
        _, trace = agents.run_tool_loop(client, settings.chat_model, "What does REQ-004 say?", tools)
        if not trace:
            raise Warn("the model answered without using a tool")
        return "used " + ", ".join(trace)

    def agent() -> str:
        built = agents.build_agent(chain.make_llm(settings), agents.make_tools(requirements))
        text = agents.ask_agent(built, "Give boundary values for a range from 5 to 120.")
        if "121" not in text:
            raise Warn(f"expected 121 in the answer, got: {text[:80]}")
        return "boundary values correct"

    checks: list[tuple[str, Callable[[], str]]] = [
        ("Server", server), ("Models", models), ("Library call", library), ("Streaming", stream),
        ("REST call", rest), ("OpenAI-compatible call", openai_way), ("Structured output", structured),
        ("Embeddings and retrieval", retrieval), ("RAG answer", rag_answer),
        ("Tool loop", tool_loop), ("Agent", agent),
    ]
    results = []
    for name, check in checks:
        started = time.perf_counter()
        try:
            status, detail = "PASS", check()
        except Warn as exc:
            status, detail = "WARN", str(exc)
        except Exception as exc:  # report every failure instead of stopping at the first
            status, detail = "FAIL", f"{type(exc).__name__}: {exc}"
        seconds = time.perf_counter() - started
        results.append((name, status, " ".join(detail.split()), seconds))
        icon = {"PASS": "✅", "WARN": "⚠️ ", "FAIL": "❌"}[status]
        print(f"{icon} {name:<26} {seconds:6.1f}s  {results[-1][2]}", flush=True)
        if name in {"Server", "Models"} and status == "FAIL":
            break
    return results


def write_report(results: list[tuple[str, str, str, float]]) -> Path:
    versions = []
    for package in PACKAGES:
        try:
            versions.append(f"{package} {metadata.version(package)}")
        except metadata.PackageNotFoundError:
            versions.append(f"{package} missing")
    lines = [
        "# 🔎 Verify report",
        "",
        f"- System: {platform.system()} {platform.release()} ({platform.machine()})",
        f"- Python: {platform.python_version()}",
        f"- Packages: {', '.join(versions)}",
        "",
        "| Check | Result | Seconds | Detail |",
        "|---|---|---|---|",
    ]
    for name, status, detail, seconds in results:
        lines.append(f"| {name} | {status} | {seconds:.1f} | {detail.replace('|', '/')} |")
    OUTPUT.mkdir(parents=True, exist_ok=True)
    path = OUTPUT / "verify-report.md"
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def main() -> int:
    results = run_checks()
    print(f"\n📝 Report: {write_report(results)}")
    return 1 if any(status == "FAIL" for _, status, _, _ in results) else 0

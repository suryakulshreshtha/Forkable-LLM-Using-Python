"""Capstone: a requirements assistant assembled from the six modules.

Run through the task runner:  python run.py capstone <command>
"""
from __future__ import annotations

import argparse
import hashlib
import json
from dataclasses import replace
from pathlib import Path

from langchain_core.vectorstores import InMemoryVectorStore
from langchain_ollama import ChatOllama

from forkllm.client import SetupError, make_client, preflight
from forkllm.config import CUSTOM_MODELS, Settings, load_settings, normalise
from forkllm.loader import load
from forkllm.schemas import TestSuite
from forkllm.spec import SAMPLE_SPEC, parse_requirements

ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "output"
GOLDEN = ROOT / "capstone" / "data" / "golden_questions.json"


class Assistant:
    def __init__(self, settings: Settings, spec: Path) -> None:
        if not spec.is_file():
            raise SetupError(f"❌ Spec file not found: {spec}")
        self.settings = settings
        self.spec = spec
        self.client = make_client(settings)
        self.rag = load("m04_rag")

    # ----- index -------------------------------------------------------
    @property
    def index_path(self) -> Path:
        key = f"{self.spec.resolve()}|{self.settings.embed_model}"
        digest = hashlib.sha256(key.encode("utf-8")).hexdigest()[:8]
        return OUTPUT / f"index-{self.spec.stem}-{digest}.json"

    def build_index(self) -> InMemoryVectorStore:
        chunks = self.rag.split_document(self.rag.load_document(self.spec), self.spec.name)
        if not chunks:
            raise SetupError(f"❌ No text found in {self.spec}")
        store = self.rag.build_store(chunks, self.rag.make_embeddings(self.settings))
        OUTPUT.mkdir(parents=True, exist_ok=True)
        store.dump(str(self.index_path))
        return store

    def store(self) -> InMemoryVectorStore:
        path = self.index_path
        if path.exists() and path.stat().st_mtime >= self.spec.stat().st_mtime:
            return InMemoryVectorStore.load(str(path), self.rag.make_embeddings(self.settings))
        return self.build_index()

    def requirements(self) -> dict[str, str]:
        found = parse_requirements(self.rag.load_document(self.spec))
        if not found:
            raise SetupError("❌ No requirements found. Use headings like '## REQ-001 Title'.")
        return found

    def llm(self) -> ChatOllama:
        return load("m03_langchain").make_llm(self.settings)

    def judge_llm(self) -> ChatOllama:
        """The grader. Keep FORKLLM_JUDGE_MODEL fixed to compare chat models fairly."""
        return load("m03_langchain").make_llm(replace(self.settings, chat_model=self.settings.judge_model))

    # ----- commands ----------------------------------------------------
    def ask(self, question: str) -> str:
        """Retrieve, stream the answer, then warn about numbers that look invented."""
        chunks = self.rag.retrieve(self.store(), question, 3)
        if not chunks:
            print(self.rag.NO_ANSWER)
            return self.rag.NO_ANSWER
        persona = load("m01_ollama_basics").SYSTEM_PROMPT
        messages = self.rag.build_messages(question, chunks, persona)
        options = {"temperature": self.settings.temperature, "num_ctx": self.settings.num_ctx}
        pieces = []
        stream = load("m02_python_access").stream_library(self.client, self.settings.chat_model, messages, options)
        for piece in stream:
            pieces.append(piece)
            print(piece, end="", flush=True)
        answer = "".join(pieces)
        context = " ".join(chunk.page_content for chunk in chunks) + " " + question
        suspicious = load("m06_testing").unsupported_numbers(answer, context)
        if suspicious:
            print(f"\n⚠️  Check these numbers, they are not in the spec text: {', '.join(suspicious)}", end="")
        print(f"\n📚 Sources: {', '.join(f'{c.metadata['source']}#{c.metadata['chunk']}' for c in chunks)}")
        return answer

    def draft_tests(self, requirement_id: str) -> tuple[TestSuite, list[str]]:
        requirements = self.requirements()
        rid = requirement_id.upper()
        if rid not in requirements:
            raise SetupError(f"❌ Unknown id {rid}. Available: {', '.join(requirements)}")
        chain = load("m03_langchain")
        for attempt in (1, 2):
            try:
                suite = chain.draft_test_cases(self.llm(), rid, requirements[rid])
                break
            except ValueError as exc:  # the reply did not match the schema
                if attempt == 2:
                    raise SetupError(f"❌ The model did not return valid JSON for {rid}: {exc}") from exc
        problems = load("m06_testing").validate_suite(suite, requirements[rid])
        write_suite(suite, requirements[rid], problems)
        return suite, problems

    def agent(self, question: str) -> str:
        tools_module = load("m05_agents")
        agent = tools_module.build_agent(self.llm(), tools_module.make_tools(self.requirements()))
        return tools_module.ask_agent(agent, question)

    def answer_text(self, question: str) -> tuple[str, str]:
        """Answer without streaming to the screen; return (answer, context)."""
        chunks = self.rag.retrieve(self.store(), question, 3)
        if not chunks:
            return self.rag.NO_ANSWER, ""
        persona = load("m01_ollama_basics").SYSTEM_PROMPT
        messages = self.rag.build_messages(question, chunks, persona)
        options = {"temperature": self.settings.temperature, "num_ctx": self.settings.num_ctx}
        stream = load("m02_python_access").stream_library(self.client, self.settings.chat_model, messages, options)
        context = " ".join(chunk.page_content for chunk in chunks)
        return "".join(stream), context

    def evaluate(self, golden_file: Path) -> dict[str, float]:
        """Retrieval quality on the golden questions: hit rate, MRR and nDCG."""
        golden = json.loads(golden_file.read_text(encoding="utf-8"))
        store = self.store()
        testing = load("m06_testing")

        def retrieve(question: str) -> list[str]:
            return [doc.page_content for doc in self.rag.retrieve(store, question, 3)]

        return {
            "hit_rate": testing.retrieval_hit_rate(golden, retrieve),
            "mrr": testing.mean_reciprocal_rank(golden, retrieve),
            "ndcg": testing.ndcg(golden, retrieve),
        }

    def judge(self, question: str) -> tuple[str, object]:
        """Answer with the chat model, then grade the answer with the judge model."""
        answer, context = self.answer_text(question)
        verdict = load("m06_testing").judge_answer(self.judge_llm(), question, answer, context)
        return answer, verdict

    def build(self, limit: int) -> Path:
        """Assemble everything and leave the results in the output/ folder."""
        preflight(self.settings, self.client)
        basics = load("m01_ollama_basics")
        base = CUSTOM_MODELS.get(normalise(self.settings.chat_model), self.settings.chat_model)
        print("1/4 🧱 Creating the qa-buddy model...")
        basics.create_model(self.client, "qa-buddy", base, basics.SYSTEM_PROMPT, basics.PARAMETERS)
        print("2/4 🗂️  Indexing the spec...")
        self.build_index()
        print("3/4 🎯 Measuring retrieval...")
        scores = self.evaluate(GOLDEN) if self.spec.resolve() == SAMPLE_SPEC.resolve() else None
        ids = list(self.requirements())
        ids = ids[:limit] if limit > 0 else ids
        print(f"4/4 🧪 Drafting test cases for {len(ids)} requirement(s)...")
        rows = []
        for rid in ids:
            suite, problems = self.draft_tests(rid)
            status = "✅ passed" if not problems else "⚠️ " + "; ".join(problems)
            rows.append(f"| {rid} | {len(suite.cases)} | {status} |")
            print(f"    {rid}: {len(suite.cases)} cases, {len(problems)} problem(s)")
        if scores is not None:
            retrieval_lines = [
                f"- Retrieval hit rate (top 3): {scores['hit_rate']:.0%}",
                f"- Mean reciprocal rank (MRR): {scores['mrr']:.2f}",
                f"- nDCG: {scores['ndcg']:.2f}",
            ]
        else:
            retrieval_lines = ["- Retrieval: not measured (custom spec, no golden questions)"]
        report = OUTPUT / "build-report.md"
        report.write_text(
            "\n".join(
                [
                    "# 🏗️ Build report",
                    "",
                    f"- Spec: `{self.spec.name}`",
                    f"- Chat model: `{self.settings.chat_model}`",
                    f"- Embedding model: `{self.settings.embed_model}`",
                    *retrieval_lines,
                    "",
                    "| Requirement | Cases | Checks |",
                    "|---|---|---|",
                    *rows,
                    "",
                ]
            ),
            encoding="utf-8",
        )
        print(f"🎉 Done. See {report}")
        return report

    def chat(self) -> None:
        print("💬 Ask about the spec. Type 'exit' to leave.")
        while True:
            try:
                question = input("\n❓ ").strip()
            except (EOFError, KeyboardInterrupt):
                print()
                return
            if question.lower() in {"exit", "quit"}:
                return
            if question:
                self.ask(question)


def write_suite(suite: TestSuite, requirement: str, problems: list[str]) -> Path:
    """Save the test cases as Markdown (for people) and JSON (for tools)."""
    OUTPUT.mkdir(parents=True, exist_ok=True)
    lines = [f"# 🧪 Test cases for {suite.requirement_id}", "", f"> {requirement}", ""]
    for case in suite.cases:
        lines += [f"## {case.id} - {case.title} ({case.type})", ""]
        lines += [f"{number}. {step}" for number, step in enumerate(case.steps, start=1)]
        lines += ["", f"**Expected:** {case.expected}", ""]
    if problems:
        lines += ["## ⚠️ Review before use", "", *[f"- {p}" for p in problems], ""]
    path = OUTPUT / f"test_cases_{suite.requirement_id}.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    path.with_suffix(".json").write_text(suite.model_dump_json(indent=2), encoding="utf-8")
    return path


def parser() -> argparse.ArgumentParser:
    top = argparse.ArgumentParser(prog="python run.py capstone", description="Requirements assistant")
    top.add_argument("--spec", type=Path, default=SAMPLE_SPEC, help="your own .md, .txt or .pdf file")
    commands = top.add_subparsers(dest="command", required=True)
    build = commands.add_parser("build", help="create the model, index the spec, draft test cases")
    build.add_argument("--limit", type=int, default=2, help="requirements to draft (0 = all)")
    commands.add_parser("index", help="rebuild the search index")
    for name, text in (("ask", "answer a question about the spec"), ("agent", "answer using tools")):
        commands.add_parser(name, help=text).add_argument("question")
    commands.add_parser("judge", help="answer, then grade that answer with the judge model").add_argument("question")
    commands.add_parser("tests", help="draft test cases").add_argument("requirement_id")
    evaluate = commands.add_parser("eval", help="retrieval hit rate on the golden questions")
    evaluate.add_argument("--golden", type=Path, default=GOLDEN)
    commands.add_parser("chat", help="interactive questions")
    return top


def main(argv: list[str] | None = None) -> None:
    args = parser().parse_args(argv)
    settings = load_settings()
    assistant = Assistant(settings, args.spec)
    preflight(settings, assistant.client)
    if args.command == "build":
        assistant.build(args.limit)
    elif args.command == "index":
        assistant.build_index()
        print(f"✅ Index saved to {assistant.index_path}")
    elif args.command == "ask":
        assistant.ask(args.question)
    elif args.command == "agent":
        print(assistant.agent(args.question))
    elif args.command == "judge":
        answer, verdict = assistant.judge(args.question)
        print(f"💬 {settings.chat_model}: {answer}\n")
        print(f"⚖️  judged by {settings.judge_model}")
        print(f"   score {verdict.score}/5 | grounded: {verdict.grounded} | relevant: {verdict.relevant}")
        print(f"   {verdict.reason}")
    elif args.command == "tests":
        suite, problems = assistant.draft_tests(args.requirement_id)
        print(f"✅ {len(suite.cases)} test cases saved in {OUTPUT}")
        for problem in problems:
            print(f"⚠️  {problem}")
    elif args.command == "eval":
        scores = assistant.evaluate(args.golden)
        print("🎯 Retrieval quality:")
        print(f"   Hit rate (top 3): {scores['hit_rate']:.0%}")
        print(f"   MRR:              {scores['mrr']:.2f}")
        print(f"   nDCG:             {scores['ndcg']:.2f}")
    else:
        assistant.chat()

#!/usr/bin/env python3
"""One task runner for macOS, Windows and Linux (no 'make' needed).

    python run.py help
"""
from __future__ import annotations

import importlib.util
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent

MODULES = {
    "1": "m01_ollama_basics",
    "2": "m02_python_access",
    "3": "m03_langchain",
    "4": "m04_rag",
    "5": "m05_agents",
    "6": "m06_testing",
}

REQUIRED = ["ollama", "openai", "langchain", "langchain_ollama", "langchain_text_splitters",
            "pydantic", "pypdf", "numpy", "pytest"]

HELP = """
🧰 Commands

  python run.py doctor                 check this machine is ready
  python run.py check 4                test YOUR code for module 4
  python run.py check 4 --solution     test the reference solution
  python run.py test                   run every test on the solutions
  python run.py demo 4 "question"      run module 4 (add --mine for your code)
  python run.py verify                 smoke test against your real Ollama
  python run.py build                  build the capstone (add --mine for your code)
  python run.py capstone ask "..."     also: tests, agent, chat, eval, index

No Ollama needed for: check, test
"""


def use_utf8() -> None:
    """Older Windows consoles cannot print emoji unless we ask for UTF-8."""
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")


def environment(variant: str) -> dict[str, str]:
    env = {**os.environ, "PYTHONUTF8": "1", "FORKLLM_VARIANT": variant}
    local = "127.0.0.1,localhost"  # never send local model traffic through a proxy
    existing = env.get("NO_PROXY") or env.get("no_proxy")
    env["NO_PROXY"] = env["no_proxy"] = f"{existing},{local}" if existing else local
    return env


def pytest(files: list[str], variant: str) -> int:
    command = [sys.executable, "-m", "pytest", "-q", *files]
    return subprocess.call(command, cwd=ROOT, env=environment(variant))


def doctor() -> int:
    ok = True

    def report(good: bool, text: str, fix: str = "") -> None:
        nonlocal ok
        ok = ok and good
        print(f"{'✅' if good else '❌'} {text}")
        if not good and fix:
            print(f"   👉 {fix}")

    version = ".".join(map(str, sys.version_info[:3]))
    report(sys.version_info >= (3, 12), f"Python {version}", "Install Python 3.12 or newer.")
    if sys.prefix == sys.base_prefix:
        print("⚠️  No virtual environment is active (see docs/ setup guide).")
    else:
        print("✅ Virtual environment active")
    missing = [name for name in REQUIRED if importlib.util.find_spec(name) is None]
    report(not missing, "Python packages" + (f" (missing: {', '.join(missing)})" if missing else ""),
           "python -m pip install -r requirements.txt")
    if missing:
        return 1
    from forkllm.client import SetupError, preflight
    from forkllm.config import ModelNotAllowed, load_settings

    try:
        settings = load_settings()
        preflight(settings)
        judge = f" (judge: {settings.judge_model})" if settings.judge_model != settings.chat_model else ""
        report(True, f"Ollama running with {settings.chat_model} and {settings.embed_model}{judge}")
    except (SetupError, ModelNotAllowed, ValueError) as exc:
        report(False, "Ollama and models")
        print(exc)
    print("\n🎉 Ready!" if ok else "\n🛠️  Fix the items marked ❌ and run doctor again.")
    return 0 if ok else 1


def main(argv: list[str]) -> int:
    use_utf8()
    command, rest = (argv[0], argv[1:]) if argv else ("help", [])
    mine = "--mine" in rest
    rest = [item for item in rest if item != "--mine"]
    os.environ.update(environment("exercise" if mine else "solution"))

    if command == "doctor":
        return doctor()
    if command == "test":
        return pytest(["tests"], "solution")
    if command in {"check", "demo"}:
        if not rest or rest[0] not in MODULES:
            print(f"Say which module: python run.py {command} <1-6>")
            return 2
        number, extra = rest[0], rest[1:]
        if command == "check":
            variant = "solution" if "--solution" in extra else "exercise"
            return pytest([f"tests/test_m0{number}.py"], variant)
        module = f"modules.{MODULES[number]}.{'exercise' if mine else 'solution'}"
        extra = [item for item in extra if item != "--solution"]
        return run_safely(lambda: __import__(module, fromlist=["main"]), extra, module)
    if command == "verify":
        from forkllm.verify import main as verify

        os.environ["FORKLLM_VARIANT"] = "solution"
        return verify()
    if command in {"capstone", "build"}:
        from capstone.app import main as app

        arguments = ["build", *rest] if command == "build" else rest
        return run_safely(lambda: app(arguments))
    print(HELP)
    return 0 if command == "help" else 2


def run_safely(action, extra: list[str] | None = None, module: str | None = None) -> int:
    """Print friendly messages for expected problems instead of a traceback."""
    try:
        if module is None:
            action()
        else:
            loaded = action()
            sys.argv = [module, *(extra or [])]
            loaded.main()
    except NotImplementedError as exc:
        print(f"{exc}\n👉 Finish that TODO, then try again.")
        return 1
    except Exception as exc:
        from forkllm.client import SetupError
        from forkllm.config import ModelNotAllowed

        if isinstance(exc, (SetupError, ModelNotAllowed)):
            print(exc)
            return 1
        raise
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

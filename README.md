<p align="center">
  <img src="docs/assets/social-card.svg" alt="Forkable-LLM-Using-Python — build private, local LLM applications with Python and Ollama" width="820">
</p>

<p align="center">
  <a href="https://github.com/suryakulshreshtha/Forkable-LLM-Using-Python/actions/workflows/tests.yml"><img alt="Tests" src="https://github.com/suryakulshreshtha/Forkable-LLM-Using-Python/actions/workflows/tests.yml/badge.svg"></a>
  <img alt="License" src="https://img.shields.io/badge/license-Apache--2.0-blue">
  <img alt="Python" src="https://img.shields.io/badge/python-3.12%2B-blue">
  <img alt="Runs locally" src="https://img.shields.io/badge/runs-locally-brightgreen">
  <img alt="Models" src="https://img.shields.io/badge/models-non--Chinese-8A2BE2">
</p>

# 🍴 Forkable-LLM-Using-Python

**Learn to build private, local LLM applications with Python and Ollama, then build a real one.**

🔒 Runs on your machine · 🔑 No API keys · 🧪 Tests included · 🍎 macOS · 🪟 Windows

---

## 📚 Contents

| I want to... | Go to |
|---|---|
| 🍎 Set up a Mac | [docs/01-setup-macos.md](docs/01-setup-macos.md) |
| 🪟 Set up Windows | [docs/02-setup-windows.md](docs/02-setup-windows.md) |
| ⌨️ Look up a command | [docs/03-cheatsheet.md](docs/03-cheatsheet.md) |
| 🏗️ See how it fits together | [docs/04-architecture.md](docs/04-architecture.md) |
| 🧭 Know which models are allowed | [docs/05-model-policy.md](docs/05-model-policy.md) |
| 🚑 Fix a problem | [docs/06-troubleshooting.md](docs/06-troubleshooting.md) |
| 📖 Look up a term | [docs/07-glossary.md](docs/07-glossary.md) |
| 🍴 Fork and make it yours | [docs/08-forking-guide.md](docs/08-forking-guide.md) |
| 🗺️ See how it maps to the course | [docs/09-course-map.md](docs/09-course-map.md) |

---

## 🎁 What you will build

A **requirements assistant**. Give it a specification and it will:

| Feature | Command |
|---|---|
| 💬 Answer questions and cite the section it used | `python run.py capstone ask "When does a reset link expire?"` |
| 🧪 Draft test cases and check them for gaps | `python run.py capstone tests REQ-003` |
| 🤖 Use tools, such as boundary-value analysis | `python run.py capstone agent "Boundary values for 5 to 120?"` |
| 🎯 Measure how well its search works | `python run.py capstone eval` |
| 🏗️ Produce all of the above as files | `python run.py build` |

It ships with a small made-up spec ([sample_spec.md](capstone/data/sample_spec.md)). Point it at your own with `--spec`.

---

## 🗺️ Learning path

Each module has a **lesson**, an **exercise**, a **solution**, **tests** and a **quiz**.

| # | Module | You learn | What it adds to the app |
|---|---|---|---|
| 1 | [🧱 Ollama basics](modules/m01_ollama_basics/README.md) | Run, tune and save models | The assistant's personality |
| 2 | [🐍 Python access](modules/m02_python_access/README.md) | Library, REST, OpenAI-compatible, streaming | Live, streamed answers |
| 3 | [🔗 LangChain](modules/m03_langchain/README.md) | Prompt templates, structured output | Test-case drafting |
| 4 | [🔎 RAG](modules/m04_rag/README.md) | Load, chunk, embed, retrieve, answer | Answers grounded in your spec |
| 5 | [🤖 Tools and agents](modules/m05_agents/README.md) | Tool calling by hand, then an agent | Actions and calculations |
| 6 | [✅ Testing LLM apps](modules/m06_testing/README.md) | Checks for output that varies | Quality warnings |
| 🎓 | [Capstone](capstone/README.md) | Putting it together | The finished assistant |

```mermaid
flowchart LR
    M1[🧱 1 Basics] --> M2[🐍 2 Python] --> M3[🔗 3 LangChain] --> M4[🔎 4 RAG] --> M5[🤖 5 Agents] --> M6[✅ 6 Testing] --> C[🎓 Capstone]
```

---

## ⚡ Quick start

Finish the setup guide for your system first. Then:

| Step | 🍎 macOS (Terminal) | 🪟 Windows (PowerShell) |
|---|---|---|
| 1. Get models | `ollama pull ministral-3:3b`<br>`ollama pull embeddinggemma` | the same |
| 2. Create environment | `python3.13 -m venv .venv` | `py -V:3.13 -m venv .venv` |
| 3. Activate it | `source .venv/bin/activate` | `.\.venv\Scripts\Activate.ps1` |
| 4. Install packages | `python -m pip install -r requirements.txt` | the same |
| 5. Health check | `python run.py doctor` | the same |
| 6. Build the app | `python run.py build` | the same |

💡 No models downloaded yet? `python run.py test` still works, because the tests use a stand-in for Ollama.

---

## 🧑‍💻 How to study a module

1. 📖 Read the module's `README.md`.
2. ✏️ Open `exercise.py` and fill in the TODOs.
3. 🧪 Run `python run.py check <number>` until everything is green.
4. 👀 Compare with `solution.py`.
5. ▶️ Run it for real: `python run.py demo <number> --mine`.
6. 📝 Take the quiz at the end of the lesson.

When all six are done, build the app from **your** code: `python run.py build --mine`.

---

## 🧠 Approved models

| Model | Maker | Job | Download | Licence |
|---|---|---|---|---|
| ⭐ `ministral-3:3b` | Mistral AI (France) | Chat and tools (default) | 3.0 GB | Apache 2.0 |
| `ministral-3:8b` | Mistral AI (France) | Stronger chat | 6.0 GB | Apache 2.0 |
| `gemma4:e2b` | Google (USA) | Alternative chat | 4.6-7.5 GB | Apache 2.0 |
| `gemma4:e4b` | Google (USA) | Bigger chat, for 16 GB RAM | 6.6-9.5 GB | Apache 2.0 |
| ⭐ `embeddinggemma` | Google (USA) | Embeddings for search | 622 MB | Gemma Terms of Use |

Sizes are those listed in the Ollama library in December 2026. The code refuses any other model: see the [model policy](docs/05-model-policy.md).

---

## 📁 Repository map

```text
Forkable-LLM-Using-Python/
├── run.py                 🧰 one command runner for macOS and Windows
├── requirements.txt       📦 pinned packages
├── forkllm/               ⚙️  settings, model allowlist, shared helpers
├── modules/               📚 six lessons with exercises and solutions
├── capstone/              🎓 the finished app and its sample data
├── tests/                 🧪 tests and the Ollama stand-in
├── docs/                  📖 guides
└── output/                📤 created when you run the app (not committed)
```

---

## 🔬 What has been tested

| Item | Status |
|---|---|
| Automated tests on Linux, Python 3.13, against the stand-in server | ✅ Passing |
| Runs against a real model (`python run.py verify`) | ⏳ Not yet run |
| Runs on macOS | ⏳ Not yet run |
| Runs on Windows | ⏳ Not yet run |
| Setup steps | 📄 Written from published documentation, not yet followed on a real machine |

Update this table after you run `verify` on your own machine.

> ⚠️ Models can be wrong. Treat every drafted test case as a first draft and review it.

---

## ⚖️ Licence

| What | Terms |
|---|---|
| Code and documentation here | [Apache License 2.0](LICENSE), with the [NOTICE](NOTICE) file |
| Models | Not included. You download each one under its own licence (see the table above) |
| Python packages | Not included. Installed from PyPI under their own licences |

This project is not affiliated with or endorsed by Ollama, Mistral AI, Google or the Python Software Foundation. Their names belong to them. The software is provided "as is", without warranty.

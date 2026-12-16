# 🏗️ Architecture

[⬅️ Back to the README](../README.md)

## 🔭 The big picture

Everything stays on your computer.

```mermaid
flowchart TB
    subgraph PC[💻 Your computer]
        U[🧑 You] --> R[run.py]
        R --> A[🎓 capstone/app.py]
        A --> M[📚 modules 1 to 6]
        M --> C[⚙️ forkllm: settings and allowlist]
        M -->|HTTP 127.0.0.1:11434| O[🦙 Ollama]
        O --> L[(Chat model)]
        O --> E[(Embedding model)]
        S[(📄 Your spec)] --> A
        A --> OUT[📤 output folder]
    end
```

## 🧩 Components

| Part | File | Responsibility |
|---|---|---|
| Settings and allowlist | `forkllm/config.py` | One place for models and options |
| Client and preflight | `forkllm/client.py` | Clear errors when something is missing |
| Code loader | `forkllm/loader.py` | Chooses your exercise or the solution |
| Spec parser | `forkllm/spec.py` | Reads `## REQ-001` sections |
| Data shapes | `forkllm/schemas.py` | `TestCase` and `TestSuite` |
| Live smoke test | `forkllm/verify.py` | Checks a real model |
| App | `capstone/app.py` | Joins the six modules |
| Stand-in server | `tests/fake_ollama.py` | Lets tests run with no model |

## 🔎 How a question is answered

```mermaid
sequenceDiagram
    participant You
    participant App
    participant Index
    participant Ollama
    You->>App: ask "When does a reset link expire?"
    App->>Ollama: embed the question
    App->>Index: find the 3 closest chunks
    App->>Ollama: rules + chunks + question
    Ollama-->>App: answer, streamed
    App->>App: flag numbers not found in the chunks
    App-->>You: answer + sources
```

## 🤖 How a tool call works

```mermaid
flowchart LR
    Q[Question + tool list] --> M{Model}
    M -->|wants a tool| T[Your Python function runs]
    T -->|result| M
    M -->|no tool needed| A[Final answer]
```

The model never runs code. It only **asks**; your program decides whether to run it. A step limit stops endless loops.

## 🧠 Design decisions

| Decision | Why |
|---|---|
| In-memory vector store saved to JSON | Nothing extra to install, and you can open the file and look |
| Model allowlist | Stops accidental use of unapproved or cloud models |
| Requirement ids set by code, not the model | Never ask a model for something you already know |
| Stand-in server for tests | Fast, free, repeatable, runs in CI |
| `run.py` instead of a Makefile | Works the same on Windows and macOS |

## ⚖️ Known limits

| Limit | What it means |
|---|---|
| The index is loaded fully into memory | Fine for documents, not for millions of chunks |
| The index rebuilds when the spec changes | It compares file times; run `capstone index` if in doubt |
| Test drafting needs `## REQ-123` headings | Questions work on any text; drafting does not |
| The allowlist checks names | A custom model is trusted by its name, not inspected |
| Number checks are a rough signal | They cannot prove an answer is correct |

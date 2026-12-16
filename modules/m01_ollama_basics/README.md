# 🧱 Module 1 · Ollama basics

[⬅️ README](../../README.md) · [Next: Python access ➡️](../m02_python_access/README.md)

## 🎯 Goals

| By the end you can | Capstone piece |
|---|---|
| Run a model from the terminal | |
| Tune its settings | |
| Save your own version with a Modelfile | The assistant's personality and settings |

## 🧠 Concept

**Ollama** is a local server plus a command-line tool. It downloads model files, loads them into memory and answers requests on port `11434`.

```mermaid
flowchart LR
    CLI[ollama CLI] --> S[Ollama server :11434]
    PY[Your Python] --> S
    S --> F[(Model files)]
```

A **model name** looks like `family:size`, for example `ministral-3:3b`. The `3b` means about 3 billion parameters.

## ❓ Why it matters

| Local | Cloud API |
|---|---|
| 🔒 Data stays on your machine | Data is sent to a provider |
| 💸 No per-request fee | Usually billed per token |
| ✈️ Works offline after download | Needs a connection |
| 🐢 Limited by your hardware | Large models available |

## 🛠️ Try it

```bash
ollama run ministral-3:3b
```

Inside the chat:

```text
>>> /show info
>>> /set parameter temperature 0
>>> Name one kind of software test.
>>> /set parameter temperature 1.5
>>> Name one kind of software test.
>>> /bye
```

🔬 Ask the same question several times at each temperature and compare the variety.

### Your own model with a Modelfile

Create a file called `Modelfile`:

```text
FROM ministral-3:3b
PARAMETER temperature 0.2
PARAMETER num_ctx 8192
SYSTEM """You are QA Buddy. If you do not know, say that you do not know."""
```

```bash
ollama create qa-buddy -f Modelfile
ollama run qa-buddy
ollama show --modelfile qa-buddy
```

📝 This does **not** retrain the model. It saves a base model together with settings and instructions.

## ✏️ Exercise

Open `exercise.py`.

| TODO | Task | Hint |
|---|---|---|
| 1 | Write a system prompt | Include "do not know" |
| 2 | Choose temperature and context length | 0 to 0.4, at least 4096 |
| 3 | `render_modelfile` | One line per parameter |
| 4 | `create_model` | `client.create(model=..., from_=...)` |

```bash
python run.py check 1
python run.py demo 1 --mine
```

## ⚠️ Pitfalls

| Pitfall | Fix |
|---|---|
| Expecting a system prompt to guarantee behaviour | It guides; it does not enforce. Test it |
| Huge context "just in case" | It uses more memory |
| `"""` inside the system prompt | It ends the block early |

## 📝 Quiz

**1. What does `ollama ps` show?**
<details><summary>Answer</summary>Models loaded in memory, with their context size and whether they run on CPU or GPU.</details>

**2. Does `ollama create` with a Modelfile train the model?**
<details><summary>Answer</summary>No. It packages a base model with settings and a system prompt.</details>

**3. You want repeatable, factual answers. High or low temperature?**
<details><summary>Answer</summary>Low. It reduces variety, but does not by itself make answers correct.</details>

**4. Why might a long document be partly ignored?**
<details><summary>Answer</summary>It did not fit in the context window.</details>

## 🎤 Interview prompts

- When would you choose a local model over a cloud API?
- How would you explain quantisation to a product owner?
- What would you test after changing a system prompt?

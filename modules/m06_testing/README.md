# ✅ Module 6 · Testing LLM applications

[⬅️ Agents](../m05_agents/README.md) · [README](../../README.md) · [Next: Capstone ➡️](../../capstone/README.md)

## 🎯 Goals

| By the end you can | Capstone piece |
|---|---|
| Choose the right test for each layer | |
| Check generated test cases for gaps | Warnings in `tests` |
| Measure retrieval | `eval` |

## 🧠 Concept

Ordinary tests expect one exact answer. Model output varies, so test in layers.

| Layer | Question | Model needed? | Here |
|---|---|---|---|
| 🔌 Wiring | Are the right requests sent? | No, use a stand-in | `tests/` |
| 🧱 Shape | Does the reply match the schema? | Yes | Pydantic |
| 📏 Rules | Are required properties present? | Yes | `validate_suite` |
| 🔎 Retrieval | Was the right chunk found? | Embeddings | `retrieval_hit_rate` |
| 👻 Grounding | Any invented values? | Yes | `unsupported_numbers` |
| 🧑 Review | Is it actually good? | Yes | A person |

```mermaid
flowchart BT
    A[🔌 Many fast wiring tests] --> B[📏 Some rule and retrieval checks] --> C[🧑 Few human reviews]
```

## 🛠️ How

### 📏 Test properties, not wording

| ❌ Brittle | ✅ Robust |
|---|---|
| Answer equals "The link expires after 30 minutes." | Answer contains "30" |
| Exactly 3 test cases | At least one negative case |

### 🥇 Golden set

[`golden_questions.json`](../../capstone/data/golden_questions.json) lists questions with the requirement that should be found:

```text
hit rate = questions whose requirement was retrieved / all questions
```

⚠️ The sample set is tiny. It demonstrates the method; it does not prove quality.

### 🧪 The stand-in server

[`tests/fake_ollama.py`](../../tests/fake_ollama.py) answers like Ollama with scripted replies. That makes failures repeatable, including ones that are hard to get from a real model, such as an invented tool name.

## ✏️ Exercise

| TODO | Function |
|---|---|
| 1 | `validate_suite` |
| 2 | `unsupported_numbers` |
| 3 | `retrieval_hit_rate` |

```bash
python run.py check 6
python run.py capstone eval
```

## ⚠️ Pitfalls

| Pitfall | Fix |
|---|---|
| Only testing with mocks | Also run `verify` against the real model |
| Running a live check once | Run several times and track the pass rate |
| Upgrading a model without re-measuring | Re-run `verify` and `eval` |

## 📝 Quiz

**1. What does a passing stand-in test prove?**
<details><summary>Answer</summary>The code sends and handles requests correctly. It says nothing about model quality.</details>

**2. A generated suite has no negative case. What do you do?**
<details><summary>Answer</summary>Flag it for review or regenerate; do not accept it silently.</details>

**3. Can a number check prove an answer is correct?**
<details><summary>Answer</summary>No. It only catches values that are not in the source.</details>

## 🎤 Interview prompts

- What would be your release gate for an LLM feature?
- How do you report flaky model behaviour to a product owner?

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
| 🔎 Retrieval | Was the right chunk found, and near the top? | Embeddings | `retrieval_hit_rate`, `mean_reciprocal_rank`, `ndcg` |
| 👻 Grounding | Any invented values? | Yes | `unsupported_numbers` |
| ⚖️ Judge | Is the answer grounded and relevant? | Yes | `judge_answer` |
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

[`golden_questions.json`](../../capstone/data/golden_questions.json) lists questions with the requirement that should be found. Three metrics score the same retrieval, from lenient to strict about rank:

| Metric | Asks | Formula (one relevant chunk per question) |
|---|---|---|
| Hit rate | Did the right chunk appear at all? | hits ÷ questions |
| MRR | How near the top was it? | mean of 1 ÷ rank |
| nDCG | Same idea, gentler discount | mean of 1 ÷ log₂(rank + 1) |

A perfect top-1 result scores 1.0 on all three; a right answer buried lower pulls MRR and nDCG down while hit rate stays at 100%. Run them with `python run.py capstone eval`.

⚠️ The sample set is tiny. It demonstrates the method; it does not prove quality.

### ⚖️ LLM as a judge

A second model can grade an answer against the context it was given. `judge_answer` returns a typed [`Judgement`](../../forkllm/schemas.py) (grounded, relevant, score 1–5, reason), using the same structured-output trick as [module 3](../m03_langchain/README.md). Try it with `python run.py capstone judge "..."`.

⚠️ The judge is a model too, so its score is a signal, not proof. Spot-check it against human review.

### 🧪 The stand-in server

[`tests/fake_ollama.py`](../../tests/fake_ollama.py) answers like Ollama with scripted replies. That makes failures repeatable, including ones that are hard to get from a real model, such as an invented tool name.

## ✏️ Exercise

| TODO | Function |
|---|---|
| 1 | `validate_suite` |
| 2 | `unsupported_numbers` |
| 3 | `retrieval_hit_rate` |
| 4 | `mean_reciprocal_rank` |
| 5 | `ndcg` |
| 6 | `judge_answer` |

```bash
python run.py check 6
python run.py capstone eval
python run.py capstone judge "When does a password reset link expire?"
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

**4. Hit rate is 100% but MRR is 0.6. What does that tell you?**
<details><summary>Answer</summary>The right chunk is being retrieved, but often not first. Re-ranking or better chunking would help.</details>

**5. Why not trust the LLM judge's score on its own?**
<details><summary>Answer</summary>The judge is another model and can be wrong. Use it as a signal and confirm with human review.</details>

## 🎤 Interview prompts

- What would be your release gate for an LLM feature?
- How do you report flaky model behaviour to a product owner?

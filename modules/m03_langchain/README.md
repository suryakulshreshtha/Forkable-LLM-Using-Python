# 🔗 Module 3 · LangChain: prompts and structured output

[⬅️ Python access](../m02_python_access/README.md) · [README](../../README.md) · [Next: RAG ➡️](../m04_rag/README.md)

## 🎯 Goals

| By the end you can | Capstone piece |
|---|---|
| Write a reusable prompt template | |
| Get a typed Python object back, not loose text | Test-case drafting |

## 🧠 Concept

**LangChain** gives common parts (prompts, models, parsers, tools) one interface, so you can chain them with `|`.

```mermaid
flowchart LR
    I[Requirement] --> P[Prompt template] --> M[ChatOllama] --> S[TestSuite object]
```

## ❓ Why structured output?

| Free text | Structured output |
|---|---|
| "Sure! Here are some tests..." | `suite.cases[0].expected` |
| Needs fragile parsing | Validated by Pydantic |
| Hard to test | Easy to assert on |

## 🛠️ How

```python
from pydantic import BaseModel
from langchain_core.prompts import ChatPromptTemplate
from langchain_ollama import ChatOllama

class Bug(BaseModel):
    title: str
    severity: str

prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a tester."),
    ("human", "Summarise this as a bug: {report}"),
])
llm = ChatOllama(model="ministral-3:3b", temperature=0)
chain = prompt | llm.with_structured_output(Bug, method="json_schema")
bug = chain.invoke({"report": "Save button does nothing on the profile page"})
```

`method="json_schema"` sends the schema to Ollama's `format` field. This repo also writes the schema into the prompt, which Ollama's documentation recommends.

📝 The shapes used by the app are in [`forkllm/schemas.py`](../../forkllm/schemas.py).

## ✏️ Exercise

| TODO | Function | Watch out for |
|---|---|---|
| 1 | `build_prompt` | Literal `{` `}` in a template must be doubled, or passed as a variable |
| 2 | `make_llm` | Set `base_url` and `temperature=0` |
| 3 | `draft_test_cases` | Set `requirement_id` from your own data |

```bash
python run.py check 3
python run.py demo 3
```

## ⚠️ Pitfalls

| Pitfall | Fix |
|---|---|
| Valid JSON, wrong content | A schema checks shape, not truth. See module 6 |
| Parse error now and then | Retry once, then fail with a clear message |
| Huge nested schema with a small model | Keep it flat and small |

## 📝 Quiz

**1. Does a valid `TestSuite` mean the tests are correct?**
<details><summary>Answer</summary>No. Only the shape is guaranteed.</details>

**2. What does the `|` operator do here?**
<details><summary>Answer</summary>It passes the output of one step into the next.</details>

**3. Why overwrite `requirement_id` after generation?**
<details><summary>Answer</summary>The program already knows it, so there is no reason to trust a guess.</details>

## 🎤 Interview prompts

- When is a framework worth it, and when is the plain library enough?
- How would you version and review prompts in a team?

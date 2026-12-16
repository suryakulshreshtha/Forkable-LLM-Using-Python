# 🤖 Module 5 · Tools and agents

[⬅️ RAG](../m04_rag/README.md) · [README](../../README.md) · [Next: Testing ➡️](../m06_testing/README.md)

## 🎯 Goals

| By the end you can | Capstone piece |
|---|---|
| Describe a Python function as a tool | |
| Write the tool loop yourself | |
| Build the same thing as a LangChain agent | `agent` |

## 🧠 Concept

A **tool** is a function the model may ask you to run.

```mermaid
sequenceDiagram
    You->>Model: question + tool descriptions
    Model-->>You: call boundary_values(5, 120)
    You->>You: run the Python function
    You->>Model: result
    Model-->>You: final answer
```

## ❓ Why

Language models are unreliable at exact lookups and edge-case arithmetic. Code is not.

| Tool | Gives |
|---|---|
| 📄 `get_requirement` | The exact text of one requirement |
| 🔍 `search_requirements` | Ids containing a word |
| 📏 `boundary_values` | Values just inside and outside a range |

## 🛠️ How

```python
def boundary_values(minimum: int, maximum: int) -> str:
    """Give boundary-value test inputs for a whole-number range.

    Args:
        minimum: Smallest allowed value.
        maximum: Largest allowed value.
    """
    ...

response = client.chat(model="ministral-3:3b", messages=messages, tools=[boundary_values])
for call in response.message.tool_calls or []:
    print(call.function.name, call.function.arguments)
```

The **docstring matters**: it is how the model learns what the tool does.

With LangChain:

```python
from langchain.agents import create_agent

agent = create_agent(llm, tools, system_prompt="...")
result = agent.invoke({"messages": [{"role": "user", "content": "..."}]})
```

## 🛡️ Safety checklist

| Rule | In this repo |
|---|---|
| Limit the number of steps | `max_steps`, `recursion_limit` |
| Survive invented tool names | Returns "Unknown tool" |
| Survive bad arguments | Error text goes back to the model |
| Keep tools read-only unless a person approves | All three only read or calculate |

## ✏️ Exercise

| TODO | Task |
|---|---|
| 1-3 | The three tools |
| 4 | The loop |
| 5-6 | The agent |

```bash
python run.py check 5
python run.py demo 5 "Boundary values for a title of 5 to 120 characters?"
```

## ⚠️ Pitfalls

| Pitfall | Fix |
|---|---|
| Model ignores the tool | Improve the name and docstring; test with several questions |
| Numbers arrive as text | Convert with `int()` |
| A model without tool support | Choose one marked "tools" in the Ollama library |
| Giving a tool delete or send powers | Require human confirmation |

## 📝 Quiz

**1. Who runs the tool: the model or your program?**
<details><summary>Answer</summary>Your program.</details>

**2. Why cap the number of steps?**
<details><summary>Answer</summary>A model can keep asking for tools forever.</details>

**3. What is the difference between tool calling and an agent?**
<details><summary>Answer</summary>Tool calling is one request to run a function. An agent is the loop that keeps going until it can answer.</details>

## 🎤 Interview prompts

- How would you test an agent whose path can differ between runs?
- Which actions should never be available to an agent without approval?

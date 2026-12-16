# 🐍 Module 2 · Talking to the model from Python

[⬅️ Basics](../m01_ollama_basics/README.md) · [README](../../README.md) · [Next: LangChain ➡️](../m03_langchain/README.md)

## 🎯 Goals

| By the end you can | Capstone piece |
|---|---|
| Call a model three ways | |
| Stream a reply | Live answers in `ask` |

## 🧠 Concept

All three ways send JSON over HTTP to the same local server.

| Way | Looks like | Choose it when |
|---|---|---|
| 📦 `ollama` library | `client.chat(...)` | Writing new Python for Ollama |
| 🌐 REST | `POST /api/chat` | No extra packages, or another language |
| 🔁 OpenAI-compatible | `OpenAI(base_url=".../v1/")` | You already have OpenAI-style code |

## 🛠️ How

### 📦 Library

```python
import ollama

client = ollama.Client(host="http://127.0.0.1:11434")
reply = client.chat(model="ministral-3:3b",
                    messages=[{"role": "user", "content": "What is regression testing?"}])
print(reply.message.content)
```

### 🌐 REST

```bash
curl http://localhost:11434/api/chat -d '{
  "model": "ministral-3:3b",
  "messages": [{"role": "user", "content": "Hi"}],
  "stream": false
}'
```

🪟 In PowerShell use `Invoke-RestMethod`:

```powershell
$body = @{ model = "ministral-3:3b"; stream = $false
           messages = @(@{ role = "user"; content = "Hi" }) } | ConvertTo-Json -Depth 4
(Invoke-RestMethod http://localhost:11434/api/chat -Method Post -Body $body -ContentType "application/json").message.content
```

### 🔁 OpenAI-compatible

```python
from openai import OpenAI

client = OpenAI(base_url="http://localhost:11434/v1/", api_key="ollama")  # key is ignored
```

Nothing is sent to OpenAI: the library is only speaking its format to your machine.

### 🧵 Messages and memory

The server does not remember your last request. **You** resend the history:

| Role | Meaning |
|---|---|
| `system` | Standing instructions |
| `user` | The person |
| `assistant` | Earlier model replies |
| `tool` | Result of a tool (module 5) |

### 🌊 Streaming

```python
for chunk in client.chat(model="ministral-3:3b", messages=messages, stream=True):
    print(chunk.message.content, end="", flush=True)
```

## ✏️ Exercise

| TODO | Function |
|---|---|
| 1 | `ask_library` |
| 2 | `stream_library` |
| 3 | `ask_rest` |
| 4 | `ask_openai` |

```bash
python run.py check 2
python run.py demo 2 --solution
```

## ⚠️ Pitfalls

| Pitfall | Fix |
|---|---|
| Forgetting `"stream": false` in REST | You get many JSON lines instead of one |
| Expecting the model to remember | Send the history |
| No timeout on HTTP calls | Set one; local generation can be slow |
| A work proxy intercepting `localhost` | `NO_PROXY=127.0.0.1,localhost` |

## 📝 Quiz

**1. Why is `api_key="ollama"` passed to the OpenAI library?**
<details><summary>Answer</summary>The library requires a value. The local Ollama server ignores it.</details>

**2. What must you do for a follow-up question to make sense?**
<details><summary>Answer</summary>Send the earlier messages again.</details>

**3. Does streaming make the model finish sooner?**
<details><summary>Answer</summary>No. It shows the reply while it is being written, so the wait feels shorter.</details>

## 🎤 Interview prompts

- How would you test a streaming endpoint?
- What happens to your app if the model server is down?

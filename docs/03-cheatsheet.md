# ⌨️ Cheatsheet

[⬅️ Back to the README](../README.md)

## 🧰 Project runner

| Command | What it does | Needs Ollama? |
|---|---|---|
| `python run.py help` | List commands | No |
| `python run.py doctor` | Check this machine | Reports on it |
| `python run.py test` | All tests, on the solutions | No |
| `python run.py check 3` | Test your exercise for module 3 | No |
| `python run.py check 3 --solution` | Test the solution | No |
| `python run.py demo 4 "question"` | Run a module for real | Yes |
| `python run.py demo 4 --mine` | Run your version | Yes |
| `python run.py verify` | Smoke test everything | Yes |
| `python run.py build` | Build the capstone | Yes |
| `python run.py build --mine` | Build it from your code | Yes |
| `python run.py build --limit 0` | Draft tests for every requirement | Yes |

## 🎓 Capstone

| Command | What it does |
|---|---|
| `python run.py capstone ask "..."` | Answer from the spec, with sources |
| `python run.py capstone tests REQ-003` | Draft and check test cases |
| `python run.py capstone agent "..."` | Answer using tools |
| `python run.py capstone judge "..."` | Answer, then grade it with the judge model (grounded, relevant, score) |
| `python run.py capstone chat` | Keep asking. Type `exit` to leave |
| `python run.py capstone eval` | Retrieval hit rate, MRR and nDCG |
| `python run.py capstone index` | Rebuild the search index |
| `python run.py capstone --spec my.pdf ask "..."` | Use your own document |

## 🦙 Ollama CLI

| Command | What it does |
|---|---|
| `ollama pull <model>` | Download |
| `ollama run <model>` | Chat in the terminal |
| `ollama run <model> "prompt"` | One question, then exit |
| `ollama ls` | Downloaded models |
| `ollama ps` | Loaded models, context size, CPU or GPU |
| `ollama show <model>` | Model details |
| `ollama show --modelfile <model>` | The recipe behind a model |
| `ollama create <name> -f Modelfile` | Build your own |
| `ollama stop <model>` | Unload from memory |
| `ollama rm <model>` | Delete |
| `ollama serve` | Start the server without the app |

## 💬 Inside `ollama run`

Type `/?` to see the commands your version supports.

| Command | What it does |
|---|---|
| `/set parameter temperature 0.2` | Change a setting for this session |
| `/set system "You are a tester."` | Change the system prompt |
| `/show info` | Model details |
| `/save my-model` | Save the session as a new model |
| `/load my-model` | Load a model or session |
| `/clear` | Forget the conversation |
| `/bye` | Exit |
| `"""` | Start and end multi-line input |

## 🌐 HTTP endpoints (port 11434)

| Method and path | Purpose |
|---|---|
| `GET /api/version` | Server version |
| `GET /api/tags` | Downloaded models |
| `POST /api/chat` | Chat |
| `POST /api/generate` | Single prompt |
| `POST /api/embed` | Embeddings |
| `POST /api/create` | Create a model |
| `POST /v1/chat/completions` | OpenAI-compatible chat |

## 🎛️ Model parameters

| Parameter | Effect | Ollama default |
|---|---|---|
| `temperature` | Randomness | 0.8 |
| `top_k` | Limit choices to the k most likely | 40 |
| `top_p` | Limit choices by total probability | 0.9 |
| `num_predict` | Maximum tokens in the reply | -1 (no limit) |
| `num_ctx` | Context window | See note |
| `seed` | Repeatable sampling | 0 |

📝 **Context window:** Ollama's pages do not agree on the default. The [context length page](https://docs.ollama.com/context-length) says 4,096 tokens under 24 GiB of video memory, while the [Modelfile page](https://docs.ollama.com/modelfile) lists 2,048. This repo asks for 8,192. Check what you actually got with `ollama ps`.

📝 **OpenAI-compatible calls** in this repo do not set `num_ctx`, so they use the server's default.

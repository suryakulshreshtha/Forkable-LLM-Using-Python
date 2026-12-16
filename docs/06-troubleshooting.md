# 🚑 Troubleshooting

[⬅️ Back to the README](../README.md)

🩺 Start with `python run.py doctor`.

## 🧰 Setup

| Symptom | Likely cause | Fix |
|---|---|---|
| `ollama: command not found` | Terminal opened before install, or no CLI link | Open a new terminal. On macOS, reopen Ollama and accept the link |
| `python3.13: command not found` | Python not installed or not on PATH | Redo the Python step for your system |
| `Running scripts is disabled` | PowerShell execution policy | `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser` |
| `No module named ...` | Virtual environment not active | Activate it, then `python -m pip install -r requirements.txt` |

## 🦙 Ollama

| Symptom | Likely cause | Fix |
|---|---|---|
| `❌ Ollama is not answering` | App not running | Start Ollama, or run `ollama serve` |
| `❌ Missing model(s)` | Not downloaded | Run the `ollama pull` commands shown |
| Calls to localhost fail on a work laptop | A proxy is catching local traffic | Set `NO_PROXY=127.0.0.1,localhost` |
| Error creating or loading a model | Ollama is too old | Update Ollama |
| Very slow answers | Running on CPU, or memory is full | Close heavy apps, check `ollama ps`, keep the 3b model |
| Out of memory | Model or context too large | `FORKLLM_NUM_CTX=4096`, or a smaller model |
| First answer is slow, later ones faster | The model is loading | Normal. It stays loaded for 5 minutes by default |
| Garbled characters on Windows 10 | Old Windows build | Update Windows and use Windows Terminal |

## 🧠 Answers and output

| Symptom | Likely cause | Fix |
|---|---|---|
| "I don't know" but the fact is in the document | Retrieval missed it | Run `capstone eval`; adjust `chunk_size` or `k` in module 4 |
| Wrong or invented facts | Small model, weak prompt | Lower temperature, tighten the rules, try a larger approved model |
| `did not return valid JSON` | Reply did not match the schema | Run again; try a larger model |
| Agent answers without using a tool | Model chose not to | Name the requirement id in the question |
| Answers lose the start of a long input | Context window too small | Raise `FORKLLM_NUM_CTX` and check `ollama ps` |
| Scanned PDF gives no text | It contains images only | Run OCR first |

## 📜 Logs

| System | Command |
|---|---|
| 🍎 macOS | `cat ~/.ollama/logs/server.log` |
| 🪟 Windows | `explorer $env:LOCALAPPDATA\Ollama` then open `server.log` |

## 🐞 Reporting a problem

Attach `output/verify-report.md`, your operating system, and the exact command you ran. Remove anything private first.

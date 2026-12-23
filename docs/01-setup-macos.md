# 🍎 macOS setup

[⬅️ Back to the README](../README.md)

Follow the steps in order. Each one ends with a ✅ check.

---

## 📋 Before you start

| Requirement | Detail |
|---|---|
| macOS | Sonoma (14) or newer |
| Processor | Apple silicon (M series) uses CPU and GPU. Intel Macs run on CPU only, so expect slower answers |
| Memory | The default model was chosen with an 8 GB machine in mind |
| Free disk | About 3.7 GB for the two default models, plus Python packages. 10 GB free is comfortable |
| Internet | Needed for downloads only. After that everything runs locally |

---

## Step 1 · 🦙 Install Ollama

1. Download the macOS app from <https://ollama.com/download>.
2. Open `ollama.dmg` and drag **Ollama** into **Applications**.
3. Start Ollama from Applications.
4. When it offers to create the command-line link in `/usr/local/bin`, accept.

✅ **Check:** open **Terminal** (⌘ + Space, type `terminal`) and run:

```bash
ollama --version
curl http://localhost:11434/api/version
```

Both should print a version number. You need **0.13.1 or newer** for the default model, so use the latest release.

---

## Step 2 · 📥 Download the models

```bash
ollama pull ministral-3:3b     # chat and tool calling, 3.0 GB
ollama pull embeddinggemma     # embeddings for search, 622 MB
```

✅ **Check:**

```bash
ollama ls
ollama run ministral-3:3b "Say hello in one sentence."
```

---

## Step 3 · 🐍 Install Python

You need **Python 3.12 or newer**. These steps use 3.13, the version the tests were run with. Pick one option:

| Option | How |
|---|---|
| 🅰️ Homebrew | If you already use [Homebrew](https://brew.sh): `brew install python@3.13` |
| 🅱️ Official installer | Download **Python 3.13.17** from <https://www.python.org/downloads/release/python-31317/> and run it |

ℹ️ Python 3.13 now receives security fixes only, and those come as source code. 3.13.17 was the [last release with installers](https://www.python.org/downloads/release/python-31318/). Newer Python lines have installers, and the pinned packages resolve for 3.14, but the tests have not been run on it.

✅ **Check:**

```bash
python3.13 --version
```

---

## Step 4 · 📂 Get the project

| You have | Do this |
|---|---|
| A zip file | Unzip it, then `cd ~/Downloads/Forkable-LLM-Using-Python` |
| A Git fork | `git clone <your fork URL>` then `cd Forkable-LLM-Using-Python` |

No Git yet? Run `xcode-select --install`.

---

## Step 5 · 🧪 Create a virtual environment

A virtual environment keeps this project's packages separate from the rest of your Mac.

```bash
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

✅ **Check:** your prompt now starts with `(.venv)`.

> 🔁 Run `source .venv/bin/activate` again every time you open a new terminal. Type `deactivate` to leave.

---

## Step 6 · 🩺 Health check and first run

```bash
python run.py doctor     # everything should be ✅
python run.py test       # tests that need no model
python run.py verify     # smoke test against your real model
python run.py build      # build the capstone
```

📝 `verify` writes `output/verify-report.md`. Keep it: it records how your machine performed.

---

## 🎛️ Optional settings

### Project settings (read by this repo)

| Variable | Default | Meaning |
|---|---|---|
| `FORKLLM_CHAT_MODEL` | `ministral-3:3b` | Any approved chat model |
| `FORKLLM_EMBED_MODEL` | `embeddinggemma` | Embedding model; retrieval scores depend only on this |
| `FORKLLM_JUDGE_MODEL` | same as `FORKLLM_CHAT_MODEL` | Approved chat model that grades answers in `capstone judge` |
| `FORKLLM_HOST` | `http://127.0.0.1:11434` | Where Ollama listens |
| `FORKLLM_NUM_CTX` | `8192` | Context window, in tokens |
| `FORKLLM_TEMPERATURE` | `0.2` | Higher means more varied |

```bash
export FORKLLM_CHAT_MODEL=gemma4:e4b     # this terminal only
echo 'export FORKLLM_CHAT_MODEL=gemma4:e4b' >> ~/.zshrc   # every new terminal
```

### Ollama app settings

The Ollama app does not read your shell profile. Use `launchctl`, then **quit and reopen Ollama**:

```bash
launchctl setenv OLLAMA_CONTEXT_LENGTH 8192
launchctl setenv OLLAMA_NO_CLOUD 1        # turn off cloud features
```

---

## 📍 Where things live

| What | Path |
|---|---|
| Models and config | `~/.ollama` |
| Downloaded models | `~/.ollama/models` |
| Server log | `~/.ollama/logs/server.log` |
| App log | `~/.ollama/logs/app.log` |

---

## 🧹 Uninstall

1. Quit Ollama and delete it from **Applications**.
2. Remove the command link: `sudo rm /usr/local/bin/ollama`
3. To delete downloaded models too, remove `~/.ollama`. ⚠️ This cannot be undone.
4. Delete the project folder.

The full list of support folders is in the [official macOS guide](https://docs.ollama.com/macos).

➡️ Next: [Module 1](../modules/m01_ollama_basics/README.md)

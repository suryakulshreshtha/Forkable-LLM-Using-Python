# 🪟 Windows setup

[⬅️ Back to the README](../README.md)

Follow the steps in order. Each one ends with a ✅ check. Commands are for **PowerShell** unless stated.

---

## 📋 Before you start

| Requirement | Detail |
|---|---|
| Windows | Windows 10 (22H2 or newer) or Windows 11 |
| GPU | Optional. NVIDIA cards need driver 551.61 or newer |
| Memory | The default model was chosen with an 8 GB machine in mind |
| Free disk | At least 4 GB for Ollama itself, about 3.7 GB for the two default models, plus Python packages |
| Rights | The Ollama installer does not need Administrator |

💡 Use **Windows Terminal** if you have it: emoji and progress bars display properly.

---

## Step 1 · 🦙 Install Ollama

1. Download `OllamaSetup.exe` from <https://ollama.com/download>.
2. Run it. It installs into your user folder and starts in the background.

✅ **Check:** open a **new** PowerShell window:

```powershell
ollama --version
Invoke-RestMethod http://localhost:11434/api/version
```

Both should print a version number. You need **0.13.1 or newer** for the default model, so use the latest release.

---

## Step 2 · 📥 Download the models

```powershell
ollama pull ministral-3:3b     # chat and tool calling, 3.0 GB
ollama pull embeddinggemma     # embeddings for search, 622 MB
```

✅ **Check:**

```powershell
ollama ls
ollama run ministral-3:3b "Say hello in one sentence."
```

---

## Step 3 · 🐍 Install Python

You need **Python 3.12 or newer**. These steps use 3.13, the version the tests were run with.

The recommended way is the **Python install manager**:

```powershell
winget install 9NQ7512CXL7T -e
py install 3.13
```

Prefer clicking? Get "Python install manager" from the Microsoft Store or <https://www.python.org/downloads/>.

ℹ️ Python 3.13 now receives security fixes only, and those come as source code. 3.13.17 was the [last release with installers](https://www.python.org/downloads/release/python-31318/). The pinned packages also resolve for 3.14, but the tests have not been run on it.

✅ **Check** (in a new window):

```powershell
py -V:3.13 --version
```

---

## Step 4 · 📂 Get the project

| You have | Do this |
|---|---|
| A zip file | Right-click → **Extract All**, then `cd $HOME\Downloads\Forkable-LLM-Using-Python` |
| A Git fork | `git clone <your fork URL>` then `cd Forkable-LLM-Using-Python` |

No Git yet? Run `winget install --id Git.Git -e --source winget`, then open a new window.

---

## Step 5 · 🧪 Create a virtual environment

```powershell
py -V:3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

🔐 **"Running scripts is disabled on this system"?** Allow local scripts for your user, then activate again:

```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

Using **Command Prompt** instead? Activate with `.venv\Scripts\activate.bat`.

✅ **Check:** your prompt now starts with `(.venv)`.

> 🔁 Activate again every time you open a new window. Type `deactivate` to leave.

---

## Step 6 · 🩺 Health check and first run

```powershell
python run.py doctor     # everything should be ✅
python run.py test       # tests that need no model
python run.py verify     # smoke test against your real model
python run.py build      # build the capstone
```

📝 `verify` writes `output\verify-report.md`. Keep it: it records how your machine performed.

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

```powershell
$env:FORKLLM_CHAT_MODEL = "gemma4:e4b"   # this window only
setx FORKLLM_CHAT_MODEL "gemma4:e4b"     # new windows from now on
```

### Ollama app settings

1. Quit Ollama from the taskbar.
2. Search Start for **environment variables** and choose the option for your account.
3. Add variables such as `OLLAMA_CONTEXT_LENGTH`, `OLLAMA_MODELS` or `OLLAMA_NO_CLOUD` (set to `1`).
4. Start Ollama again from the Start menu.

---

## 📍 Where things live

| What | Path |
|---|---|
| Ollama program | `%LOCALAPPDATA%\Programs\Ollama` |
| Logs (`server.log`, `app.log`) | `%LOCALAPPDATA%\Ollama` |
| Downloaded models | `C:\Users\%username%\.ollama\models` |

Open the log folder:

```powershell
explorer $env:LOCALAPPDATA\Ollama
```

---

## 🧹 Uninstall

1. **Settings → Apps** → uninstall Ollama.
2. To delete downloaded models too, remove the `.ollama` folder in your user folder. ⚠️ This cannot be undone.
3. Delete the project folder.

More detail: [official Windows guide](https://docs.ollama.com/windows).

➡️ Next: [Module 1](../modules/m01_ollama_basics/README.md)

# 🍴 Fork it and make it yours

[⬅️ Back to the README](../README.md)

## 🎨 Ways to customise

| Goal | Change this |
|---|---|
| Use your own document | `python run.py capstone --spec path/to/file.md ask "..."` |
| Give the assistant a new role | `SYSTEM_PROMPT` in module 1 |
| Swap the model | `FORKLLM_CHAT_MODEL`, or the [allowlist](05-model-policy.md) |
| Compare chat models fairly | Keep `FORKLLM_EMBED_MODEL`, pin `FORKLLM_JUDGE_MODEL` ([how](../modules/m06_testing/README.md#-comparing-chat-models-fairly)) |
| Change how text is split | `chunk_size` and `overlap` in module 4 |
| Add a tool | A new function with a docstring in `make_tools` (module 5) |
| Change the test-case shape | `forkllm/schemas.py` |
| Add quality checks | `validate_suite` in module 6 |
| Measure your own documents | `capstone --spec my.md eval --golden my.json` |

💡 The app runs the reference code by default. Edit `solution.py`, or edit your `exercise.py` and add `--mine` to the command.

## ➕ Add a module

1. Create `modules/m07_name/` with `__init__.py`, `README.md`, `exercise.py` and `solution.py`.
2. Add `tests/test_m07.py`, loading code with `load("m07_name")`.
3. Add `"7": "m07_name"` to `MODULES` in `run.py`.

## 🌱 First commit

Set your identity once, then create the repository:

```bash
git config --global user.name "Your Name"
git config --global user.email "you@example.com"

git init -b main
git add .
git commit -m "Initial commit"
```

## 🚀 Publish

Create an **empty** repository named `Forkable-LLM-Using-Python` on your Git host, then:

```bash
git remote add origin <repository URL>
git push -u origin main
```

## ☑️ Before you publish

| Check | How |
|---|---|
| Tests pass | `python run.py test` |
| Lint passes | `pip install -r requirements-dev.txt`, then `ruff check .` |
| Real model works | `python run.py verify` |
| No private documents | `git status` and look at every file |
| No secrets | No `.env` files or keys |
| Licence kept | Apache 2.0: keep `LICENSE` and `NOTICE`, and state which files you changed |
| Tested-status table | Update it in the README |

## 🤖 Continuous integration

`.github/workflows/tests.yml` runs the tests on Ubuntu, macOS and Windows when you push to GitHub, and lints the code with ruff (your `exercise.py` files are left out). It needs no model.

# 🎓 Capstone · Requirements assistant

[⬅️ Module 6](../modules/m06_testing/README.md) · [README](../README.md)

## 🧩 Where each module appears

| Module | Used for |
|---|---|
| 1 🧱 | System prompt, parameters, the `qa-buddy` model |
| 2 🐍 | Streaming answers |
| 3 🔗 | Drafting test cases |
| 4 🔎 | Indexing and retrieval |
| 5 🤖 | The `agent` command |
| 6 ✅ | Gap checks, number warnings, retrieval metrics, the LLM judge |

## ▶️ Build it

```bash
python run.py build             # reference solutions
python run.py build --mine      # your exercise code
python run.py build --limit 0   # every requirement (slower)
```

## 🔎 Explore it

```bash
python run.py capstone ask "How many attachments can a ticket have?"
python run.py capstone eval                      # hit rate, MRR, nDCG
python run.py capstone judge "When does a reset link expire?"
```

## 📤 What you get in `output/`

| File | Contents |
|---|---|
| `build-report.md` | Models used, retrieval metrics (hit rate, MRR, nDCG), checks per requirement |
| `test_cases_REQ-001.md` | Test cases for people |
| `test_cases_REQ-001.json` | The same, for tools |
| `index-*.json` | The search index |

## 📄 Use your own specification

Questions work with any `.md`, `.txt` or text-based `.pdf`:

```bash
python run.py capstone --spec ~/specs/checkout.pdf ask "What happens if payment fails?"
```

Drafting test cases and the agent need headings in this form:

```markdown
## REQ-101 Payment failure
If a payment fails, the basket is kept for 30 minutes.
```

🔒 Your document stays on your machine, and so does the index in `output/`. That folder is ignored by Git.

## 🚀 Stretch goals

| Idea | Skill practised |
|---|---|
| Export test cases to CSV for a test management tool | File formats |
| Keep chat history for follow-up questions | Module 2 |
| Show the retrieved chunks with `--debug` | Observability |
| Add a web page on top | APIs and UI |
| Grow the golden set to 30 questions | Evaluation |

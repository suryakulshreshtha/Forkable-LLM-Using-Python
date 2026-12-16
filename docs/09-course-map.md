# 🗺️ Course coverage map

[⬅️ Back to the README](../README.md)

This repo was inspired by a broad 8-week LLM-engineering syllabus. That course
teaches many ideas through paid cloud APIs, rented GPUs, and models from several
makers. This project keeps a deliberately narrow path:

- 🖥️ **Local only** — everything runs through Ollama on your own machine.
- 🔑 **No API keys** — no hosted-model accounts or billing needed.
- ☁️ **No rented GPU** — nothing depends on Google Colab or Modal.
- 🧭 **Non-Chinese models only** — see the [model policy](05-model-policy.md).

So we cover the parts that fit that path well, and we are honest about the rest.
The table below maps the syllabus themes to this repo.

## ✅ Covered here

| Theme from the course | Where in this repo |
|---|---|
| Running a model locally with Ollama | [Module 1](../modules/m01_ollama_basics/README.md) |
| Modelfiles, system prompts, parameters | [Module 1](../modules/m01_ollama_basics/README.md) |
| Calling a model: library, raw HTTP/REST, OpenAI-compatible client | [Module 2](../modules/m02_python_access/README.md) |
| Streaming responses | [Module 2](../modules/m02_python_access/README.md) |
| Prompt templates and structured (JSON) output with Pydantic | [Module 3](../modules/m03_langchain/README.md) |
| RAG: chunking, embeddings, a vector store, retrieval, answering | [Module 4](../modules/m04_rag/README.md) |
| Tool calling by hand, then an agent framework | [Module 5](../modules/m05_agents/README.md) |
| Testing LLM apps; golden data | [Module 6](../modules/m06_testing/README.md) |
| **RAG evaluation: hit rate, MRR, nDCG** | [Module 6](../modules/m06_testing/README.md) ⭐ added |
| **LLM as a judge (structured verdict)** | [Module 6](../modules/m06_testing/README.md) ⭐ added |
| A worked end-to-end project | [Capstone](../capstone/README.md) |

⭐ = added in response to the syllabus you shared. The course spends a full day on
retrieval metrics and LLM-as-judge, and all of it runs locally, so it fit cleanly.

## 🔁 Covered differently (by design)

| Course approach | What we do instead | Why |
|---|---|---|
| Chroma / FAISS vector database | LangChain `InMemoryVectorStore` saved to JSON | Nothing extra to install; you can open the file and read it |
| OpenAI embeddings | EmbeddingGemma via Ollama | Keeps everything local and key-free |
| Qwen / DeepSeek open models | Mistral (France) and Gemma (USA) | [Model policy](05-model-policy.md): non-Chinese only |
| Gradio web UI | Command-line runner (`run.py`) | Smaller install, easier to test; a UI is a listed [stretch goal](../capstone/README.md) |

## 🚫 Out of scope (and why)

These are valuable, but they pull in a paid key, a rented GPU, or a different
toolchain than the local path above. The notes say what each one needs.

| Theme from the course | Needs |
|---|---|
| Hosted frontier-model APIs | Paid API keys and accounts |
| Multimodal generation (image, text-to-speech, transcription) | Cloud services or heavy local models |
| Hugging Face Transformers low-level API, quantization internals | A GPU; Ollama already serves quantized models for us |
| Tokenizer internals (tiktoken, per-model tokenizers) | Library downloads; see the [glossary](07-glossary.md) for the concepts |
| Benchmarks and public leaderboards | Live external services; model choice here is set by the [policy](05-model-policy.md) |
| Code-generation and language-porting projects | A different focus from a requirements assistant |
| Fine-tuning frontier models (supervised fine-tuning) | A paid training API |
| QLoRA fine-tuning of open models | A GPU (Colab/A100 in the course); would target Mistral/Gemma here, never Chinese models |
| Dataset curation, classic ML baselines, PyTorch neural nets | A separate data-science toolchain |
| Serverless cloud deployment (e.g. Modal) | A cloud account and billing |

## 🍴 Want to go further?

If you have a key or a GPU and want to add one of the out-of-scope themes, the
[forking guide](08-forking-guide.md) shows how to add a module. Keep secrets in a
`.env` file (already git-ignored) and keep the model policy in mind.

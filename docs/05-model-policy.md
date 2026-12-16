# 🧭 Model policy

[⬅️ Back to the README](../README.md)

## The rules

| # | Rule | Enforced by |
|---|---|---|
| 1 | Only models on the allowlist are used | `forkllm/config.py` |
| 2 | No Chinese-developed models are on the allowlist | Review of every addition |
| 3 | No cloud models: your data stays on your machine | Any name containing `cloud` is refused |

## ✅ Approved

| Model | Maker | Licence |
|---|---|---|
| `ministral-3:3b`, `ministral-3:8b` | Mistral AI (France) | Apache 2.0 |
| `gemma4:e2b`, `gemma4:e4b` | Google (USA) | Apache 2.0 |
| `embeddinggemma` | Google (USA) | Gemma Terms of Use |

## 🆕 Newer release, not adopted yet

Google has published [EmbeddingGemma 2](https://ollama.com/library/embeddinggemma-2) under Apache 2.0. This repo stays on `embeddinggemma`, because the code and its search prefixes were written for that version. To switch, follow "Adding a model" below, check the new model card for its prompt format, then compare `capstone eval` results.

## 🧬 Look at lineage, not only the maker

A model from a non-Chinese company may still be trained on the output of Chinese models. Example: NVIDIA's documentation for **Nemotron 3 Nano 4B** says it was [improved using Qwen](https://developer.download.nvidia.com/assets/ace/model_card/Nemotron_3_Nano_4B.pdf), and lists [DeepSeek and Qwen among its synthetic data sources](https://huggingface.co/nvidia/NVIDIA-Nemotron-3-Nano-4B-BF16). It is therefore not on the list.

## ⚠️ What has not been checked

| Item | Status |
|---|---|
| Training data of the Mistral and Google models | Not audited |
| Country of origin of Python package maintainers, including indirect dependencies | Not audited |

If your organisation requires either, do that review before relying on this repo.

## ➕ Adding a model

1. Read the model card: maker, base model, training data, licence.
2. Confirm it supports **tools** if you want modules 5 and the agent to work.
3. Add it to `APPROVED_MODELS` in `forkllm/config.py`.
4. Add it to the table above and in the README.
5. Run `python run.py test`, then `verify` with the new model selected.

## 🔒 Turning off Ollama cloud features

Set `OLLAMA_NO_CLOUD=1`, or add `{"disable_ollama_cloud": true}` to `~/.ollama/server.json`, then restart Ollama.

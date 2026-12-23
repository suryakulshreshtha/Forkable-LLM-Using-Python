"""Settings and the model allowlist.

Every module reads its configuration from here, so changing a model is a
one-line job.
"""
from __future__ import annotations

import os
from collections.abc import Mapping
from dataclasses import dataclass


@dataclass(frozen=True)
class ModelInfo:
    maker: str
    kind: str       # "chat" or "embedding"
    download: str   # size listed in the Ollama library (December 2026)


# The only models this project will talk to. See docs/05-model-policy.md.
APPROVED_MODELS: dict[str, ModelInfo] = {
    "ministral-3:3b": ModelInfo("Mistral AI (France)", "chat", "3.0 GB"),
    "ministral-3:8b": ModelInfo("Mistral AI (France)", "chat", "6.0 GB"),
    "gemma4:e2b": ModelInfo("Google (USA)", "chat", "4.6-7.5 GB"),
    "gemma4:e4b": ModelInfo("Google (USA)", "chat", "6.6-9.5 GB"),
    "embeddinggemma": ModelInfo("Google (USA)", "embedding", "622 MB"),
}

# Models you build yourself (module 01). Each one names an approved base.
CUSTOM_MODELS: dict[str, str] = {"qa-buddy": "ministral-3:3b"}

DEFAULT_HOST = "http://127.0.0.1:11434"
DEFAULT_CHAT_MODEL = "ministral-3:3b"
DEFAULT_EMBED_MODEL = "embeddinggemma"


class ModelNotAllowed(ValueError):
    """Raised when a model is not on the allowlist."""


def normalise(name: str) -> str:
    """'EmbeddingGemma:latest' and 'embeddinggemma' are the same model."""
    return name.strip().lower().removesuffix(":latest")


def require_approved(name: str, kind: str | None = None) -> str:
    """Return the tidy model name, or raise ModelNotAllowed."""
    clean = normalise(name)
    if "cloud" in clean:
        raise ModelNotAllowed(
            f"🚫 '{name}' is a cloud model. It would send your data off this machine."
        )
    info = APPROVED_MODELS.get(CUSTOM_MODELS.get(clean, clean))
    if info is None:
        allowed = ", ".join(sorted(APPROVED_MODELS) + sorted(CUSTOM_MODELS))
        raise ModelNotAllowed(f"🚫 '{name}' is not an approved model. Approved: {allowed}")
    if kind and info.kind != kind:
        raise ModelNotAllowed(f"🚫 '{name}' is a {info.kind} model, but a {kind} model is needed.")
    return clean


@dataclass(frozen=True)
class Settings:
    host: str
    chat_model: str
    embed_model: str
    num_ctx: int
    temperature: float
    judge_model: str  # grades answers (module 6); the chat model unless you pick another


def load_settings(env: Mapping[str, str] | None = None) -> Settings:
    """Read FORKLLM_* environment variables, falling back to safe defaults."""
    env = os.environ if env is None else env
    chat_model = require_approved(env.get("FORKLLM_CHAT_MODEL", DEFAULT_CHAT_MODEL), "chat")
    return Settings(
        host=env.get("FORKLLM_HOST", DEFAULT_HOST).rstrip("/"),
        chat_model=chat_model,
        embed_model=require_approved(env.get("FORKLLM_EMBED_MODEL", DEFAULT_EMBED_MODEL), "embedding"),
        num_ctx=int(env.get("FORKLLM_NUM_CTX", "8192")),
        temperature=float(env.get("FORKLLM_TEMPERATURE", "0.2")),
        judge_model=require_approved(env.get("FORKLLM_JUDGE_MODEL", chat_model), "chat"),
    )

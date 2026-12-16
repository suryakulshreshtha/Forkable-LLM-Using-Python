"""Create an Ollama client and fail early with a helpful message."""
from __future__ import annotations

import httpx
import ollama

from forkllm.config import CUSTOM_MODELS, Settings, normalise


class SetupError(RuntimeError):
    """Something on this machine is not ready yet. The message says what to do."""


def make_client(settings: Settings) -> ollama.Client:
    return ollama.Client(host=settings.host)


def installed_models(client: ollama.Client) -> set[str]:
    return {normalise(item.model) for item in client.list().models}


def preflight(settings: Settings, client: ollama.Client | None = None) -> None:
    """Check that Ollama is running and that both models are downloaded."""
    client = client or make_client(settings)
    try:
        have = installed_models(client)
    except (ConnectionError, httpx.HTTPError, ollama.ResponseError) as exc:
        raise SetupError(
            f"❌ Ollama is not answering at {settings.host}.\n"
            "   Start the Ollama app (or run 'ollama serve'), then try again."
        ) from exc
    missing = [m for m in (settings.chat_model, settings.embed_model) if m not in have]
    custom = [name for name in missing if name in CUSTOM_MODELS]
    if custom:  # built on this machine, so it cannot be pulled
        raise SetupError(
            f"❌ {custom[0]} has not been created yet.\n"
            "   Unset FORKLLM_CHAT_MODEL, run 'python run.py demo 1', then set it again."
        )
    if missing:
        commands = "\n".join(f"   ollama pull {name}" for name in missing)
        raise SetupError(f"❌ Missing model(s). Run:\n{commands}")

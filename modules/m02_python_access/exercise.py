"""Module 02 exercise: one question, three ways to ask it.

Fill in every TODO, then run:  python run.py check 2
"""
from __future__ import annotations

import json
import urllib.request
from collections.abc import Iterator

import ollama
from openai import OpenAI

from forkllm.client import make_client, preflight
from forkllm.config import load_settings, require_approved


def ask_library(client: ollama.Client, model: str, prompt: str) -> str:
    """Way 1: the official 'ollama' Python library. Return the answer text."""
    require_approved(model, "chat")
    # TODO 1 (hint: client.chat(model=..., messages=[...]).message.content)
    raise NotImplementedError("✏️ TODO 1: ask_library")


def stream_library(client: ollama.Client, model: str, messages: list[dict], options: dict | None = None) -> Iterator[str]:
    """Yield the answer piece by piece."""
    require_approved(model, "chat")
    # TODO 2 (hint: pass stream=True, loop over chunks, yield non-empty content)
    raise NotImplementedError("✏️ TODO 2: stream_library")


def ask_rest(host: str, model: str, prompt: str) -> str:
    """Way 2: POST to {host}/api/chat with "stream": false."""
    require_approved(model, "chat")
    # TODO 3 (hint: urllib.request.Request + urlopen + json.load)
    raise NotImplementedError("✏️ TODO 3: ask_rest")


def ask_openai(host: str, model: str, prompt: str) -> str:
    """Way 3: the OpenAI library with base_url={host}/v1/ and any api_key."""
    require_approved(model, "chat")
    # TODO 4
    raise NotImplementedError("✏️ TODO 4: ask_openai")


def main() -> None:
    settings = load_settings()
    preflight(settings)
    print(ask_library(make_client(settings), settings.chat_model, "What is a smoke test?"))


if __name__ == "__main__":
    main()

"""Module 02: one question, three ways to ask it."""
from __future__ import annotations

import json
import sys
import urllib.request
from collections.abc import Iterator

import ollama
from openai import OpenAI

from forkllm.client import make_client, preflight
from forkllm.config import load_settings, require_approved


def ask_library(client: ollama.Client, model: str, prompt: str) -> str:
    """Way 1: the official 'ollama' Python library."""
    require_approved(model, "chat")
    response = client.chat(model=model, messages=[{"role": "user", "content": prompt}])
    return response.message.content or ""


def stream_library(client: ollama.Client, model: str, messages: list[dict], options: dict | None = None) -> Iterator[str]:
    """Yield the answer piece by piece, as the model writes it."""
    require_approved(model, "chat")
    for chunk in client.chat(model=model, messages=messages, options=options, stream=True):
        if chunk.message.content:
            yield chunk.message.content


def ask_rest(host: str, model: str, prompt: str) -> str:
    """Way 2: plain HTTP, using only the standard library."""
    require_approved(model, "chat")
    payload = {"model": model, "messages": [{"role": "user", "content": prompt}], "stream": False}
    request = urllib.request.Request(
        f"{host}/api/chat",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(request, timeout=600) as response:
        return json.load(response)["message"]["content"]


def ask_openai(host: str, model: str, prompt: str) -> str:
    """Way 3: the OpenAI library pointed at your own machine."""
    require_approved(model, "chat")
    client = OpenAI(base_url=f"{host}/v1/", api_key="ollama")  # key is required but ignored
    completion = client.chat.completions.create(model=model, messages=[{"role": "user", "content": prompt}])
    return completion.choices[0].message.content or ""


def main() -> None:
    settings = load_settings()
    client = make_client(settings)
    preflight(settings, client)
    prompt = " ".join(sys.argv[1:]) or "In two sentences, what is a smoke test?"
    print(f"❓ {prompt}\n")
    print("📦 Library:", ask_library(client, settings.chat_model, prompt), "\n")
    print("🌐 REST:   ", ask_rest(settings.host, settings.chat_model, prompt), "\n")
    print("🔁 OpenAI: ", ask_openai(settings.host, settings.chat_model, prompt), "\n")
    print("🌊 Stream:  ", end="")
    for piece in stream_library(client, settings.chat_model, [{"role": "user", "content": prompt}]):
        print(piece, end="", flush=True)
    print()


if __name__ == "__main__":
    main()

"""Module 01 exercise: build your own model on top of an approved base.

Fill in every TODO, then run:  python run.py check 1
"""
from __future__ import annotations

import ollama

from forkllm.client import make_client, preflight
from forkllm.config import load_settings, require_approved

# TODO 1: write a system prompt of two or three sentences.
# It must tell the model to say "do not know" when information is missing.
SYSTEM_PROMPT = ""

# TODO 2: choose a low temperature (0 to 0.4) and a context length of at least 4096.
PARAMETERS: dict = {}


def render_modelfile(base: str, system: str, parameters: dict) -> str:
    """Return the text of a Modelfile.

    Line 1:      FROM <base>
    Then:        PARAMETER <name> <value>   (one line per entry)
    Last:        SYSTEM \"\"\"<system>\"\"\"
    Reject a base that is not approved, and a system prompt containing \"\"\".
    """
    # TODO 3 (hint: require_approved(base, "chat") does the first check for you)
    raise NotImplementedError("✏️ TODO 3: render_modelfile")


def create_model(client: ollama.Client, name: str, base: str, system: str, parameters: dict) -> str:
    """Create the model through the API and return Ollama's status text."""
    # TODO 4 (hint: client.create(model=..., from_=..., system=..., parameters=...))
    raise NotImplementedError("✏️ TODO 4: create_model")


def main() -> None:
    settings = load_settings()
    preflight(settings)
    print(render_modelfile(settings.chat_model, SYSTEM_PROMPT, PARAMETERS))
    print(create_model(make_client(settings), "qa-buddy", settings.chat_model, SYSTEM_PROMPT, PARAMETERS))


if __name__ == "__main__":
    main()

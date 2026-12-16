"""Module 01: build your own model on top of an approved base."""
from __future__ import annotations

import ollama

from forkllm.client import SetupError, make_client
from forkllm.config import load_settings, require_approved

SYSTEM_PROMPT = (
    "You are QA Buddy, a careful assistant for software teams. "
    "Use only the information you are given. "
    "If the information is missing, say that you do not know."
)

PARAMETERS = {"temperature": 0.2, "num_ctx": 8192}


def render_modelfile(base: str, system: str, parameters: dict) -> str:
    """Return the text of a Modelfile."""
    require_approved(base, "chat")
    if '"""' in system:
        raise ValueError('The system prompt must not contain """')
    lines = [f"FROM {base}"]
    lines += [f"PARAMETER {key} {value}" for key, value in parameters.items()]
    lines.append(f'SYSTEM """{system}"""')
    return "\n".join(lines) + "\n"


def create_model(client: ollama.Client, name: str, base: str, system: str, parameters: dict) -> str:
    """Create the model through the API and return Ollama's status text."""
    require_approved(base, "chat")
    require_approved(name)
    response = client.create(model=name, from_=base, system=system, parameters=parameters)
    return response.status or ""


def main() -> None:
    settings = load_settings()
    print("📄 Modelfile:\n")
    print(render_modelfile(settings.chat_model, SYSTEM_PROMPT, PARAMETERS))
    try:
        status = create_model(make_client(settings), "qa-buddy", settings.chat_model, SYSTEM_PROMPT, PARAMETERS)
    except (ConnectionError, ollama.ResponseError) as exc:
        raise SetupError(f"❌ Could not create the model. Is Ollama running? ({exc})") from exc
    print(f"✅ qa-buddy: {status}")
    print("👉 Try it: ollama run qa-buddy")


if __name__ == "__main__":
    main()

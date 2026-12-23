"""Shared test fixtures. No test here needs a real Ollama install."""
from __future__ import annotations

import os

import pytest

from forkllm.config import load_settings
from tests.fake_ollama import FakeOllama

# Never route calls to the local stand-in through a corporate or system proxy.
os.environ["NO_PROXY"] = os.environ["no_proxy"] = "127.0.0.1,localhost"


@pytest.fixture
def fake(monkeypatch):
    with FakeOllama() as server:
        for name in ("FORKLLM_CHAT_MODEL", "FORKLLM_EMBED_MODEL", "FORKLLM_JUDGE_MODEL", "FORKLLM_NUM_CTX",
                     "FORKLLM_TEMPERATURE"):
            monkeypatch.delenv(name, raising=False)
        monkeypatch.setenv("FORKLLM_HOST", server.url)
        yield server


@pytest.fixture
def settings(fake):
    return load_settings()

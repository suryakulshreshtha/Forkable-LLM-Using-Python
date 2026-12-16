import pytest

from forkllm.client import make_client
from forkllm.config import ModelNotAllowed
from forkllm.loader import load

MODEL = "ministral-3:3b"


@pytest.fixture
def part():
    return load("m02_python_access")


def test_library(part, fake, settings):
    assert "ping" in part.ask_library(make_client(settings), MODEL, "ping")


def test_stream_yields_pieces(part, fake, settings):
    pieces = list(part.stream_library(make_client(settings), MODEL, [{"role": "user", "content": "one two three"}]))
    assert len(pieces) > 1
    assert "one two three" in "".join(pieces)


def test_rest(part, fake, settings):
    assert "ping" in part.ask_rest(settings.host, MODEL, "ping")
    assert fake.sent("/api/chat")[0]["stream"] is False


def test_openai_compatible(part, fake, settings):
    assert "ping" in part.ask_openai(settings.host, MODEL, "ping")
    assert fake.sent("/v1/chat/completions")


def test_cloud_models_are_blocked(part, fake, settings):
    with pytest.raises(ModelNotAllowed):
        part.ask_library(make_client(settings), "gemma4:cloud", "ping")
    assert not fake.requests, "nothing may be sent for a blocked model"

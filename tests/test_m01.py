import pytest

from forkllm.client import make_client
from forkllm.config import ModelNotAllowed
from forkllm.loader import load


@pytest.fixture
def part():
    return load("m01_ollama_basics")


def test_persona_and_parameters(part):
    assert "do not know" in part.SYSTEM_PROMPT.lower()
    assert 0 <= part.PARAMETERS["temperature"] <= 0.4
    assert part.PARAMETERS["num_ctx"] >= 4096


def test_modelfile_layout(part):
    text = part.render_modelfile("ministral-3:3b", "Be brief.", {"temperature": 0.1})
    lines = text.strip().splitlines()
    assert lines[0] == "FROM ministral-3:3b"
    assert "PARAMETER temperature 0.1" in lines
    assert lines[-1] == 'SYSTEM """Be brief."""'


def test_modelfile_rejects_unapproved_base(part):
    with pytest.raises(ModelNotAllowed):
        part.render_modelfile("some-other-model:7b", "Hi", {})


def test_modelfile_rejects_triple_quotes(part):
    with pytest.raises(ValueError):
        part.render_modelfile("ministral-3:3b", 'say """ now', {})


def test_create_model_calls_the_api(part, fake, settings):
    status = part.create_model(make_client(settings), "qa-buddy", "ministral-3:3b", "Be brief.", {"temperature": 0.1})
    assert status == "success"
    sent = fake.sent("/api/create")[0]
    assert sent["model"] == "qa-buddy"
    assert sent["from"] == "ministral-3:3b"
    assert sent["system"] == "Be brief."

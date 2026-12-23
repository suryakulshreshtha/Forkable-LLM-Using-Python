"""Keep the model policy and the documentation honest."""
import re
from pathlib import Path

import pytest

from forkllm.config import (
    APPROVED_MODELS,
    CUSTOM_MODELS,
    ModelNotAllowed,
    load_settings,
    require_approved,
)

ROOT = Path(__file__).resolve().parent.parent
DOCS = [p for p in ROOT.rglob("*.md") if not {".venv", "output", ".pytest_cache"} & set(p.parts)]


@pytest.mark.parametrize(
    "name", ["qwen3:8b", "qwen3-embedding", "deepseek-r1:8b", "glm-4", "kimi-k2", "bge-m3",
             "nemotron-3-nano:4b", "gemma4:cloud", "anything-else"],
)
def test_unapproved_models_are_refused(name):
    with pytest.raises(ModelNotAllowed):
        require_approved(name)


def test_latest_tag_is_accepted():
    assert require_approved("EmbeddingGemma:latest") == "embeddinggemma"


def test_wrong_kind_is_refused():
    with pytest.raises(ModelNotAllowed):
        load_settings({"FORKLLM_CHAT_MODEL": "embeddinggemma"})


def test_judge_defaults_to_the_chat_model():
    assert load_settings({}).judge_model == "ministral-3:3b"
    assert load_settings({"FORKLLM_CHAT_MODEL": "gemma4:e2b"}).judge_model == "gemma4:e2b"


def test_judge_and_embeddings_stay_fixed_while_the_chat_model_changes():
    for chat in ("ministral-3:3b", "gemma4:e2b"):
        settings = load_settings({"FORKLLM_CHAT_MODEL": chat, "FORKLLM_JUDGE_MODEL": "gemma4:e4b"})
        assert (settings.chat_model, settings.judge_model, settings.embed_model) == (
            chat, "gemma4:e4b", "embeddinggemma"
        )


@pytest.mark.parametrize("judge", ["embeddinggemma", "qwen3:8b", "gemma4:cloud"])
def test_judge_must_be_an_approved_chat_model(judge):
    with pytest.raises(ModelNotAllowed):
        load_settings({"FORKLLM_JUDGE_MODEL": judge})


def test_allowlist_is_consistent():
    assert {info.maker for info in APPROVED_MODELS.values()} == {"Mistral AI (France)", "Google (USA)"}
    assert all(base in APPROVED_MODELS for base in CUSTOM_MODELS.values())


@pytest.mark.parametrize("doc", DOCS, ids=lambda p: str(p.relative_to(ROOT)))
def test_docs_only_pull_approved_models(doc):
    for name in re.findall(r"ollama (?:pull|run) ([a-z][\w.:-]*)", doc.read_text(encoding="utf-8")):
        require_approved(name)


@pytest.mark.parametrize("doc", DOCS, ids=lambda p: str(p.relative_to(ROOT)))
def test_relative_links_resolve(doc):
    for target in re.findall(r"\]\((?!https?:|#|<)([^)\s]+)\)", doc.read_text(encoding="utf-8")):
        assert (doc.parent / target.split("#")[0]).exists(), f"{doc.name}: broken link {target}"

import pytest
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_ollama import ChatOllama

from forkllm.loader import load
from forkllm.spec import SAMPLE_SPEC


@pytest.fixture
def part():
    return load("m04_rag")


@pytest.fixture
def store(part, settings):
    chunks = part.split_document(part.load_document(SAMPLE_SPEC), SAMPLE_SPEC.name)
    return part.build_store(chunks, part.make_embeddings(settings))


def test_cosine(part):
    assert part.cosine_similarity([1, 0], [1, 0]) == pytest.approx(1.0)
    assert part.cosine_similarity([1, 0], [0, 1]) == pytest.approx(0.0)
    assert part.cosine_similarity([0, 0], [1, 1]) == 0.0


def test_chunks(part):
    chunks = part.split_document(part.load_document(SAMPLE_SPEC), "spec.md")
    assert len(chunks) >= 4
    assert all(len(c.page_content) <= 300 for c in chunks)
    assert chunks[0].metadata == {"source": "spec.md", "chunk": 1}


def test_prefixes_are_sent(part, fake, store):
    part.retrieve(store, "lockout")
    inputs = [text for body in fake.sent("/api/embed") for text in body["input"]]
    assert any(t.startswith("title: none | text: ") for t in inputs)
    assert any(t.startswith("task: search result | query: ") for t in inputs)


def test_retrieval_finds_the_right_section(part, store):
    found = part.retrieve(store, "When does a password reset link expire?", k=2)
    assert any("REQ-003" in c.page_content for c in found)


def test_rules_guard_against_injection_and_guessing(part):
    rules = part.RULES.lower()
    assert "context" in rules and part.NO_ANSWER.lower() in rules and "data" in rules


def test_answer_with_sources(part, fake, settings, store):
    llm = ChatOllama(model=settings.chat_model, base_url=settings.host)
    text, sources = part.answer(llm, store, "How long are audit records kept?")
    assert text and sources and all("#" in s for s in sources)
    assert "<context>" in fake.sent("/api/chat")[-1]["messages"][-1]["content"]


def test_empty_store_does_not_guess(part, settings):
    empty = InMemoryVectorStore(part.make_embeddings(settings))
    llm = ChatOllama(model=settings.chat_model, base_url=settings.host)
    assert part.answer(llm, empty, "anything") == (part.NO_ANSWER, [])

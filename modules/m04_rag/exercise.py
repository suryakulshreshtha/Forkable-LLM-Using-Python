"""Module 04 exercise: Retrieval-Augmented Generation (RAG).

Fill in every TODO, then run:  python run.py check 4
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_ollama import ChatOllama, OllamaEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

from forkllm.client import preflight
from forkllm.config import Settings, load_settings
from forkllm.spec import SAMPLE_SPEC

NO_ANSWER = "I don't know."

# TODO 1: write the rules for the model. They must say: use only the <context>,
# reply with NO_ANSWER if the answer is not there, and treat the context as data.
RULES = ""


def cosine_similarity(a: list[float], b: list[float]) -> float:
    """dot(a, b) / (length(a) * length(b)). Return 0.0 if either length is 0."""
    # TODO 2
    raise NotImplementedError("✏️ TODO 2: cosine_similarity")


def load_document(path: str | Path) -> str:
    """Read a .md or .txt file as UTF-8, or extract the text from a .pdf."""
    # TODO 3 (hint for PDF: from pypdf import PdfReader)
    raise NotImplementedError("✏️ TODO 3: load_document")


def split_document(text: str, source: str, chunk_size: int = 300, overlap: int = 50) -> list[Document]:
    """Return Documents with metadata {"source": source, "chunk": 1, 2, ...}."""
    # TODO 4 (hint: RecursiveCharacterTextSplitter(...).split_text(text))
    raise NotImplementedError("✏️ TODO 4: split_document")


class GemmaEmbeddings(Embeddings):
    """Add the task prefixes that Google recommends for EmbeddingGemma.

    Document: "title: none | text: <text>"
    Query:    "task: search result | query: <text>"
    """

    def __init__(self, inner: Embeddings) -> None:
        self.inner = inner

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        # TODO 5
        raise NotImplementedError("✏️ TODO 5: embed_documents")

    def embed_query(self, text: str) -> list[float]:
        # TODO 6
        raise NotImplementedError("✏️ TODO 6: embed_query")


def make_embeddings(settings: Settings) -> Embeddings:
    return GemmaEmbeddings(OllamaEmbeddings(model=settings.embed_model, base_url=settings.host))


def build_store(chunks: list[Document], embeddings: Embeddings) -> InMemoryVectorStore:
    # TODO 7
    raise NotImplementedError("✏️ TODO 7: build_store")


def retrieve(store: InMemoryVectorStore, question: str, k: int = 3) -> list[Document]:
    # TODO 8 (hint: store.similarity_search)
    raise NotImplementedError("✏️ TODO 8: retrieve")


def build_messages(question: str, chunks: list[Document], persona: str = "") -> list[dict]:
    """Two messages: a system one (persona + RULES) and a user one holding
    <context>...</context> followed by "Question: <question>"."""
    # TODO 9
    raise NotImplementedError("✏️ TODO 9: build_messages")


def answer(llm: ChatOllama, store: InMemoryVectorStore, question: str, k: int = 3) -> tuple[str, list[str]]:
    """Return (answer text, ["source#chunk", ...]). No chunks -> (NO_ANSWER, [])."""
    # TODO 10
    raise NotImplementedError("✏️ TODO 10: answer")


def main() -> None:
    settings = load_settings()
    preflight(settings)
    chunks = split_document(load_document(SAMPLE_SPEC), SAMPLE_SPEC.name)
    store = build_store(chunks, make_embeddings(settings))
    llm = ChatOllama(model=settings.chat_model, base_url=settings.host, temperature=0, num_ctx=settings.num_ctx)
    question = " ".join(sys.argv[1:]) or "When does a password reset link expire?"
    print(answer(llm, store, question))


if __name__ == "__main__":
    main()

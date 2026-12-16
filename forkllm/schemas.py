"""The shape of the data we ask the model to return."""
from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class TestCase(BaseModel):
    __test__ = False  # tells pytest this is not a test class

    id: str = Field(description="Short id such as TC-001")
    title: str
    type: Literal["positive", "negative", "boundary"]
    steps: list[str]
    expected: str


class TestSuite(BaseModel):
    __test__ = False

    requirement_id: str
    cases: list[TestCase]


class Judgement(BaseModel):
    """An LLM-as-judge verdict on one answer (see module 6)."""

    grounded: bool = Field(description="True only if the answer is fully supported by the context")
    relevant: bool = Field(description="True if the answer actually addresses the question")
    score: int = Field(ge=1, le=5, description="Overall quality, 1 (poor) to 5 (excellent)")
    reason: str = Field(description="One sentence explaining the score")

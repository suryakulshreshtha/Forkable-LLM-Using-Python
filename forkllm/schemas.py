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

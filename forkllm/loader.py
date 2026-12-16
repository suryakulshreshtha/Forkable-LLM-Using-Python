"""Load either your exercise code or the reference solution for a module."""
from __future__ import annotations

import importlib
import os
from types import ModuleType


def load(module_name: str) -> ModuleType:
    """load("m04_rag") imports modules/m04_rag/<solution|exercise>.py."""
    variant = os.environ.get("FORKLLM_VARIANT", "solution")
    if variant not in {"solution", "exercise"}:
        raise ValueError("FORKLLM_VARIANT must be 'solution' or 'exercise'")
    return importlib.import_module(f"modules.{module_name}.{variant}")

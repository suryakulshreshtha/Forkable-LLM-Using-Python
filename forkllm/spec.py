"""Read requirements written as '## REQ-001 Title' sections."""
from __future__ import annotations

import re
from pathlib import Path

SAMPLE_SPEC = Path(__file__).resolve().parent.parent / "capstone" / "data" / "sample_spec.md"

_HEADING = re.compile(r"^##\s+(REQ-\d+)\s*(.*)$", re.MULTILINE)


def parse_requirements(text: str) -> dict[str, str]:
    """Return {'REQ-001': 'Sign in. A user signs in with ...', ...}."""
    matches = list(_HEADING.finditer(text))
    requirements: dict[str, str] = {}
    for index, match in enumerate(matches):
        end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
        body = " ".join(text[match.end():end].split())
        title = match.group(2).strip()
        requirements[match.group(1)] = f"{title}. {body}".strip(". ") + "."
    return requirements

from __future__ import annotations

import re

IMPORT_PATTERN = re.compile(r"^\s*import\s+(?:static\s+)?([^;]+);")


def analyze(file_path: str) -> list[str]:
    """
    Extract Java import dependencies.
    """
    dependencies: list[str] = []
    try:
        with open(file_path, "r", encoding="utf-8", errors="ignore") as file:
            for raw_line in file:
                match = IMPORT_PATTERN.match(raw_line)
                if match:
                    dependencies.append(f"import {match.group(1)}")
    except OSError:
        return []
    return dependencies

from __future__ import annotations

import re

RUST_USE_PATTERN = re.compile(r"^\s*(?:pub\s+)?use\s+([^;]+);", re.MULTILINE)
RUST_MOD_PATTERN = re.compile(r"^\s*(?:pub\s+)?mod\s+([A-Za-z0-9_]+);", re.MULTILINE)


def _strip_comments(content: str) -> str:
    content = re.sub(r"/\*.*?\*/", "", content, flags=re.DOTALL)
    content = re.sub(r"//.*$", "", content, flags=re.MULTILINE)
    return content


def analyze(file_path: str) -> list[str]:
    """
    Extract Rust module and crate dependencies from 'use' and 'mod' declarations.
    """
    dependencies: list[str] = []
    try:
        with open(file_path, "r", encoding="utf-8", errors="ignore") as file:
            content = file.read()

        cleaned = _strip_comments(content)
        for match in RUST_USE_PATTERN.finditer(cleaned):
            use_path = match.group(1).strip()
            dependencies.append(use_path)

        for match in RUST_MOD_PATTERN.finditer(cleaned):
            mod_name = match.group(1).strip()
            dependencies.append(f"mod::{mod_name}")
    except OSError:
        return []
    return dependencies


from __future__ import annotations

import re

CPP_INCLUDE_PATTERN = re.compile(r'^\s*#\s*include\s*[<"]([^>"]+)[>"]', re.MULTILINE)


def _strip_comments(content: str) -> str:
    content = re.sub(r"/\*.*?\*/", "", content, flags=re.DOTALL)
    content = re.sub(r"//.*$", "", content, flags=re.MULTILINE)
    return content


def analyze(file_path: str) -> list[str]:
    """
    Extract C/C++ header include dependencies.
    """
    dependencies: list[str] = []
    try:
        with open(file_path, "r", encoding="utf-8", errors="ignore") as file:
            content = file.read()

        cleaned = _strip_comments(content)
        for match in CPP_INCLUDE_PATTERN.finditer(cleaned):
            dependencies.append(match.group(1).strip())
    except OSError:
        return []
    return dependencies


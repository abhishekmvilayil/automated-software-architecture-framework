from __future__ import annotations

import re

DEPENDENCY_PATTERNS = (
    re.compile(r"\bfrom\s+['\"]([^'\"]+)['\"]"),
    re.compile(r"\bimport\s*\(\s*['\"]([^'\"]+)['\"]\s*\)"),
    re.compile(r"\bimport\s+(?:type\s+)?['\"]([^'\"]+)['\"]"),
    re.compile(r"\brequire\s*\(\s*['\"]([^'\"]+)['\"]\s*\)"),
    re.compile(r"\bexport\s+[^;]*?\bfrom\s+['\"]([^'\"]+)['\"]"),
)


def _strip_comments(content: str) -> str:
    content = re.sub(r"/\*.*?\*/", "", content, flags=re.DOTALL)
    content = re.sub(r"//.*$", "", content, flags=re.MULTILINE)
    return content


def analyze(file_path: str) -> list[str]:
    """
    Extract JavaScript/TypeScript dependencies from static imports,
    multi-line imports, exports, dynamic imports, and require calls.
    """
    dependencies: list[str] = []
    try:
        with open(file_path, "r", encoding="utf-8", errors="ignore") as file:
            content = file.read()
        cleaned = _strip_comments(content)
        for pattern in DEPENDENCY_PATTERNS:
            for match in pattern.finditer(cleaned):
                dependencies.append(match.group(1))
    except OSError:
        return []
    return dependencies



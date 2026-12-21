from __future__ import annotations

import re

PHP_DEP_PATTERNS = (
    re.compile(
        r"(?:require|require_once|include|include_once)\s*\(?\s*__DIR__\s*\.\s*['\"]/?([^'\"]+)['\"]"
    ),
    re.compile(r"(?:require|require_once|include|include_once)\s*\(?\s*['\"]([^'\"]+)['\"]"),
    re.compile(r"^\s*use\s+([^;{\s]+);", re.MULTILINE),
    re.compile(r"^\s*use\s+([^\s;]+)\\\{([^}]+)\};", re.MULTILINE),
)


def _strip_comments(content: str) -> str:
    content = re.sub(r"/\*.*?\*/", "", content, flags=re.DOTALL)
    content = re.sub(r"(?://|#).*$", "", content, flags=re.MULTILINE)
    return content


def analyze(file_path: str) -> list[str]:
    """
    Extract PHP include/require statements and namespace use declarations.
    """
    dependencies: list[str] = []
    try:
        with open(file_path, "r", encoding="utf-8", errors="ignore") as file:
            content = file.read()

        cleaned = _strip_comments(content)
        for pattern in PHP_DEP_PATTERNS:
            for match in pattern.finditer(cleaned):
                if len(match.groups()) == 2:
                    base_ns = match.group(1)
                    sub_classes = match.group(2)
                    for cls in sub_classes.split(","):
                        dependencies.append(f"{base_ns}\\{cls.strip()}")
                else:
                    dependencies.append(match.group(1))
    except OSError:
        return []
    return dependencies



from __future__ import annotations

import ast


def analyze(file_path: str) -> list[str]:
    """
    Extract Python import dependencies with AST so aliases, multiple imports,
    and relative imports resolve accurately.
    """
    dependencies: list[str] = []
    try:
        with open(file_path, "r", encoding="utf-8", errors="ignore") as file:
            source = file.read()
        tree = ast.parse(source)
    except (OSError, SyntaxError):
        return dependencies

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                dependencies.append(f"import {alias.name}")
        elif isinstance(node, ast.ImportFrom):
            level_prefix = "." * node.level
            module = node.module or ""
            for alias in node.names:
                if module:
                    dependencies.append(f"from {level_prefix}{module} import {alias.name}")
                else:
                    dependencies.append(f"from {level_prefix} import {alias.name}")
    return dependencies



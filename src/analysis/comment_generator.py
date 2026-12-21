from __future__ import annotations


import os
import re


def generate_comment(file_path: str) -> str:
    """
    Generate an informative file-level comment summarizing main classes,
    functions, or architectural roles within the file.
    """
    filename = os.path.basename(file_path)
    try:
        with open(file_path, "r", encoding="utf-8", errors="ignore") as file:
            content = file.read()
    except OSError:
        return f"Source file `{filename}` read error."

    # Extract class names
    classes = re.findall(r"\bclass\s+([A-Za-z0-9_]+)", content)
    # Extract functions/methods
    functions = re.findall(r"\b(?:def|function)\s+([A-Za-z0-9_]+)", content)

    if classes:
        main_classes = ", ".join(classes[:2])
        more = f" (+{len(classes) - 2} more)" if len(classes) > 2 else ""
        return f"Defines class(es): `{main_classes}{more}`."

    if functions:
        main_funcs = ", ".join(functions[:3])
        more = f" (+{len(functions) - 3} more)" if len(functions) > 3 else ""
        return f"Provides function(s): `{main_funcs}{more}`."

    if "import " in content or "require(" in content:
        return "Module aggregator or configuration setup."

    return "Implementation module."


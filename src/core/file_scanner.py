from __future__ import annotations

import os
from typing import Iterable


DEFAULT_EXTENSIONS = {
    ".py",
    ".java",
    ".js",
    ".ts",
    ".tsx",
    ".jsx",
    ".php",
    ".go",
    ".rs",
    ".c",
    ".cpp",
    ".cc",
    ".cxx",
    ".h",
    ".hpp",
}

DEFAULT_EXCLUDE_DIRS = {
    ".cache",
    ".eggs",
    ".env",
    ".git",
    ".idea",
    ".mypy_cache",
    ".next",
    ".nuxt",
    ".pytest_cache",
    ".ruff_cache",
    ".venv",
    ".vscode",
    "__pycache__",
    "bin",
    "build",
    "coverage",
    "dist",
    "eggs",
    "env",
    "include",
    "lib",
    "logs",
    "node_modules",
    "scripts",
    "site-packages",
    "target",
    "temp",
    "tmp",
    "vendor",
    "venv",
    "wheels",
}

DEFAULT_EXCLUDE_SUFFIXES = (".bundle.js", ".min.js", ".map")
MAX_ANALYZED_FILE_BYTES = 900_000


def scan_files(
    repo_path: str,
    extensions: Iterable[str] = DEFAULT_EXTENSIONS,
    exclude_dirs: Iterable[str] = DEFAULT_EXCLUDE_DIRS,
) -> list[str]:
    """
    Recursively scan code files that match given extensions.
    """
    normalized_extensions = {ext.lower() for ext in extensions}
    excluded = {directory.lower() for directory in exclude_dirs}
    files: list[str] = []

    for root, dirs, filenames in os.walk(repo_path):
        dirs[:] = [d for d in dirs if d.lower() not in excluded]
        for filename in filenames:
            lowered_filename = filename.lower()
            if lowered_filename.endswith(DEFAULT_EXCLUDE_SUFFIXES):
                continue
            full_path = os.path.join(root, filename)
            _, ext = os.path.splitext(lowered_filename)
            if ext in normalized_extensions:
                try:
                    if os.path.getsize(full_path) > MAX_ANALYZED_FILE_BYTES:
                        continue
                except OSError:
                    continue
                files.append(full_path)

    return sorted(files)

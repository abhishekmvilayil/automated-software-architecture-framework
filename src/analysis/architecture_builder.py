from __future__ import annotations

import os

from src.analysis.connectivity_analyzer import module_name_from_path

THIRD_PARTY_HINTS = {
    "vendor",
    "node_modules",
    "tcpdf",
    "bootstrap",
    "jquery",
    "font-awesome",
    "plugins",
    "third_party",
    "libs",
    "library",
    "composer",
    "packages",
}


def _module_name(repo_path: str, file_path: str) -> str:
    return module_name_from_path(repo_path, file_path)


def build_architecture(repo_path: str, files: list[str]) -> dict[str, list[str]]:
    """
    Group files by top-level folder to approximate architecture modules.
    """
    modules: dict[str, list[str]] = {}
    for file_path in files:
        module = _module_name(repo_path, file_path)
        modules.setdefault(module, []).append(file_path)
    return modules


def is_external_module(module_name: str) -> bool:
    lowered = module_name.lower()
    return any(hint in lowered for hint in THIRD_PARTY_HINTS)


def split_architecture_modules(
    architecture_map: dict[str, list[str]],
) -> tuple[dict[str, list[str]], dict[str, list[str]]]:
    internal: dict[str, list[str]] = {}
    external: dict[str, list[str]] = {}
    for module_name, files in architecture_map.items():
        if is_external_module(module_name):
            external[module_name] = files
        else:
            internal[module_name] = files
    return internal, external

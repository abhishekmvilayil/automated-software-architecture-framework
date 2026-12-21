from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor, as_completed
from os import cpu_count
from typing import Callable


AnalyzerFunc = Callable[[str], list[str]]


def build_dependency_map(files: list[str], analyzer_func: AnalyzerFunc) -> dict[str, list[str]]:
    """
    Build a standard dependency map:
    {
      "file_path": ["dep1", "dep2"]
    }
    """
    dep_map: dict[str, list[str]] = {}
    if not files:
        return dep_map

    max_workers = min(32, max(4, (cpu_count() or 4)))
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        future_to_file = {executor.submit(analyzer_func, file_path): file_path for file_path in files}
        for future in as_completed(future_to_file):
            file_path = future_to_file[future]
            try:
                dep_map[file_path] = future.result()
            except Exception:
                dep_map[file_path] = []
    return dep_map

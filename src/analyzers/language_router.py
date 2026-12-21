from __future__ import annotations

import os

from src.analyzers.cpp_analyzer import analyze as analyze_cpp
from src.analyzers.go_analyzer import analyze as analyze_go
from src.analyzers.java_analyzer import analyze as analyze_java
from src.analyzers.js_analyzer import analyze as analyze_js
from src.analyzers.php_analyzer import analyze as analyze_php
from src.analyzers.python_analyzer import analyze as analyze_python
from src.analyzers.rust_analyzer import analyze as analyze_rust


def detect_language(file_path: str) -> str | None:
    _, ext = os.path.splitext(file_path.lower())
    if ext == ".py":
        return "python"
    if ext == ".java":
        return "java"
    if ext in {".js", ".ts", ".tsx", ".jsx"}:
        return "javascript"
    if ext == ".php":
        return "php"
    if ext == ".go":
        return "go"
    if ext == ".rs":
        return "rust"
    if ext in {".c", ".cpp", ".cc", ".cxx", ".h", ".hpp"}:
        return "cpp"
    return None


def analyze_file(file_path: str) -> list[str]:
    language = detect_language(file_path)
    if language == "python":
        return analyze_python(file_path)
    if language == "java":
        return analyze_java(file_path)
    if language == "javascript":
        return analyze_js(file_path)
    if language == "php":
        return analyze_php(file_path)
    if language == "go":
        return analyze_go(file_path)
    if language == "rust":
        return analyze_rust(file_path)
    if language == "cpp":
        return analyze_cpp(file_path)
    return []


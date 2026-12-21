from __future__ import annotations

import math
import os
import re

BRANCH_KEYWORDS = (
    r"\bif\b",
    r"\belif\b",
    r"\belse\b",
    r"\bfor\b",
    r"\bwhile\b",
    r"\btry\b",
    r"\bcatch\b",
    r"\bexcept\b",
    r"\bswitch\b",
    r"\bcase\b",
    r"&&",
    r"\|\|",
    r"\?",
)
BRANCH_PATTERN = re.compile("|".join(BRANCH_KEYWORDS))


def analyze_file_complexity(file_path: str) -> dict[str, object]:
    """
    Calculate Cyclomatic Complexity, SLOC, Comment count, and Maintainability Index for a single file.
    """
    try:
        with open(file_path, "r", encoding="utf-8", errors="ignore") as file:
            lines = file.readlines()
    except OSError:
        return {
            "sloc": 0,
            "comments": 0,
            "cyclomatic_complexity": 1,
            "maintainability_index": 100.0,
            "risk_level": "Low",
        }

    total_lines = len(lines)
    blank_lines = 0
    comment_lines = 0
    code_lines = 0
    complexity = 1

    for line in lines:
        stripped = line.strip()
        if not stripped:
            blank_lines += 1
            continue
        if stripped.startswith(("#", "//", "/*", "*", "<!--")):
            comment_lines += 1
            continue
        code_lines += 1

        # Count decision branch points
        matches = BRANCH_PATTERN.findall(stripped)
        complexity += len(matches)

    # Calculate Maintainability Index (simplified Halstead/SEI formula)
    # MI = max(0, (171 - 5.2 * ln(Halstead Volume) - 0.23 * (Cyclomatic Complexity) - 16.2 * ln(SLOC)) * 100 / 171)
    sloc = max(code_lines, 1)
    ln_sloc = math.log(sloc)
    ln_complexity = math.log(max(complexity, 1))

    raw_mi = 171.0 - (0.23 * complexity) - (16.2 * ln_sloc) + (5.0 * (comment_lines / sloc))
    maintainability_index = max(0.0, min(100.0, (raw_mi * 100.0) / 171.0))

    if maintainability_index >= 75 and complexity <= 10:
        risk_level = "Low Risk (Clean)"
    elif maintainability_index >= 55 and complexity <= 20:
        risk_level = "Moderate Risk"
    else:
        risk_level = "High Risk (Refactor Recommended)"

    return {
        "file_name": os.path.basename(file_path),
        "total_lines": total_lines,
        "sloc": code_lines,
        "comments": comment_lines,
        "cyclomatic_complexity": complexity,
        "maintainability_index": round(maintainability_index, 1),
        "risk_level": risk_level,
    }


def analyze_repository_complexity(files: list[str]) -> dict[str, object]:
    """
    Summarize complexity and maintainability metrics for the entire repository.
    """
    file_results: list[dict[str, object]] = []
    total_sloc = 0
    total_complexity = 0
    high_risk_files: list[dict[str, object]] = []

    for file_path in files:
        metrics = analyze_file_complexity(file_path)
        metrics["full_path"] = file_path
        file_results.append(metrics)
        total_sloc += metrics["sloc"]
        total_complexity += metrics["cyclomatic_complexity"]

        if metrics["risk_level"].startswith("High Risk"):
            high_risk_files.append(metrics)

    avg_maintainability = (
        sum(item["maintainability_index"] for item in file_results) / len(file_results)
        if file_results
        else 100.0
    )
    avg_complexity = total_complexity / max(len(file_results), 1)

    file_results.sort(key=lambda item: item["cyclomatic_complexity"], reverse=True)

    return {
        "total_sloc": total_sloc,
        "avg_maintainability": round(avg_maintainability, 1),
        "avg_complexity": round(avg_complexity, 1),
        "high_risk_count": len(high_risk_files),
        "file_metrics": file_results,
        "high_risk_files": high_risk_files,
    }

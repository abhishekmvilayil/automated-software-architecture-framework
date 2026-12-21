from __future__ import annotations

import os
from collections import Counter, defaultdict


INTENT_RULES: list[tuple[str, str]] = [
    # Testing
    ("unittest", "Unit testing suite"),
    ("pytest", "Testing framework logic"),
    ("@test", "Automated unit test execution"),
    ("describe(", "UI/JS integration testing"),
    # Database & Data Persistence
    ("select ", "Database CRUD operations & data retrieval"),
    ("insert ", "Database CRUD operations & persistence"),
    ("update ", "Database CRUD operations & state updates"),
    ("delete ", "Database CRUD operations & cleanup"),
    ("prisma", "Database ORM entity mapping"),
    ("sequelize", "Database ORM model definition"),
    ("hibernate", "Database persistence layer"),
    ("repository", "Data persistence repository pattern"),
    ("mysql", "Database driver & query execution"),
    ("pdo", "Database driver & query execution"),
    # Routing & Interface
    ("router", "API endpoint routing & dispatch"),
    ("route", "URL route mapping & request handling"),
    ("controller", "HTTP request controller logic"),
    ("@restcontroller", "REST API controller endpoint"),
    ("blueprint", "Modular route blueprint"),
    ("fastapi", "High-performance REST API routing"),
    # Auth & Security
    ("jwt", "Token authentication & authorization"),
    ("bcrypt", "Password hashing & security"),
    ("auth", "Authentication & user access control"),
    ("login", "Authentication & session management"),
    ("permission", "Access control & permissions evaluation"),
    # Business Logic & Workflows
    ("service", "Domain business logic & service layer"),
    ("usecase", "Application use-case workflow execution"),
    ("manager", "System component & workflow management"),
    ("processor", "Data processing & transformation engine"),
    # UI & Presentation
    ("react", "Interactive UI component rendering"),
    ("component", "Reusable UI presentation component"),
    ("render", "View template rendering & UI layout"),
    ("template", "UI view template management"),
]


def infer_file_intent(file_path: str) -> str:
    file_name = os.path.basename(file_path).lower()
    try:
        with open(file_path, "r", encoding="utf-8", errors="ignore") as file:
            content = file.read().lower()
    except OSError:
        return "Intent unavailable (file read error)."

    # High-signal file name clues
    if "test" in file_name or "spec" in file_name:
        return "Automated software verification & testing."
    if "config" in file_name or "settings" in file_name:
        return "Application configuration & environment setup."
    if "model" in file_name or "entity" in file_name or "dto" in file_name:
        return "Data model & entity definition."
    if "route" in file_name or "controller" in file_name or "api" in file_name:
        return "Request routing & API endpoint controller."
    if "service" in file_name:
        return "Core business service implementation."
    if "util" in file_name or "helper" in file_name:
        return "Shared utility functions & helpers."

    # Content pattern matching
    for keyword, intent in INTENT_RULES:
        if keyword in content:
            return intent

    # Fallback structure analysis
    if "class " in content:
        return "Object-oriented domain implementation."
    if "def " in content or "function " in content:
        return "Functional logic & utility routines."
    return "General module or static resource definition."



def summarize_module_intents(
    repo_path: str, architecture_map: dict[str, list[str]]
) -> dict[str, str]:
    """
    Summarize dominant intent per module based on file-level intents.
    """
    summary: dict[str, str] = {}
    for module_name, files in architecture_map.items():
        intents = [infer_file_intent(path) for path in files]
        if not intents:
            summary[module_name] = "No intent detected."
            continue
        dominant = Counter(intents).most_common(1)[0][0]
        summary[module_name] = dominant
    return summary


def build_file_intent_map(files: list[str], repo_path: str) -> dict[str, str]:
    mapping: dict[str, str] = {}
    for file_path in files:
        relative = os.path.relpath(file_path, repo_path)
        mapping[relative] = infer_file_intent(file_path)
    return mapping

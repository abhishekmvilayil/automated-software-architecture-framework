from __future__ import annotations

import os


KEYWORD_PURPOSE_MAP = {
    "controller": "HTTP request routing & controller management.",
    "service": "Core domain business logic execution.",
    "model": "Data entity definitions & database schema.",
    "repository": "Data persistence, retrieval, & storage abstraction.",
    "dto": "Data transfer objects & payload serialization.",
    "middleware": "Request interception, auth checks, & security filters.",
    "route": "URL routing & API endpoint definition.",
    "component": "Reusable visual UI component.",
    "view": "User interface presentation & page layout.",
    "page": "Application route page view.",
    "analyzer": "Static code parsing & static analysis engine.",
    "core": "Core application framework infrastructure.",
    "util": "Shared helper utilities & common subroutines.",
    "helper": "Shared helper utilities & common subroutines.",
    "config": "Application environment settings & configuration.",
    "test": "Automated test suite & verification suite.",
    "auth": "Authentication, authorization, & token security.",
}


def get_module_purpose(file_path: str) -> str:
    """
    Infer likely module purpose from file/folder naming conventions.
    """
    lookup = os.path.basename(file_path).lower() + " " + file_path.lower()
    for keyword, purpose in KEYWORD_PURPOSE_MAP.items():
        if keyword in lookup:
            return purpose
    return "Domain implementation module."


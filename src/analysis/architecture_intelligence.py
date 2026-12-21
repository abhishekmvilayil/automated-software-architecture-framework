from __future__ import annotations

import os
from collections import Counter, defaultdict


LAYER_KEYWORDS: dict[str, tuple[str, ...]] = {
    "Presentation": (
        "app",
        "asset",
        "assets",
        "cli",
        "client",
        "component",
        "components",
        "css",
        "dashboard",
        "display",
        "frontend",
        "gui",
        "html",
        "layout",
        "main",
        "page",
        "pages",
        "public",
        "render",
        "screen",
        "static",
        "template",
        "templates",
        "ui",
        "view",
        "views",
        "visualization",
        "visualizer",
        "web",
        "widget",
    ),
    "Interface": (
        "api",
        "controller",
        "controllers",
        "dto",
        "dtos",
        "endpoint",
        "endpoints",
        "gateway",
        "graphql",
        "grpc",
        "handler",
        "handlers",
        "middleware",
        "request",
        "response",
        "rest",
        "route",
        "router",
        "routes",
        "rpc",
        "server",
        "servlet",
        "webhook",
    ),
    "Business": (
        "analysis",
        "analytics",
        "business",
        "calculator",
        "domain",
        "engine",
        "feature",
        "features",
        "generator",
        "intelligence",
        "intent",
        "logic",
        "manager",
        "pipeline",
        "processor",
        "rule",
        "rules",
        "service",
        "services",
        "solver",
        "strategy",
        "usecase",
        "violations",
        "workflow",
    ),
    "Core": (
        "analyzer",
        "analyzers",
        "bootstrap",
        "builder",
        "core",
        "dependency",
        "dispatch",
        "factory",
        "framework",
        "kernel",
        "loader",
        "parser",
        "router",
        "runner",
        "runtime",
        "scanner",
        "system",
    ),
    "Data": (
        "cache",
        "dao",
        "database",
        "db",
        "entity",
        "entities",
        "export",
        "exporter",
        "migration",
        "migrations",
        "model",
        "models",
        "orm",
        "persistence",
        "query",
        "redis",
        "repository",
        "schema",
        "sql",
        "storage",
        "store",
    ),
    "Shared": (
        "common",
        "config",
        "constant",
        "constants",
        "format",
        "formatter",
        "helper",
        "helpers",
        "infra",
        "infrastructure",
        "lib",
        "log",
        "logger",
        "shared",
        "support",
        "tool",
        "tools",
        "types",
        "util",
        "utils",
    ),
    "Tests": (
        "__tests__",
        "fixture",
        "harness",
        "mock",
        "mocks",
        "spec",
        "specs",
        "stub",
        "test",
        "tests",
    ),
}


LAYER_ORDER = ["Presentation", "Interface", "Business", "Core", "Data", "Shared", "Tests"]


def _tokenize(value: str) -> list[str]:
    cleaned = value.lower()
    for char in "\\/._-:":
        cleaned = cleaned.replace(char, " ")
    return [token for token in cleaned.split() if token]


def infer_module_layer(module_name: str, files: list[str] | None = None) -> tuple[str, float]:
    """
    Infer an architecture layer from module and file-name evidence.
    Module name tokens are given 5x weight over internal file tokens to preserve architectural intent.
    """
    evidence = Counter()
    for token in _tokenize(module_name):
        evidence[token] += 5

    for file_path in files or []:
        relative_bits = _tokenize(os.path.splitext(file_path)[0])
        for token in relative_bits:
            evidence[token] += 1

    scores: dict[str, int] = defaultdict(int)
    for layer, keywords in LAYER_KEYWORDS.items():
        for keyword in keywords:
            if evidence[keyword] > 0:
                scores[layer] += evidence[keyword]

    if not scores or max(scores.values(), default=0) == 0:
        return "Core", 0.55

    layer = max(LAYER_ORDER, key=lambda candidate: scores.get(candidate, 0))
    total = sum(scores.values())
    confidence = scores[layer] / total if total else 0.55
    return layer, max(0.55, min(0.98, confidence))



def build_architecture_quality_summary(
    architecture_map: dict[str, list[str]],
    module_edges: dict[tuple[str, str], int],
    unresolved_dependencies: int,
) -> dict[str, object]:
    modules = set(architecture_map)
    connected_modules = {module for edge in module_edges for module in edge}
    isolated_modules = sorted(modules - connected_modules)

    inbound: Counter[str] = Counter()
    outbound: Counter[str] = Counter()
    for (src, dst), weight in module_edges.items():
        outbound[src] += weight
        inbound[dst] += weight

    hubs = [
        {
            "module": module,
            "incoming": inbound[module],
            "outgoing": outbound[module],
            "total_links": inbound[module] + outbound[module],
        }
        for module in modules
        if inbound[module] + outbound[module] > 0
    ]
    hubs.sort(key=lambda row: row["total_links"], reverse=True)

    layer_rows = []
    for module, files in architecture_map.items():
        layer, confidence = infer_module_layer(module, files)
        layer_rows.append(
            {
                "module": module,
                "ai_layer": layer,
                "confidence": round(confidence, 2),
                "files": len(files),
                "incoming": inbound[module],
                "outgoing": outbound[module],
            }
        )
    layer_rows.sort(key=lambda row: (LAYER_ORDER.index(row["ai_layer"]), row["module"]))

    observations: list[str] = []
    if hubs:
        top_hub = hubs[0]
        observations.append(
            f"{top_hub['module']} is the main integration point "
            f"({top_hub['total_links']} detected module link(s))."
        )
    if isolated_modules:
        observations.append(
            f"{len(isolated_modules)} module(s) have no detected internal module dependency."
        )
    if unresolved_dependencies:
        observations.append(
            f"{unresolved_dependencies} local-looking dependency reference(s) still need manual review."
        )
    if not observations:
        observations.append("All detected local dependencies were mapped cleanly into the architecture diagram.")

    return {
        "layer_rows": layer_rows,
        "hubs": hubs[:5],
        "isolated_modules": isolated_modules,
        "observations": observations,
    }

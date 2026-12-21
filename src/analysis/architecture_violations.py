from __future__ import annotations

from collections import Counter
import networkx as nx

from src.analysis.architecture_intelligence import LAYER_ORDER, infer_module_layer

# Define allowed layer flow: Presentation -> Interface -> Business -> Data / Core / Shared
# In lower layers (Data, Core, Shared), importing higher layers (Presentation, Interface) is a violation.
ALLOWED_DEPENDENCY_DIRECTIONS: dict[str, set[str]] = {
    "Presentation": {"Interface", "Business", "Core", "Data", "Shared", "Presentation"},
    "Interface": {"Business", "Core", "Data", "Shared", "Interface"},
    "Business": {"Core", "Data", "Shared", "Business"},
    "Data": {"Core", "Shared", "Data"},
    "Core": {"Shared", "Core"},
    "Shared": {"Shared"},
    "Tests": {"Presentation", "Interface", "Business", "Core", "Data", "Shared", "Tests"},
}


def analyze_layer_violations(
    file_edges: list[tuple[str, str]],
    file_to_module: dict[str, str],
) -> list[dict[str, str]]:
    """
    Detect illegal dependency links where a lower architectural layer imports a higher layer.
    """
    violations: list[dict[str, str]] = []
    for src, dst in file_edges:
        src_module = file_to_module.get(src, "Core")
        dst_module = file_to_module.get(dst, "Core")
        if src_module == dst_module:
            continue

        src_layer, _ = infer_module_layer(src_module)
        dst_layer, _ = infer_module_layer(dst_module)

        allowed = ALLOWED_DEPENDENCY_DIRECTIONS.get(src_layer, set(LAYER_ORDER))
        if dst_layer not in allowed:
            violations.append(
                {
                    "source_file": src,
                    "target_file": dst,
                    "src_module": src_module,
                    "dst_module": dst_module,
                    "src_layer": src_layer,
                    "dst_layer": dst_layer,
                    "reason": f"Layer breach: `{src_layer}` ({src_module}) imports `{dst_layer}` ({dst_module})",
                }
            )
    return violations


def analyze_circular_dependencies(file_edges: list[tuple[str, str]]) -> list[list[str]]:
    """
    Detect exact multi-node circular dependency chains.
    """
    graph = nx.DiGraph()
    graph.add_edges_from(file_edges)

    cycles: list[list[str]] = []
    try:
        for cycle in nx.simple_cycles(graph):
            if len(cycle) >= 2:
                cycles.append(cycle)
                if len(cycles) >= 15:
                    break
    except nx.NetworkXException:
        pass

    return cycles


def compute_architecture_health_score(
    total_files: int,
    file_edges: list[tuple[str, str]],
    module_edges: dict[tuple[str, str], int],
    unresolved_count: int,
    violations: list[dict[str, str]],
    cycles: list[list[str]],
    avg_complexity: float,
) -> dict[str, object]:
    """
    Compute an overall Architecture Health Grade (A, B, C, D, F) and score (0-100).
    """
    score = 100.0

    # Penalties
    score -= min(30.0, len(violations) * 4.0)
    score -= min(30.0, len(cycles) * 6.0)
    score -= min(15.0, unresolved_count * 1.5)
    if avg_complexity > 15:
        score -= min(15.0, (avg_complexity - 15) * 1.2)

    final_score = round(max(0.0, min(100.0, score)), 1)

    if final_score >= 90:
        grade = "A (Excellent Architecture)"
        badge_color = "#059669"
    elif final_score >= 80:
        grade = "B (Good Architecture)"
        badge_color = "#2563EB"
    elif final_score >= 70:
        grade = "C (Fair - Refactoring Suggested)"
        badge_color = "#D97706"
    elif final_score >= 55:
        grade = "D (Poor - Structural Debt)"
        badge_color = "#EA580C"
    else:
        grade = "F (Critical Architectural Risks)"
        badge_color = "#DC2626"

    return {
        "score": final_score,
        "grade": grade,
        "badge_color": badge_color,
        "violation_count": len(violations),
        "cycle_count": len(cycles),
        "unresolved_count": unresolved_count,
    }

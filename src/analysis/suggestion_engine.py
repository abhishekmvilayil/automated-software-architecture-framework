from __future__ import annotations

from collections import Counter


def generate_suggestions(
    dep_map: dict[str, list[str]],
    module_edges: dict[tuple[str, str], int],
    unresolved_dependencies: int,
) -> list[str]:
    """
    Generate improvement suggestions from file-level and module-level patterns.
    """
    suggestions: list[str] = []

    # File-level coupling
    high_coupling_files = sorted(
        ((file_path, len(deps)) for file_path, deps in dep_map.items() if len(deps) >= 10),
        key=lambda item: item[1],
        reverse=True,
    )
    for file_path, dep_count in high_coupling_files[:5]:
        suggestions.append(
            f"High coupling: {file_path} imports/includes {dep_count} dependencies; split responsibilities."
        )

    # Module-level coupling
    outgoing: Counter[str] = Counter()
    incoming: Counter[str] = Counter()
    for (src_module, dst_module), weight in module_edges.items():
        outgoing[src_module] += weight
        incoming[dst_module] += weight

    if outgoing:
        top_out = outgoing.most_common(1)[0]
        suggestions.append(
            f"Module '{top_out[0]}' has highest outward dependencies ({top_out[1]}). Consider boundary reduction."
        )

    if incoming:
        top_in = incoming.most_common(1)[0]
        suggestions.append(
            f"Module '{top_in[0]}' is heavily depended on ({top_in[1]} incoming links). Keep interfaces stable."
        )

    # Unresolved dependency hints
    if unresolved_dependencies > 0:
        suggestions.append(
            f"{unresolved_dependencies} dependencies could not be mapped to local files. "
            "Add parser rules or include missing language analyzers."
        )

    if not suggestions:
        suggestions.append("No major structural concerns detected with current analysis rules.")
    return suggestions

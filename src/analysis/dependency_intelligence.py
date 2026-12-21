from __future__ import annotations

import os
from collections import Counter

import networkx as nx


def _short_path(path: str, max_parts: int = 3) -> str:
    parts = path.replace("\\", "/").split("/")
    return "/".join(parts[-max_parts:])


def build_dependency_quality_summary(
    file_edges: list[tuple[str, str]],
    file_to_module: dict[str, str],
) -> dict[str, object]:
    graph = nx.DiGraph()
    graph.add_edges_from(file_edges)

    incoming = Counter(dict(graph.in_degree()))
    outgoing = Counter(dict(graph.out_degree()))
    cross_module_edges = [
        (src, dst)
        for src, dst in file_edges
        if file_to_module.get(src) and file_to_module.get(dst)
        and file_to_module.get(src) != file_to_module.get(dst)
    ]

    hotspots = []
    for node in graph.nodes():
        hotspots.append(
            {
                "file": _short_path(node),
                "module": file_to_module.get(node, "unknown"),
                "incoming": incoming[node],
                "outgoing": outgoing[node],
                "total_links": incoming[node] + outgoing[node],
            }
        )
    hotspots.sort(key=lambda row: row["total_links"], reverse=True)

    cycles: list[list[str]] = []
    try:
        for cycle in nx.simple_cycles(graph):
            cycles.append([_short_path(node) for node in cycle])
            if len(cycles) >= 8:
                break
    except nx.NetworkXException:
        cycles = []

    module_crossings = Counter(
        (file_to_module.get(src, "unknown"), file_to_module.get(dst, "unknown"))
        for src, dst in cross_module_edges
    )
    module_crossing_rows = [
        {"from_module": src, "to_module": dst, "file_links": count}
        for (src, dst), count in module_crossings.most_common(12)
    ]

    observations: list[str] = []
    if hotspots:
        observations.append(
            f"{hotspots[0]['file']} is the highest-impact file "
            f"({hotspots[0]['total_links']} detected link(s))."
        )
    observations.append(
        f"{len(cross_module_edges)} of {len(file_edges)} file link(s) cross module boundaries."
    )
    if cycles:
        observations.append(f"{len(cycles)} dependency cycle(s) were detected in the visible graph data.")
    else:
        observations.append("No dependency cycles were detected in the resolved file graph.")

    return {
        "hotspots": hotspots[:15],
        "cycles": cycles,
        "module_crossings": module_crossing_rows,
        "observations": observations,
    }

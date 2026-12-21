from __future__ import annotations

import json
import networkx as nx


def export_graphml(graph: nx.DiGraph) -> str:
    """
    Export NetworkX graph to GraphML format for software tools like Gephi or Cytoscape.
    """
    try:
        # Convert non-string attributes to strings
        g = graph.copy()
        for node in g.nodes():
            for key, val in list(g.nodes[node].items()):
                if not isinstance(val, (str, int, float, bool)):
                    g.nodes[node][key] = str(val)
        for u, v in g.edges():
            for key, val in list(g.edges[u, v].items()):
                if not isinstance(val, (str, int, float, bool)):
                    g.edges[u, v][key] = str(val)
        return "\n".join(nx.generate_graphml(g))
    except Exception:
        return "<graphml xmlns='http://graphml.graphdrawing.org/xmlns'></graphml>"


def export_dot(graph: nx.DiGraph) -> str:
    """
    Export NetworkX graph to Graphviz DOT format.
    """
    lines = ["digraph SoftwareArchitecture {", "  rankdir=LR;", "  node [shape=box, style=filled, fillcolor=\"#F8FAFC\", fontname=\"Helvetica\"];"]
    for u, v in graph.edges():
        lines.append(f'  "{u}" -> "{v}";')
    lines.append("}")
    return "\n".join(lines)


def export_json(graph: nx.DiGraph, file_to_module: dict[str, str] | None = None) -> str:
    """
    Export graph to structured JSON representation.
    """
    nodes = []
    for node in graph.nodes():
        nodes.append(
            {
                "id": node,
                "label": node,
                "module": file_to_module.get(node, "Unknown") if file_to_module else "Unknown",
                "in_degree": graph.in_degree(node),
                "out_degree": graph.out_degree(node),
            }
        )

    edges = []
    for u, v, data in graph.edges(data=True):
        edges.append(
            {
                "source": u,
                "target": v,
                "weight": data.get("weight", 1),
            }
        )

    return json.dumps({"nodes": nodes, "links": edges}, indent=2)

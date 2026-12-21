from __future__ import annotations

import math
import os
import textwrap

import matplotlib.pyplot as plt
import networkx as nx
from matplotlib.patches import Patch

from src.analysis.architecture_intelligence import LAYER_ORDER, infer_module_layer


def build_graph(file_edges: list[tuple[str, str]]) -> nx.DiGraph:
    graph = nx.DiGraph()
    graph.add_edges_from(file_edges)
    return graph


def _module_from_file(node: str) -> str:
    normalized = node.replace("\\", "/")
    return normalized.split("/")[0] if "/" in normalized else "root"


def _file_layer(node: str, file_to_module: dict[str, str] | None = None) -> str:
    module = file_to_module.get(node, "") if file_to_module else _module_from_file(node)
    layer, _confidence = infer_module_layer(module, [])
    return layer


def _module_layer(module_name: str, architecture_map: dict[str, list[str]]) -> str:
    layer, _confidence = infer_module_layer(module_name, architecture_map.get(module_name, []))
    return layer


def _dependency_layout(
    graph: nx.DiGraph,
    file_to_module: dict[str, str] | None = None,
) -> dict[str, tuple[float, float]]:
    entrypoints = []
    mediators = []
    foundations = []
    isolated = []
    for node in graph.nodes():
        out_deg = graph.out_degree(node)
        in_deg = graph.in_degree(node)
        if out_deg == 0 and in_deg == 0:
            isolated.append(node)
        elif out_deg > in_deg:
            entrypoints.append(node)
        elif in_deg > out_deg:
            foundations.append(node)
        else:
            mediators.append(node)

    def place_column(nodes: list[str], x: float) -> dict[str, tuple[float, float]]:
        positions: dict[str, tuple[float, float]] = {}
        if not nodes:
            return positions
        sorted_nodes = sorted(
            nodes,
            key=lambda n: (
                _file_layer(n, file_to_module),
                -graph.degree(n),
                n,
            ),
        )
        count = len(sorted_nodes)
        spacing = max(0.8, min(1.4, 7.0 / max(count, 1)))
        for idx, node in enumerate(sorted_nodes):
            y = 0.0 if count == 1 else (count - 1) * spacing / 2.0 - idx * spacing
            positions[node] = (x, y)
        return positions

    pos: dict[str, tuple[float, float]] = {}
    pos.update(place_column(entrypoints, 0.0))
    pos.update(place_column(mediators, 1.4))
    pos.update(place_column(foundations, 2.8))
    pos.update(place_column(isolated, 4.2))

    for node in graph.nodes():
        if node not in pos:
            pos[node] = (1.4, 0.0)
    return pos


def _short_file_label(node: str) -> str:
    normalized = node.replace("\\", "/")
    parts = normalized.split("/")
    if len(parts) >= 2:
        label = "/".join(parts[-2:])
    else:
        label = os.path.basename(normalized)
    return "\n".join(textwrap.wrap(label, width=20, break_long_words=False))


def draw_graph(
    graph: nx.DiGraph,
    file_to_module: dict[str, str] | None = None,
    architecture_map: dict[str, list[str]] | None = None,
):
    """
    Draw file dependency graph ensuring top files are always drawn with clean labels.
    """
    fig, ax = plt.subplots(figsize=(15, 9), facecolor="#F8FAFC")
    ax.set_facecolor("#F8FAFC")

    if graph.number_of_nodes() == 0:
        ax.text(0.5, 0.5, "No internal file dependencies detected.", ha="center", va="center", fontsize=12, color="#64748B")
        ax.axis("off")
        return fig

    # Compact graph to top 50 nodes by degree to keep graph clean
    if graph.number_of_nodes() > 50:
        top_nodes = sorted(graph.nodes(), key=lambda n: graph.degree(n), reverse=True)[:50]
        graph = graph.subgraph(top_nodes).copy()

    pos = _dependency_layout(graph, file_to_module)

    degree_map = dict(graph.degree())
    max_degree = max(degree_map.values(), default=1)
    node_sizes = [320 + (degree_map[node] / max_degree * 900) for node in graph.nodes()]

    layer_colors = {
        "Presentation": "#2563EB",
        "Interface": "#059669",
        "Business": "#D97706",
        "Core": "#7C3AED",
        "Data": "#DC2626",
        "Shared": "#475569",
        "Tests": "#0891B2",
    }
    node_layers = {node: _file_layer(node, file_to_module) for node in graph.nodes()}
    node_colors = [layer_colors.get(node_layers[node], "#475569") for node in graph.nodes()]

    all_y = [y for _x, y in pos.values()]
    max_y = max(all_y) if all_y else 1.0
    min_y = min(all_y) if all_y else 0.0

    for x, title in [(0.0, "Importing files"), (1.4, "Mediators"), (2.8, "Imported files")]:
        ax.axvspan(x - 0.5, x + 0.5, color="#0F172A", alpha=0.03, zorder=0)
        ax.text(
            x,
            max_y + 0.8,
            title,
            ha="center",
            va="bottom",
            fontsize=11,
            fontweight="bold",
            color="#334155",
        )

    for idx, (src, dst) in enumerate(graph.edges()):
        width = 1.8 if degree_map.get(src, 0) + degree_map.get(dst, 0) > max_degree else 1.1
        color = "#DC2626" if (file_to_module and file_to_module.get(src) != file_to_module.get(dst)) else "#64748B"
        rad = 0.05 + 0.04 * (idx % 4)
        nx.draw_networkx_edges(
            graph,
            pos=pos,
            edgelist=[(src, dst)],
            arrows=True,
            arrowsize=14,
            edge_color=color,
            width=width,
            alpha=0.55,
            connectionstyle=f"arc3,rad={rad}",
            min_source_margin=10,
            min_target_margin=12,
            ax=ax,
        )

    nx.draw_networkx_nodes(
        graph,
        pos=pos,
        node_size=node_sizes,
        node_color=node_colors,
        edgecolors="#FFFFFF",
        linewidths=2.0,
        alpha=0.96,
        ax=ax,
    )

    top_label_nodes = sorted(graph.nodes(), key=lambda n: degree_map.get(n, 0), reverse=True)[:30]
    for node in top_label_nodes:
        x, y = pos[node]
        ha = "right" if x < 0.7 else ("left" if x > 2.0 else "center")
        offset_x = -0.06 if x < 0.7 else (0.06 if x > 2.0 else 0.0)
        offset_y = 0.16 if (0.7 <= x <= 2.0) else 0.0
        ax.text(
            x + offset_x,
            y + offset_y,
            _short_file_label(node),
            fontsize=8,
            fontweight="bold",
            color="#0F172A",
            ha=ha,
            va="center",
            bbox={"boxstyle": "round,pad=0.25", "facecolor": "#FFFFFF", "edgecolor": "#CBD5E1", "alpha": 0.95},
            zorder=10,
        )

    ax.set_ylim(min_y - 1.0, max_y + 1.2)
    active_layers = [layer for layer in LAYER_ORDER if any(node_layers[n] == layer for n in graph.nodes())]
    legend_handles = [Patch(color=layer_colors[layer], label=layer) for layer in active_layers]
    if file_to_module:
        legend_handles.append(Patch(color="#DC2626", label="Cross-module import"))
    if legend_handles:
        ax.legend(handles=legend_handles, loc="lower center", bbox_to_anchor=(0.5, -0.09), ncol=4)

    ax.set_title(
        "File Dependency Graph: High-Signal Internal Import Dependencies",
        fontsize=13,
        fontweight="bold",
        color="#0F172A",
        pad=18,
    )
    ax.axis("off")
    fig.tight_layout()
    return fig


def build_module_graph(
    architecture_map: dict[str, list[str]],
    module_edges: dict[tuple[str, str], int],
    include_self_edges: bool = False,
) -> nx.DiGraph:
    graph = nx.DiGraph()
    for module_name in architecture_map:
        graph.add_node(module_name)

    for (src_module, dst_module), weight in module_edges.items():
        if not include_self_edges and src_module == dst_module:
            continue
        if graph.has_edge(src_module, dst_module):
            graph[src_module][dst_module]["weight"] += weight
        else:
            graph.add_edge(src_module, dst_module, weight=weight)
    return graph


def _layered_positions(
    graph: nx.DiGraph, architecture_map: dict[str, list[str]]
) -> tuple[dict[str, tuple[float, float]], list[str]]:
    grouped: dict[str, list[str]] = {layer: [] for layer in LAYER_ORDER}
    for node in sorted(graph.nodes()):
        layer = _module_layer(node, architecture_map)
        grouped[layer].append(node)

    active_layers = [layer for layer in LAYER_ORDER if grouped[layer]]
    if not active_layers:
        active_layers = ["Core"]

    pos: dict[str, tuple[float, float]] = {}
    for layer_idx, layer in enumerate(active_layers):
        nodes = sorted(
            grouped[layer],
            key=lambda node: (
                graph.in_degree(node, weight="weight") if graph.has_node(node) else 0
            ) + (
                graph.out_degree(node, weight="weight") if graph.has_node(node) else 0
            ),
            reverse=True,
        )
        count = len(nodes)
        for idx, node in enumerate(nodes):
            y = 0.0 if count == 1 else (count - 1) * 1.2 / 2 - idx * 1.2
            pos[node] = (float(layer_idx), y)

    return pos, active_layers


def _wrapped_module_label(module_name: str, file_count: int) -> str:
    if "/" in module_name:
        parts = module_name.split("/")
        wrapped = "/\n".join(parts)
    else:
        wrapped = "\n".join(textwrap.wrap(module_name, width=16, break_long_words=False))
    return f"{wrapped}\n{file_count} files"


def draw_module_graph(graph: nx.DiGraph, architecture_map: dict[str, list[str]]):
    """
    Draw a clean, layered architecture diagram displaying all identified modules
    grouped into semantic architectural layers.
    """
    # Ensure graph has all modules from architecture_map
    for module_name in architecture_map:
        if not graph.has_node(module_name):
            graph.add_node(module_name)

    if graph.number_of_nodes() == 0:
        fig, ax = plt.subplots(figsize=(10, 5), facecolor="#F8FAFC")
        ax.set_facecolor("#F8FAFC")
        ax.text(0.5, 0.5, "No modules identified in repository.", ha="center", va="center", fontsize=12, color="#64748B")
        ax.axis("off")
        return fig

    pos, active_layers = _layered_positions(graph, architecture_map)

    num_layers = len(active_layers)
    max_nodes_per_layer = max(
        (sum(1 for n in graph.nodes() if _module_layer(n, architecture_map) == layer) for layer in active_layers),
        default=1,
    )

    fig_width = max(11.0, num_layers * 2.8)
    fig_height = max(6.5, max_nodes_per_layer * 1.5 + 2.0)

    fig, ax = plt.subplots(figsize=(fig_width, fig_height), facecolor="#F8FAFC")
    ax.set_facecolor("#F8FAFC")

    layer_colors = {
        "Presentation": "#2563EB",
        "Interface": "#059669",
        "Business": "#D97706",
        "Core": "#7C3AED",
        "Data": "#DC2626",
        "Shared": "#475569",
        "Tests": "#0891B2",
    }

    all_y = [y for _x, y in pos.values()]
    min_y = min(all_y) if all_y else 0.0
    max_y = max(all_y) if all_y else 0.0
    y_padding = 1.0

    # Draw vertical shaded background columns for each active layer
    for layer_idx, layer in enumerate(active_layers):
        color = layer_colors.get(layer, "#475569")
        ax.axvspan(
            layer_idx - 0.42,
            layer_idx + 0.42,
            color=color,
            alpha=0.06,
            zorder=0,
        )
        # Column title banner
        ax.text(
            layer_idx,
            max_y + y_padding,
            layer.upper(),
            ha="center",
            va="bottom",
            fontsize=11,
            fontweight="bold",
            color=color,
            bbox={"boxstyle": "round,pad=0.35", "facecolor": "#FFFFFF", "edgecolor": color, "linewidth": 1.5, "alpha": 0.95},
            zorder=10,
        )

    # Draw edges if any exist
    if graph.number_of_edges() > 0:
        max_weight = max((data.get("weight", 1) for _, _, data in graph.edges(data=True)), default=1)
        for u, v, data in graph.edges(data=True):
            weight = data.get("weight", 1)
            width = 1.2 + (weight / max_weight * 2.8)
            rad = 0.12 if pos[u][0] == pos[v][0] else 0.08
            nx.draw_networkx_edges(
                graph,
                pos=pos,
                edgelist=[(u, v)],
                edge_color="#334155",
                arrows=True,
                arrowsize=16,
                width=width,
                alpha=0.6,
                connectionstyle=f"arc3,rad={rad}",
                min_source_margin=15,
                min_target_margin=15,
                ax=ax,
            )

    # Draw nodes and labels
    max_files = max((len(architecture_map.get(node, [])) for node in graph.nodes()), default=1)
    node_sizes = [
        2200 + (len(architecture_map.get(node, [])) / max_files * 2000) for node in graph.nodes()
    ]
    node_colors = [layer_colors.get(_module_layer(node, architecture_map), "#475569") for node in graph.nodes()]

    # Node shadow
    shadow_pos = {node: (xy[0] + 0.02, xy[1] - 0.03) for node, xy in pos.items()}
    nx.draw_networkx_nodes(
        graph,
        pos=shadow_pos,
        node_size=[size * 1.05 for size in node_sizes],
        node_color="#0F172A",
        alpha=0.12,
        linewidths=0,
        ax=ax,
    )
    # Main nodes
    nx.draw_networkx_nodes(
        graph,
        pos=pos,
        node_size=node_sizes,
        node_color=node_colors,
        edgecolors="#FFFFFF",
        linewidths=2.5,
        alpha=0.96,
        ax=ax,
    )

    # Labels inside white badges for max legibility
    labels = {
        node: _wrapped_module_label(node, len(architecture_map.get(node, [])))
        for node in graph.nodes()
    }
    for node, (x, y) in pos.items():
        color = layer_colors.get(_module_layer(node, architecture_map), "#475569")
        ax.text(
            x,
            y,
            labels[node],
            fontsize=8.5,
            fontweight="bold",
            color="#0F172A",
            ha="center",
            va="center",
            bbox={"boxstyle": "round,pad=0.3", "facecolor": "#FFFFFF", "edgecolor": color, "linewidth": 1.2, "alpha": 0.95},
            zorder=10,
        )

    # Set explicit axis bounds to prevent text cut-off
    ax.set_xlim(-0.6, num_layers - 0.4)
    ax.set_ylim(min_y - 1.2, max_y + y_padding + 0.8)

    legend_handles = [Patch(color=layer_colors[layer], label=layer) for layer in active_layers]
    if legend_handles:
        ax.legend(handles=legend_handles, loc="lower center", bbox_to_anchor=(0.5, -0.08), ncol=min(num_layers, 5))

    ax.set_title(
        "High-Level Layered Architecture Diagram (Semantic Modules & Dependencies)",
        fontsize=13,
        fontweight="bold",
        color="#0F172A",
        pad=15,
    )
    ax.axis("off")
    fig.tight_layout()
    return fig

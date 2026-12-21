from __future__ import annotations


def generate_report(
    architecture_map: dict[str, list[str]],
    dependency_map: dict[str, list[str]],
    module_edges: dict[tuple[str, str], int],
    unresolved_dependencies: int,
    suggestions: list[str],
) -> str:
    total_modules = len(architecture_map)
    total_files = len(dependency_map)
    total_edges = sum(len(deps) for deps in dependency_map.values())

    lines = [
        "## Analysis Summary",
        f"- Modules detected: {total_modules}",
        f"- Code files analyzed: {total_files}",
        f"- Raw dependency statements captured: {total_edges}",
        f"- Module-level connections detected: {len(module_edges)}",
        f"- Unresolved dependency references: {unresolved_dependencies}",
        "",
        "## Module Overview",
    ]

    for module_name, files in sorted(architecture_map.items(), key=lambda item: item[0]):
        lines.append(f"- {module_name}: {len(files)} files")

    lines.extend(["", "## Module Connections"])
    for (src_module, dst_module), count in sorted(
        module_edges.items(), key=lambda item: item[1], reverse=True
    )[:20]:
        lines.append(f"- {src_module} -> {dst_module} ({count})")

    lines.extend(["", "## Suggestions"])
    for suggestion in suggestions:
        lines.append(f"- {suggestion}")

    return "\n".join(lines)

from __future__ import annotations

import os
import re
from collections import defaultdict


SUPPORTED_EXTENSIONS = (".py", ".java", ".js", ".ts", ".tsx", ".jsx", ".php")
SOURCE_ROOTS = (
    "src",
    "app",
    "lib",
    "source",
    "application",
    "packages",
    "apps",
    "modules",
    "client",
    "server",
    "src/main/java",
    "src/test/java",
    "src/main/kotlin",
)
EXTERNAL_DIR_HINTS = {
    ".git",
    ".next",
    "build",
    "coverage",
    "dist",
    "node_modules",
    "packages",
    "target",
    "vendor",
}
FEATURE_KEYWORDS = (
    "admin",
    "doctor",
    "patient",
    "appoint",
    "prescribe",
    "login",
    "logout",
    "auth",
    "search",
    "report",
    "billing",
    "invoice",
    "user",
    "staff",
    "config",
    "db",
    "database",
)


def _extract_token(dep_line: str) -> str | None:
    line = dep_line.strip()
    if not line:
        return None

    if line.startswith("import "):
        # Python: import a.b, c.d
        # Java: import a.b.C;
        value = line[len("import ") :].strip().rstrip(";")
        return value.split(",")[0].strip()

    if line.startswith("from "):
        # Python: from .a.b import x OR from a.b import x OR from .. import x
        parts = line.split()
        if len(parts) >= 2:
            module_part = parts[1].strip()
            # If "from . import x" or "from .. import x" -> module_part is only dots
            if set(module_part) == {"."}:
                if len(parts) >= 4:
                    return f"{module_part}{parts[3].strip()}"
            return module_part

    # JS: import x from 'foo' / import 'foo'
    match = re.search(r"from\s+['\"]([^'\"]+)['\"]", line)
    if match:
        return match.group(1)
    match = re.search(r"import\s+['\"]([^'\"]+)['\"]", line)
    if match:
        return match.group(1)

    # JS / PHP: require('...'), include('...')
    match = re.search(r"(?:require|include|require_once|include_once)\s*\(?\s*['\"]([^'\"]+)['\"]", line)
    if match:
        return match.group(1)

    return line


def _infer_root_feature_module(filename: str) -> str:
    stem = os.path.splitext(filename.lower())[0]
    stem = re.sub(r"[^a-z0-9]+", " ", stem)
    for keyword in FEATURE_KEYWORDS:
        if keyword in stem:
            return f"feature:{keyword}"
    return "root:general"


def _normalize_import_token(token: str) -> str:
    normalized = token.replace("\\", "/").strip().strip(";")
    normalized = normalized.replace("${__dirname}", ".")
    normalized = normalized.replace("__dirname", ".")
    if normalized.startswith("@/"):
        normalized = normalized[2:]
    if normalized.startswith("~/"):
        normalized = normalized[2:]
    return normalized


def _expand_candidate(candidate: str) -> list[str]:
    root, ext = os.path.splitext(candidate)
    if ext in SUPPORTED_EXTENSIONS:
        return [candidate]

    expanded = [candidate]
    for extension in SUPPORTED_EXTENSIONS:
        expanded.append(candidate + extension)
    expanded.extend(
        [
            os.path.join(candidate, "__init__.py"),
            os.path.join(candidate, "index.js"),
            os.path.join(candidate, "index.jsx"),
            os.path.join(candidate, "index.ts"),
            os.path.join(candidate, "index.tsx"),
            os.path.join(candidate, "index.php"),
        ]
    )
    return expanded


def _possible_paths(base_dir: str, repo_path: str, token: str) -> list[str]:
    normalized = _normalize_import_token(token)
    if not normalized:
        return []

    candidates: list[str] = []

    # Handle Python/JS relative imports with leading dots
    dot_match = re.match(r"^(\.+)(.*)$", normalized)
    if dot_match:
        dots, rest = dot_match.groups()
        dot_count = len(dots)
        target_dir = base_dir
        for _ in range(dot_count - 1):
            target_dir = os.path.dirname(target_dir)

        rel_subpath = rest.lstrip("/.").replace(".", os.sep).replace("/", os.sep)
        if rel_subpath:
            candidates.append(os.path.normpath(os.path.join(target_dir, rel_subpath)))
            # Also try parent if last part might be a class/function name
            parent_rel = os.path.dirname(rel_subpath)
            if parent_rel:
                candidates.append(os.path.normpath(os.path.join(target_dir, parent_rel)))
        else:
            candidates.append(os.path.normpath(target_dir))
    else:
        slash_path = normalized.replace("/", os.sep)
        dotted_path = normalized.replace(".", os.sep).replace("/", os.sep)
        candidates.extend([slash_path, dotted_path])
        if os.sep in dotted_path:
            candidates.append(os.path.dirname(dotted_path))

        for source_root in SOURCE_ROOTS:
            candidates.append(os.path.join(repo_path, source_root, slash_path))
            candidates.append(os.path.join(repo_path, source_root, dotted_path))
            if os.sep in dotted_path:
                candidates.append(os.path.join(repo_path, source_root, os.path.dirname(dotted_path)))

    expanded: list[str] = []
    for candidate in candidates:
        expanded.extend(_expand_candidate(candidate))

    return [os.path.normpath(path) for path in expanded]



def _build_indexes(repo_path: str, files: list[str]) -> tuple[dict[str, str], dict[str, list[str]]]:
    normalized_files: dict[str, str] = {}
    basename_index: dict[str, list[str]] = defaultdict(list)
    for path in files:
        norm = os.path.normpath(path)
        normalized_files[norm.lower()] = norm
        stem = os.path.splitext(os.path.basename(norm))[0].lower()
        basename_index[stem].append(norm)

        relative = os.path.relpath(norm, repo_path)
        without_ext = os.path.splitext(relative)[0].replace(os.sep, ".").lower()
        basename_index[without_ext].append(norm)
    return normalized_files, basename_index


def _best_basename_match(source_file: str, matches: list[str]) -> str | None:
    if len(matches) == 1:
        return matches[0]
    if not matches:
        return None

    source_parts = set(os.path.normpath(source_file).lower().split(os.sep))
    ranked = sorted(
        matches,
        key=lambda path: len(source_parts.intersection(os.path.normpath(path).lower().split(os.sep))),
        reverse=True,
    )
    return ranked[0]


def _looks_like_local_reference(token: str, basename_index: dict[str, list[str]]) -> bool:
    normalized = _normalize_import_token(token)
    if not normalized:
        return False
    if normalized.startswith((".", "/")) or "/" in normalized:
        return True

    dotted_parts = normalized.strip(".").split(".")
    first_part = dotted_parts[0].lower()
    last_part = dotted_parts[-1].lower()
    return (
        first_part in SOURCE_ROOTS
        or first_part in basename_index
        or last_part in basename_index
    )


def _resolve_local_target(
    source_file: str,
    token: str,
    repo_path: str,
    normalized_files: set[str] | dict[str, str],
    basename_index: dict[str, list[str]],
) -> str | None:
    source_dir = os.path.dirname(source_file)
    file_map = (
        {f.lower(): f for f in normalized_files}
        if isinstance(normalized_files, (set, list, tuple))
        else normalized_files
    )
    for candidate in _possible_paths(source_dir, repo_path, token):
        abs_candidate = candidate
        if not os.path.isabs(candidate):
            abs_candidate = os.path.normpath(os.path.join(repo_path, candidate))
        matched = file_map.get(abs_candidate.lower())
        if matched:
            return matched

    normalized_token = _normalize_import_token(token)
    fallback_keys = {
        os.path.splitext(os.path.basename(normalized_token))[0].lower(),
        normalized_token.replace("/", ".").strip(".").lower(),
        normalized_token.replace(".", "/").split("/")[-1].lower(),
    }
    for key in fallback_keys:
        target = _best_basename_match(source_file, basename_index.get(key, []))
        if target:
            return target

    return None




def module_name_from_path(repo_path: str, file_path: str) -> str:
    relative = os.path.relpath(file_path, repo_path)
    parts = relative.split(os.sep)
    lowered_parts = [part.lower() for part in parts]

    for idx, part in enumerate(lowered_parts):
        if part in EXTERNAL_DIR_HINTS and idx < len(parts) - 1:
            return parts[idx]

    if len(parts) <= 1:
        return _infer_root_feature_module(parts[0])

    # Strip Maven/Gradle boilerplate like src/main/java or src/test/java
    if len(parts) >= 4 and lowered_parts[0] == "src" and lowered_parts[1] in {"main", "test"} and lowered_parts[2] in {"java", "kotlin"}:
        meaningful_parts = parts[3:-1] if len(parts) > 4 else [parts[3]]
        return "src/" + "/".join(meaningful_parts[:2])

    top = parts[0]
    lowered_top = top.lower()
    if lowered_top in {"tests", "test", "__tests__", "spec"}:
        return "tests"

    if lowered_top in {"assets", "static", "public"} and len(parts) > 2:
        return f"{top}/{parts[1]}"
    if lowered_top in SOURCE_ROOTS and len(parts) > 2:
        second = parts[1]
        if second.lower() in {"main", "test"} and len(parts) > 3:
            return f"{top}/{second}/{parts[2]}"
        return f"{top}/{second}"
    return top



def build_connectivity(
    repo_path: str, dep_map: dict[str, list[str]]
) -> tuple[list[tuple[str, str]], dict[tuple[str, str], int], int]:
    """
    Build:
    1) file-level local edges (relative path -> relative path)
    2) module-level weighted edges (src_module, dst_module) -> count
    3) unresolved dependency count
    """
    files = list(dep_map.keys())
    normalized_files, basename_index = _build_indexes(repo_path, files)

    file_edges: set[tuple[str, str]] = set()
    module_edges: dict[tuple[str, str], int] = defaultdict(int)
    unresolved_count = 0

    for source_file, raw_dependencies in dep_map.items():
        source_abs = os.path.normpath(source_file)
        source_rel = os.path.relpath(source_abs, repo_path)
        src_module = module_name_from_path(repo_path, source_abs)

        for raw_dep in raw_dependencies:
            token = _extract_token(raw_dep)
            if not token:
                continue
            target_abs = _resolve_local_target(
                source_abs, token, repo_path, normalized_files, basename_index
            )
            if not target_abs:
                if _looks_like_local_reference(token, basename_index):
                    unresolved_count += 1
                continue

            target_rel = os.path.relpath(target_abs, repo_path)
            file_edges.add((source_rel, target_rel))

            dst_module = module_name_from_path(repo_path, target_abs)
            module_edges[(src_module, dst_module)] += 1

    return sorted(file_edges), dict(module_edges), unresolved_count

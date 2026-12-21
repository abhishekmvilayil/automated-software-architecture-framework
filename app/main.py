from __future__ import annotations

import os
import sys
from collections import defaultdict
from pathlib import Path
from time import perf_counter

import matplotlib.pyplot as plt
import streamlit as st

# Ensure sibling package imports (src.*) work no matter where Streamlit is launched from.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.analysis.architecture_builder import build_architecture, split_architecture_modules
from src.analysis.architecture_intelligence import build_architecture_quality_summary
from src.analysis.architecture_violations import (
    analyze_circular_dependencies,
    analyze_layer_violations,
    compute_architecture_health_score,
)
from src.analysis.comment_generator import generate_comment
from src.analysis.complexity_analyzer import analyze_repository_complexity
from src.analysis.connectivity_analyzer import build_connectivity, module_name_from_path
from src.analysis.dependency_intelligence import build_dependency_quality_summary
from src.analysis.intent_analyzer import build_file_intent_map, summarize_module_intents
from src.analysis.module_purpose import get_module_purpose
from src.analysis.suggestion_engine import generate_suggestions
from src.analyzers.language_router import analyze_file, detect_language
from src.core.dependency_builder import build_dependency_map
from src.core.file_scanner import scan_files
from src.core.repository_loader import clone_repo
from src.visualization.document_exporter import (
    build_docx_bytes,
    build_markdown_report,
    build_pdf_bytes,
)
from src.visualization.graph_visualizer import (
    build_graph,
    build_module_graph,
    draw_graph,
    draw_module_graph,
)
from src.visualization.graphml_exporter import export_dot, export_graphml, export_json
from src.visualization.report_generator import generate_report


def to_relative(path: str, base: str) -> str:
    try:
        return os.path.relpath(path, base)
    except ValueError:
        return path


st.set_page_config(
    page_title="Automated Software Architecture Framework",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS styling for visual excellence
st.markdown(
    """
    <style>
    .main-header {
        font-size: 2.2rem;
        font-weight: 800;
        color: #0F172A;
        margin-bottom: 0.2rem;
    }
    .sub-header {
        font-size: 1.05rem;
        color: #475569;
        margin-bottom: 1.5rem;
    }
    .metric-card {
        background: linear-gradient(135deg, #F8FAFC 0%, #EFF6FF 100%);
        border: 1px solid #E2E8F0;
        border-radius: 12px;
        padding: 1rem 1.2rem;
        text-align: center;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05);
    }
    .metric-label {
        font-size: 0.85rem;
        font-weight: 600;
        color: #64748B;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    .metric-value {
        font-size: 1.8rem;
        font-weight: 800;
        color: #2563EB;
    }
    .health-badge {
        font-size: 1.1rem;
        font-weight: 700;
        padding: 6px 14px;
        border-radius: 20px;
        color: white;
        display: inline-block;
        margin-top: 4px;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }
    .stTabs [data-baseweb="tab"] {
        height: 48px;
        white-space: pre;
        border-radius: 8px;
        font-weight: 600;
    }
    .hero-card {
        background: #F8FAFC;
        border: 1px solid #E2E8F0;
        border-radius: 12px;
        padding: 1.2rem;
        margin-bottom: 1rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown('<div class="main-header">⚡ Automated Software Architecture Framework</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="sub-header">Transform any GitHub repo or local codebase into architecture diagrams, dependency maps, health audits, code intent classification, and onboarding reports.</div>',
    unsafe_allow_html=True,
)

with st.sidebar:
    st.header("⚙️ Repository Target")
    default_input = st.session_state.get("target_path", "")
    repo_url = st.text_input(
        "GitHub URL or Local Folder Path",
        value=default_input,
        placeholder="https://github.com/user/repo or D:/my-project",
        help="Paste a public GitHub repo URL or enter a local folder path.",
    )
    analyze_btn = st.button("🚀 Analyze Repository", type="primary", use_container_width=True)

    st.markdown("---")
    st.markdown("### 💡 Preset Demos")
    if st.button("📁 Analyze Self (Current Framework Workspace)", use_container_width=True):
        st.session_state["target_path"] = str(PROJECT_ROOT)
        st.rerun()

    st.markdown("---")
    st.markdown("### 🌐 Supported Languages")
    st.markdown("• **Python** (`.py`)")
    st.markdown("• **JavaScript / TypeScript** (`.js`, `.ts`, `.jsx`, `.tsx`)")
    st.markdown("• **Java** (`.java`)")
    st.markdown("• **PHP** (`.php`)")
    st.markdown("• **Go** (`.go`) | **Rust** (`.rs`) | **C/C++** (`.cpp`, `.h`)")

if analyze_btn or st.session_state.get("target_path"):
    target_path = repo_url.strip() if analyze_btn else st.session_state.get("target_path", "").strip()
    if not target_path:
        st.error("Please enter a valid GitHub repository URL or local directory path.")
    else:
        try:
            analysis_started_at = perf_counter()
            with st.spinner("Ingesting repository source tree..."):
                repo_path = clone_repo(target_path)

            with st.spinner("Scanning code files & detecting tech stack..."):
                files = scan_files(repo_path)
                language_stats: dict[str, int] = defaultdict(int)
                for file_path in files:
                    lang = detect_language(file_path)
                    if lang:
                        language_stats[lang] += 1

            if not files:
                st.warning("No supported source code files found in the specified location.")
            else:
                with st.spinner("Building dependency graph, AST relationships, and architecture models..."):
                    dep_map = build_dependency_map(files, analyze_file)
                    architecture = build_architecture(repo_path, files)
                    internal_architecture, external_architecture = split_architecture_modules(architecture)
                    internal_files_set = {
                        file_path for module_files in internal_architecture.values() for file_path in module_files
                    }
                    internal_dep_map = {
                        file_path: dependencies
                        for file_path, dependencies in dep_map.items()
                        if file_path in internal_files_set
                    }
                    file_edges, module_edges, unresolved_dependencies = build_connectivity(
                        repo_path, internal_dep_map
                    )

                    file_to_module: dict[str, str] = {
                        to_relative(path, repo_path): module_name_from_path(repo_path, path) for path in files
                    }
                    internal_modules = set(internal_architecture.keys())

                    internal_file_edges = [
                        (src, dst)
                        for src, dst in file_edges
                        if file_to_module.get(src) in internal_modules
                        and file_to_module.get(dst) in internal_modules
                    ]
                    if not internal_file_edges:
                        internal_file_edges = file_edges

                    internal_module_edges = {
                        (src, dst): weight
                        for (src, dst), weight in module_edges.items()
                        if src in internal_modules and dst in internal_modules and src != dst
                    }
                    if not internal_module_edges:
                        internal_module_edges = module_edges

                    graph_architecture = internal_architecture

                    # Graphs & Analytics
                    dependency_graph = build_graph(internal_file_edges)
                    module_graph = build_module_graph(graph_architecture, internal_module_edges)
                    file_intent_map = build_file_intent_map(list(internal_files_set), repo_path)
                    module_intent_map = summarize_module_intents(repo_path, graph_architecture)
                    suggestions = generate_suggestions(internal_dep_map, internal_module_edges, unresolved_dependencies)
                    architecture_quality = build_architecture_quality_summary(
                        graph_architecture,
                        internal_module_edges,
                        unresolved_dependencies,
                    )
                    dependency_quality = build_dependency_quality_summary(
                        internal_file_edges,
                        file_to_module,
                    )
                    
                    # Health & Violations
                    layer_violations = analyze_layer_violations(internal_file_edges, file_to_module)
                    dependency_cycles = analyze_circular_dependencies(internal_file_edges)
                    complexity_metrics = analyze_repository_complexity(list(internal_files_set))
                    
                    health_score = compute_architecture_health_score(
                        total_files=len(files),
                        file_edges=internal_file_edges,
                        module_edges=internal_module_edges,
                        unresolved_count=unresolved_dependencies,
                        violations=layer_violations,
                        cycles=dependency_cycles,
                        avg_complexity=complexity_metrics["avg_complexity"],
                    )

                    module_connection_rows = [
                        {"from_module": src, "to_module": dst, "connections": weight}
                        for (src, dst), weight in sorted(
                            internal_module_edges.items(), key=lambda item: item[1], reverse=True
                        )
                    ]

                    summary = {
                        "files_analyzed": len(files),
                        "modules_identified": len(graph_architecture),
                        "dependency_links": len(internal_file_edges),
                        "module_links": len(module_connection_rows),
                    }
                    
                    # Onboarding Reports
                    onboarding_report_md = build_markdown_report(
                        repo_url=target_path,
                        summary=summary,
                        language_stats=dict(sorted(language_stats.items(), key=lambda item: item[0])),
                        module_intent_map=module_intent_map,
                        module_connections=module_connection_rows,
                        suggestions=suggestions,
                        health_info=health_score,
                        complexity_info=complexity_metrics,
                    )
                    onboarding_report_docx = build_docx_bytes(onboarding_report_md)
                    onboarding_report_pdf = build_pdf_bytes(onboarding_report_md)

                    # Export Formats
                    graphml_str = export_graphml(dependency_graph)
                    dot_str = export_dot(dependency_graph)
                    json_str = export_json(dependency_graph, file_to_module)

                total_seconds = perf_counter() - analysis_started_at
                st.success(f"Analysis complete in {total_seconds:.2f} seconds.")

                # Executive Dashboard Metric Row
                col1, col2, col3, col4, col5 = st.columns(5)
                with col1:
                    st.markdown(
                        f'<div class="metric-card"><div class="metric-label">Files Analyzed</div><div class="metric-value">{len(files)}</div></div>',
                        unsafe_allow_html=True,
                    )
                with col2:
                    st.markdown(
                        f'<div class="metric-card"><div class="metric-label">Health Rating</div><div class="metric-value" style="color:{health_score["badge_color"]}">{health_score["score"]}/100</div></div>',
                        unsafe_allow_html=True,
                    )
                with col3:
                    st.markdown(
                        f'<div class="metric-card"><div class="metric-label">Maintainability</div><div class="metric-value">{complexity_metrics["avg_maintainability"]}</div></div>',
                        unsafe_allow_html=True,
                    )
                with col4:
                    st.markdown(
                        f'<div class="metric-card"><div class="metric-label">Modules Mapped</div><div class="metric-value">{len(graph_architecture)}</div></div>',
                        unsafe_allow_html=True,
                    )
                with col5:
                    st.markdown(
                        f'<div class="metric-card"><div class="metric-label">Analysis Speed</div><div class="metric-value">{total_seconds:.1f}s</div></div>',
                        unsafe_allow_html=True,
                    )

                st.markdown("<br>", unsafe_allow_html=True)

                # Tabbed Interface
                tab1, tab2, tab3, tab4, tab5, tab6, tab7 = st.tabs(
                    [
                        "🏆 Health & Violations",
                        "🏛️ Architecture Diagram",
                        "📦 Module Groupings & Intent",
                        "🔗 File Dependency Graph",
                        "📊 Code Complexity",
                        "🧠 Intent & Comments",
                        "📄 Reports & Exports",
                    ]
                )

                with tab1:
                    st.subheader("Architecture Health & Governance Audit")
                    st.markdown(
                        f'Overall Grade: <span class="health-badge" style="background-color:{health_score["badge_color"]}">{health_score["grade"]}</span>',
                        unsafe_allow_html=True,
                    )
                    st.markdown("<br>", unsafe_allow_html=True)

                    hcol1, hcol2, hcol3 = st.columns(3)
                    with hcol1:
                        st.metric("Layer Violations", health_score["violation_count"])
                    with hcol2:
                        st.metric("Dependency Cycles", health_score["cycle_count"])
                    with hcol3:
                        st.metric("Unresolved Local Refs", health_score["unresolved_count"])

                    st.markdown("---")
                    st.markdown("### ⚠️ Architectural Layer Violations")
                    st.caption("Layer breaches occur when lower-level layers (Data, Core, Shared) depend on higher-level layers (Presentation, Interface).")
                    if layer_violations:
                        st.dataframe(layer_violations, use_container_width=True)
                    else:
                        st.success("No architectural layer breaches detected! Clean separation of concerns.")

                    st.markdown("### 🔄 Dependency Cycles")
                    st.caption("Cycles indicate tight coupling between modules where circular imports exist.")
                    if dependency_cycles:
                        for idx, cycle in enumerate(dependency_cycles, 1):
                            st.warning(f"Cycle #{idx}: " + " ➔ ".join(cycle) + f" ➔ {cycle[0]}")
                    else:
                        st.success("No circular dependency loops detected in resolved file graph.")

                with tab2:
                    st.subheader("High-Level Layered Architecture Diagram")
                    st.caption(
                        "Modules are grouped into semantic architectural layers. Arrows indicate direction and strength of internal dependencies."
                    )
                    fig_mod = draw_module_graph(module_graph, graph_architecture)
                    st.pyplot(fig_mod, clear_figure=True)
                    plt.close(fig_mod)

                    with st.expander("🔍 Architecture Quality Insights", expanded=True):
                        for observation in architecture_quality["observations"]:
                            st.markdown(f"• {observation}")
                        st.markdown("#### Module Layer Classification")
                        st.dataframe(architecture_quality["layer_rows"], use_container_width=True)
                        if architecture_quality["hubs"]:
                            st.markdown("#### Top Integration Hubs")
                            st.dataframe(architecture_quality["hubs"], use_container_width=True)

                with tab3:
                    st.subheader("Module-Wise Grouping & Purpose")
                    for module_name, module_files in sorted(
                        graph_architecture.items(), key=lambda item: item[0]
                    ):
                        module_intent = module_intent_map.get(module_name, "No intent detected.")
                        with st.expander(f"📁 **{module_name}** ({len(module_files)} files)", expanded=False):
                            st.markdown(f"**Dominant Intent:** {module_intent}")
                            st.markdown("**Contained Files:**")
                            for file_path in module_files[:30]:
                                st.markdown(f"- `{to_relative(file_path, repo_path)}`")
                            if len(module_files) > 30:
                                st.caption(f"...and {len(module_files) - 30} more files.")

                    st.subheader("Inter-Module Connection Matrix")
                    if module_connection_rows:
                        st.dataframe(module_connection_rows, use_container_width=True)
                    else:
                        st.info("No inter-module connections detected.")

                with tab4:
                    st.subheader("File-Level Dependency Graph")
                    st.caption(
                        "Detailed node graph of source file imports. Red edges highlight cross-module dependencies."
                    )
                    fig_graph = draw_graph(dependency_graph, file_to_module, graph_architecture)
                    st.pyplot(fig_graph, clear_figure=True)
                    plt.close(fig_graph)

                    with st.expander("🔍 Dependency Insights & Hotspots", expanded=True):
                        for observation in dependency_quality["observations"]:
                            st.markdown(f"• {observation}")
                        if dependency_quality["hotspots"]:
                            st.markdown("#### Highest-Impact Files")
                            st.dataframe(dependency_quality["hotspots"], use_container_width=True)
                        if dependency_quality["module_crossings"]:
                            st.markdown("#### Strongest Cross-Module Coupling Paths")
                            st.dataframe(dependency_quality["module_crossings"], use_container_width=True)

                with tab5:
                    st.subheader("Code Complexity & Maintainability Index")
                    ccol1, ccol2, ccol3, ccol4 = st.columns(4)
                    with ccol1:
                        st.metric("Total SLOC", complexity_metrics["total_sloc"])
                    with ccol2:
                        st.metric("Avg Cyclomatic Complexity", complexity_metrics["avg_complexity"])
                    with ccol3:
                        st.metric("Avg Maintainability Index", f"{complexity_metrics['avg_maintainability']}/100")
                    with ccol4:
                        st.metric("High-Risk Files", complexity_metrics["high_risk_count"])

                    st.markdown("---")
                    st.markdown("### 🔥 High-Risk Refactoring Targets")
                    if complexity_metrics["high_risk_files"]:
                        st.dataframe(complexity_metrics["high_risk_files"], use_container_width=True)
                    else:
                        st.success("No high-risk files detected! All analyzed files maintain low to moderate complexity.")

                    st.markdown("### 📋 Complete File Complexity Table")
                    st.dataframe(complexity_metrics["file_metrics"], use_container_width=True)

                with tab6:
                    st.subheader("File-Level Intent & Comment Engine")
                    intent_rows = []
                    for file_path in sorted(internal_files_set)[:50]:
                        rel_path = to_relative(file_path, repo_path)
                        intent_rows.append(
                            {
                                "File Path": rel_path,
                                "Module": file_to_module.get(rel_path, "Root"),
                                "Generated Comment": generate_comment(file_path),
                                "Inferred Purpose": get_module_purpose(file_path),
                                "Inferred Intent": file_intent_map.get(rel_path, "N/A"),
                            }
                        )
                    st.dataframe(intent_rows, use_container_width=True)

                with tab7:
                    st.subheader("Improvement Recommendations & Export Reports")
                    st.markdown("#### 💡 Structural Recommendations")
                    for suggestion in suggestions:
                        st.markdown(f"• {suggestion}")

                    st.markdown("---")
                    st.subheader("📥 Download Onboarding Documentation")
                    st.caption("Generate complete onboarding documentation formatted for new engineers and technical reviewers.")

                    dcol1, dcol2, dcol3 = st.columns(3)
                    with dcol1:
                        st.download_button(
                            label="⬇️ Download Markdown (.md)",
                            data=onboarding_report_md,
                            file_name="repository_onboarding_report.md",
                            mime="text/markdown",
                            use_container_width=True,
                        )
                    with dcol2:
                        if onboarding_report_docx is not None:
                            st.download_button(
                                label="⬇️ Download Word (.docx)",
                                data=onboarding_report_docx,
                                file_name="repository_onboarding_report.docx",
                                mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                                use_container_width=True,
                            )
                        else:
                            st.info("DOCX export unavailable (requires `python-docx`).")
                    with dcol3:
                        if onboarding_report_pdf is not None:
                            st.download_button(
                                label="⬇️ Download PDF (.pdf)",
                                data=onboarding_report_pdf,
                                file_name="repository_onboarding_report.pdf",
                                mime="application/pdf",
                                use_container_width=True,
                            )
                        else:
                            st.info("PDF export unavailable (requires `reportlab`).")

                    st.markdown("---")
                    st.subheader("🕸️ Download Graph Data Models (Gephi / Graphviz / Cytoscape)")
                    st.caption("Export dependency structure into industry-standard graph file formats.")

                    gcol1, gcol2, gcol3 = st.columns(3)
                    with gcol1:
                        st.download_button(
                            label="⬇️ Download GraphML (.graphml)",
                            data=graphml_str,
                            file_name="architecture_graph.graphml",
                            mime="application/xml",
                            use_container_width=True,
                        )
                    with gcol2:
                        st.download_button(
                            label="⬇️ Download Graphviz (.dot)",
                            data=dot_str,
                            file_name="architecture_graph.dot",
                            mime="text/plain",
                            use_container_width=True,
                        )
                    with gcol3:
                        st.download_button(
                            label="⬇️ Download JSON (.json)",
                            data=json_str,
                            file_name="architecture_graph.json",
                            mime="application/json",
                            use_container_width=True,
                        )

                    with st.expander("👀 Preview Onboarding Document", expanded=False):
                        st.markdown(onboarding_report_md)

        except Exception as error:  # noqa: BLE001
            st.error(f"Analysis failed: {error}")
            st.exception(error)
else:
    # Landing Page Hero Section when no repository is selected
    st.markdown(
        """
        <div class="hero-card">
            <h3>Welcome to Automated Software Architecture Framework!</h3>
            <p>Paste a <b>GitHub Repository URL</b> or a <b>Local Directory Path</b> in the sidebar to run an automated architectural analysis.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown(
            """
            #### 🏆 Architecture Health & Governance
            - Automated Health Score (A to F scale)
            - Layer violation & breach detector
            - Circular dependency chain solver
            """
        )
    with col2:
        st.markdown(
            """
            #### 🏛️ Layered Architecture Graphs
            - Top-level semantic layer mapping
            - File-level AST dependency graphs
            - Coupling & integration hub metrics
            """
        )
    with col3:
        st.markdown(
            """
            #### 📄 Executive Reports & Data Exports
            - Export to Markdown, DOCX, and PDF
            - Export to GraphML (Gephi), DOT (Graphviz), and JSON
            - Code intent classification & maintainability index
            """
        )

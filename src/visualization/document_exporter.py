from __future__ import annotations

from io import BytesIO


def build_markdown_report(
    repo_url: str,
    summary: dict[str, int],
    language_stats: dict[str, int],
    module_intent_map: dict[str, str],
    module_connections: list[dict[str, str | int]],
    suggestions: list[str],
    health_info: dict[str, object] | None = None,
    complexity_info: dict[str, object] | None = None,
) -> str:
    lines: list[str] = []

    lines.append("# Automated Software Architecture Framework")
    lines.append("## Professional Repository Onboarding & Architecture Report")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("### 1. Purpose & Scope")
    lines.append(
        "This document is an automated architectural intelligence report designed to help software engineers, "
        "architects, and reviewers rapidly comprehend an unfamiliar codebase. It synthesizes dependency maps, "
        "semantic module groupings, component responsibilities, and structural recommendations."
    )
    lines.append("")
    lines.append("### 2. Repository Overview")
    lines.append(f"- **Target Repository:** `{repo_url}`")
    lines.append("")
    lines.append("### 3. Executive Metrics & Health Score")
    lines.append(f"- **Total Source Files Analyzed:** {summary.get('files_analyzed', 0)}")
    lines.append(f"- **Architecture Modules Identified:** {summary.get('modules_identified', 0)}")
    lines.append(f"- **Resolved Dependency Links:** {summary.get('dependency_links', 0)}")
    lines.append(f"- **Inter-Module Dependency Connections:** {summary.get('module_links', 0)}")
    if health_info:
        lines.append(f"- **Architecture Health Rating:** {health_info.get('grade', 'N/A')} (Score: {health_info.get('score', 'N/A')}/100)")
        lines.append(f"- **Architectural Layer Breaches:** {health_info.get('violation_count', 0)}")
        lines.append(f"- **Dependency Cycles Detected:** {health_info.get('cycle_count', 0)}")
    if complexity_info:
        lines.append(f"- **Total Source Lines of Code (SLOC):** {complexity_info.get('total_sloc', 0)}")
        lines.append(f"- **Average Maintainability Index:** {complexity_info.get('avg_maintainability', 0)} / 100")
        lines.append(f"- **Average Cyclomatic Complexity:** {complexity_info.get('avg_complexity', 0)}")
        lines.append(f"- **High Risk Code Files:** {complexity_info.get('high_risk_count', 0)}")
    lines.append("")
    lines.append("### 4. Language & Technology Breakdown")
    for language, count in sorted(language_stats.items(), key=lambda item: item[0]):
        lines.append(f"- **{language.capitalize()}:** {count} file(s)")
    lines.append("")
    lines.append("### 5. Static Analysis Methodology")
    lines.append("1. **Repository Ingestion:** Git clone & recursive source tree discovery.")
    lines.append("2. **AST & Import Analysis:** Language-specific import parsing (Python AST, JS/TS ESM/CJS, Java packages, PHP namespaces).")
    lines.append("3. **Link Resolution:** Multi-candidate relative path resolution and module mapping.")
    lines.append("4. **Architecture Synthesis:** Layer classification, coupling metrics, and structural recommendations.")
    lines.append("")
    lines.append("### 6. Module Structure & Intent Mapping")
    for module_name, intent in sorted(module_intent_map.items(), key=lambda item: item[0]):
        lines.append(f"- **`{module_name}`**: {intent}")
    lines.append("")
    lines.append("### 7. Module Connectivity")
    if module_connections:
        for row in module_connections:
            lines.append(
                f"- **`{row['from_module']}`** ➔ **`{row['to_module']}`** "
                f"({row['connections']} internal reference link(s))"
            )
    else:
        lines.append("- *No inter-module dependency connections detected.*")
    lines.append("")
    lines.append("### 8. Structural Recommendations")
    for suggestion in suggestions:
        lines.append(f"- {suggestion}")
    lines.append("")
    lines.append("---")
    lines.append("*Report generated automatically by Automated Software Architecture Framework.*")

    return "\n".join(lines)



def build_docx_bytes(markdown_report: str) -> bytes | None:
    try:
        from docx import Document
        from docx.shared import Pt, RGBColor
    except ImportError:
        return None

    document = Document()
    lines = markdown_report.splitlines()

    for line in lines:
        stripped = line.strip()
        if not stripped:
            continue
        if stripped.startswith("# "):
            p = document.add_heading(stripped[2:], level=1)
            p.runs[0].font.color.rgb = RGBColor(15, 23, 42)
        elif stripped.startswith("## "):
            p = document.add_heading(stripped[3:], level=2)
            p.runs[0].font.color.rgb = RGBColor(37, 99, 235)
        elif stripped.startswith("### "):
            p = document.add_heading(stripped[4:], level=3)
            p.runs[0].font.color.rgb = RGBColor(71, 85, 105)
        elif stripped.startswith("- "):
            document.add_paragraph(stripped[2:], style="List Bullet")
        else:
            document.add_paragraph(stripped)

    buffer = BytesIO()
    document.save(buffer)
    return buffer.getvalue()


def build_pdf_bytes(markdown_report: str) -> bytes | None:
    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.styles import getSampleStyleSheet
        from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer
    except ImportError:
        return None

    styles = getSampleStyleSheet()
    story = []

    for line in markdown_report.splitlines():
        stripped = line.strip()
        if not stripped or stripped == "---":
            story.append(Spacer(1, 6))
            continue

        if stripped.startswith("# "):
            story.append(Paragraph(f"<b><font size=16 color='#0F172A'>{stripped[2:]}</font></b>", styles["Title"]))
        elif stripped.startswith("## "):
            story.append(Paragraph(f"<b><font size=13 color='#2563EB'>{stripped[3:]}</font></b>", styles["Heading2"]))
        elif stripped.startswith("### "):
            story.append(Paragraph(f"<b><font size=11 color='#334155'>{stripped[4:]}</font></b>", styles["Heading3"]))
        elif stripped.startswith("- "):
            story.append(Paragraph(f"• {stripped[2:]}", styles["BodyText"]))
        else:
            story.append(Paragraph(stripped, styles["BodyText"]))
        story.append(Spacer(1, 3))

    buffer = BytesIO()
    document = SimpleDocTemplate(buffer, pagesize=A4)
    document.build(story)
    return buffer.getvalue()


# Automated Software Architecture Framework

Prototype system that takes a GitHub repository URL and generates:
- Dependency graph
- Architecture diagram (module-level)
- File-level dependency graph
- Module connection map
- Module-wise grouping
- File-level comments
- Intent of code (file + module intent summary)
- Simple improvement suggestions
- Professional onboarding report export (`.md`, `.docx`, `.pdf`)

## Tech Stack
- Python
- Streamlit
- NetworkX
- Matplotlib
- GitPython

## Project Structure
```text
automated-software-architecture-framework/
├── app/
│   └── main.py
├── src/
│   ├── core/
│   │   ├── repository_loader.py
│   │   ├── file_scanner.py
│   │   └── dependency_builder.py
│   ├── analyzers/
│   │   ├── python_analyzer.py
│   │   ├── java_analyzer.py
│   │   ├── js_analyzer.py
│   │   └── language_router.py
│   ├── analysis/
│   │   ├── architecture_builder.py
│   │   ├── comment_generator.py
│   │   ├── module_purpose.py
│   │   └── suggestion_engine.py
│   └── visualization/
│       ├── graph_visualizer.py
│       └── report_generator.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Local Setup
1. Clone this repository.
2. Create virtual environment:
   - Windows:
     ```powershell
     python -m venv venv
     .\venv\Scripts\activate
     ```
   - macOS/Linux:
     ```bash
     python -m venv venv
     source venv/bin/activate
     ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Run app:
   ```bash
   streamlit run app/main.py
   ```

## 4-Person Team Ownership
- Person 1 (Core): `src/core/*`
- Person 2 (Analyzers): `src/analyzers/*`
- Person 3 (Graph + Reports): `src/visualization/*`
- Person 4 (UI + Advanced Analysis Integration): `app/main.py`, `src/analysis/*`

## Branch Strategy (Required)
Each person works only on their own branch:
- `core-module`
- `analyzer-module`
- `graph-module`
- `ui-analysis-module`

Daily workflow:
```bash
git checkout main
git pull
git checkout <your-branch>
git merge main
# code changes
git add .
git commit -m "Meaningful update message"
git push origin <your-branch>
```
Then open a Pull Request to merge into `main`.

## 12-Day Execution Timeline
1. Day 1: Environment setup for all team members.
2. Day 2: `repository_loader.py` + Streamlit skeleton.
3. Day 3: `file_scanner.py` and show file counts in UI.
4. Day 4: Python analyzer working end-to-end.
5. Day 5: Java analyzer + language router.
6. Day 6: Dependency map + graph rendering.
7. Day 7: Architecture grouping module.
8. Day 8: Comment + module purpose modules.
9. Day 9: Suggestion engine + report generator.
10. Day 10: Full integration in `app/main.py`.
11. Day 11: Testing with 2-3 real GitHub repos.
12. Day 12: Final fixes + deployment + presentation prep.

## Current Scope vs Future Scope
- Current scope:
  - Python/Java/JS/PHP static dependency analysis
  - Rule-based architecture and intent analysis
  - Downloadable onboarding documentation in Markdown, DOCX, and PDF (if export libraries are installed)
- Future scope:
  - Deep AST parsing
  - AI semantic summarization
  - Expanded language support

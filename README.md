# Automated Software Architecture Discovery and Analysis Framework

**A Hybrid Static Analysis and Graph-Based Framework for Automated Software Architecture Recovery**

## 1. Project Overview

Understanding an unfamiliar software project can be challenging, especially when the codebase contains multiple files, modules, dependencies, and programming languages.

Developers often spend considerable time manually exploring source code to understand its structure, functionality, and relationships between different components.

The **Automated Software Architecture Discovery and Analysis Framework** aims to simplify this process by automatically analyzing existing GitHub repositories and generating understandable architectural information.

The framework accepts a GitHub repository URL, scans its source code, identifies dependencies, discovers module relationships, and generates architectural insights along with structured software onboarding documentation.

It combines static source-code analysis, dependency extraction, graph-based analysis, and rule-based techniques to recover architectural information from existing software projects.

The primary goal is to help developers, software architects, and new team members understand unfamiliar codebases more efficiently.

---

## 2. Problem Statement

Understanding the architecture of an existing software repository requires developers to manually inspect source-code files, identify dependencies, understand module responsibilities, and determine relationships between different components.

This process becomes increasingly difficult as software projects grow in size and complexity.

Existing documentation may also be incomplete, outdated, or unavailable.

Therefore, there is a need for an automated framework that analyzes source-code repositories, identifies architectural relationships, visualizes dependencies, and generates meaningful documentation to improve software comprehension and onboarding.

---

## 3. Project Objectives

The main objectives of this project are:

1. To automate software architecture discovery from existing GitHub repositories.
2. To identify dependencies and relationships between source-code files.
3. To generate file-level and module-level dependency visualizations.
4. To group related files into logical software modules.
5. To generate file-level code explanations and module-purpose summaries.
6. To identify potential architectural issues and provide improvement suggestions.
7. To generate structured software onboarding documentation.
8. To reduce the time and effort required to understand unfamiliar software projects.

---

## 4. Key Features

### 4.1 Repository Analysis
- Accepts a GitHub repository URL as input.
- Clones the repository for analysis.
- Scans source-code files automatically.
- Identifies supported programming languages.

### 4.2 Dependency Analysis
- Extracts file-level dependencies.
- Identifies relationships between source-code files.
- Constructs dependency graphs.
- Analyzes connections between different modules.

### 4.3 Software Architecture Discovery
- Groups related files into logical modules.
- Generates module-level architecture diagrams.
- Provides module connection maps.
- Visualizes the overall software structure.

### 4.4 Code Understanding
- Generates file-level code comments and explanations.
- Provides file-level intent summaries.
- Generates module-wise purpose descriptions.
- Helps developers understand the responsibilities of different components.

### 4.5 Architecture Analysis
- Identifies potential architectural issues using rule-based analysis.
- Analyzes dependency relationships.
- Provides simple code and architecture improvement suggestions.
- Supports basic software complexity and connectivity analysis.

### 4.6 Automated Documentation Generation

Generates downloadable software onboarding reports in:

- Markdown (`.md`)
- Microsoft Word (`.docx`)
- PDF (`.pdf`)

These reports provide structured information about repository organization, dependencies, modules, and architectural insights.

Export availability depends on the required document-generation libraries being installed.

---

## 5. System Workflow

The framework follows a sequence of analysis stages:

1. **Repository Input:** The user provides a GitHub repository URL.
2. **Repository Cloning:** The repository is cloned into a local workspace.
3. **File Scanning:** Source-code files are identified and categorized.
4. **Language Detection:** Supported programming languages are identified.
5. **Dependency Extraction:** Dependencies and relationships between files are extracted.
6. **Architecture Recovery:** Related files are grouped into logical modules.
7. **Graph Generation:** File-level and module-level dependency graphs are generated.
8. **Architectural Analysis:** Module connections, complexity, and potential architectural issues are analyzed.
9. **Code Understanding:** File-level explanations and module-purpose summaries are generated.
10. **Suggestion Generation:** Potential improvements are identified using rule-based analysis.
11. **Report Generation:** A structured software onboarding report is generated for download.

---

## 6. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application development |
| Streamlit | Interactive web-based user interface |
| NetworkX | Dependency graph construction and analysis |
| Matplotlib | Graph visualization |
| GitPython | GitHub repository cloning and Git operations |
| Pytest | Application and module testing |

Additional libraries required for document generation and other implemented features are maintained in `requirements.txt`.

---

## 7. Supported Programming Languages

The framework includes language-specific analyzers for:

- Python
- Java
- JavaScript
- PHP
- C++
- Go
- Rust

The language routing mechanism directs source files to their respective analyzers.

**Note:** The level of analysis depends on the implementation of each language analyzer. Support for a language does not necessarily imply complete dependency recovery for every language construct.

---

## 8. Project Architecture and Directory Structure

The project follows a modular architecture that separates repository processing, language-specific analysis, architectural analysis, visualization, and user-interface responsibilities.

```text
automated-software-architecture-framework/
│
├── app/
│   └── main.py
│
├── src/
│   │
│   ├── core/
│   │   ├── repository_loader.py
│   │   ├── file_scanner.py
│   │   └── dependency_builder.py
│   │
│   ├── analyzers/
│   │   ├── cpp_analyzer.py
│   │   ├── go_analyzer.py
│   │   ├── java_analyzer.py
│   │   ├── js_analyzer.py
│   │   ├── language_router.py
│   │   ├── php_analyzer.py
│   │   ├── python_analyzer.py
│   │   └── rust_analyzer.py
│   │
│   ├── analysis/
│   │   ├── architecture_builder.py
│   │   ├── architecture_intelligence.py
│   │   ├── architecture_violations.py
│   │   ├── comment_generator.py
│   │   ├── complexity_analyzer.py
│   │   ├── connectivity_analyzer.py
│   │   ├── dependency_intelligence.py
│   │   ├── intent_analyzer.py
│   │   ├── module_purpose.py
│   │   └── suggestion_engine.py
│   │
│   └── visualization/
│       ├── document_exporter.py
│       ├── graph_visualizer.py
│       ├── graphml_exporter.py
│       └── report_generator.py
│
├── tests/
│   ├── __init__.py
│   ├── test_analyzers.py
│   ├── test_connectivity.py
│   └── test_health_and_complexity.py
│
├── deliverables/
│
├── requirements.txt
├── .gitignore
├── README.md
└── run_streamlit.ps1
```

*Note: This represents the main project structure. Refer to the repository for the complete and latest list of files.*

### Module Responsibilities

| Module | Responsibility |
|---|---|
| `app/` | Streamlit user interface |
| `core/` | Repository loading, file scanning, and dependency construction |
| `analyzers/` | Language-specific source-code analysis |
| `analysis/` | Architecture recovery, intent analysis, complexity analysis, and suggestions |
| `visualization/` | Dependency graph visualization and documentation generation |
| `tests/` | Application and module testing |
| `deliverables/` | Project reports and academic documentation |

---

## 9. Installation and Setup

Follow the instructions below to install and run the framework locally.

### 9.1 Prerequisites

Make sure the following software is installed:

- Python 3.10 or later.
- Git.
- pip (Python package manager).

Python version compatibility should be checked against the dependencies in `requirements.txt`.

### 9.2 Clone the Repository

Open a terminal or PowerShell and execute:

```bash
git clone https://github.com/abhishekmvilayil/automated-software-architecture-framework.git
```

Navigate to the project directory:

```bash
cd automated-software-architecture-framework
```

### 9.3 Create a Virtual Environment

A virtual environment keeps project dependencies separate from other Python applications.

**Windows (PowerShell):**

Create the environment:

```powershell
python -m venv venv
```

Activate it:

```powershell
.\venv\Scripts\Activate.ps1
```

If PowerShell blocks script execution, run:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Then activate the environment again:

```powershell
.\venv\Scripts\Activate.ps1
```

**Linux / macOS:**

Create the environment:

```bash
python3 -m venv venv
```

Activate it:

```bash
source venv/bin/activate
```

### 9.4 Install Dependencies

Upgrade pip:

```bash
python -m pip install --upgrade pip
```

Install all required dependencies:

```bash
pip install -r requirements.txt
```

Wait until the installation completes successfully.

### 9.5 Run the Application

Make sure you are inside the project root directory and the virtual environment is activated.

Execute the following command:

```bash
streamlit run app/main.py
```

This is the main application execution command.

After successful execution, Streamlit will display a local address in the terminal, typically:

```text
Local URL: http://localhost:8501
```

Open the address in your web browser to access the application.

**Alternative Windows execution:**

The project also includes a PowerShell launcher:

```powershell
.\run_streamlit.ps1
```

The launcher can be used as an alternative to the direct Streamlit command, provided its configuration is correct.

### 9.6 Using the Framework

1. Open the application in your browser.
2. Enter a valid GitHub repository URL.
3. Start the repository analysis.
4. Allow the framework to scan the repository.
5. Explore the generated dependency graphs and architecture insights.
6. Review file-level and module-level analysis.
7. Examine the generated improvement suggestions.
8. Download the onboarding report in the available formats.

---

## 10. Running Tests

The project includes a test directory for validating individual components and application functionality.

Install pytest if it is not already included in the project dependencies:

```bash
pip install pytest
```

Run the complete test suite from the project root directory:

```bash
python -m pytest tests/
```

To run tests with detailed output:

```bash
python -m pytest tests/ -v
```

Individual test files can also be executed when required.

---

## 11. Team Collaboration and Contribution

This project is developed collaboratively by a four-member team.

Each team member is assigned specific development responsibilities to maintain modularity and reduce conflicts during integration.

### 11.1 Team Responsibilities

| Team Member | Responsibility | Assigned Directory |
|---|---|---|
| Person 1 | Core Repository Processing | `src/core/` |
| Person 2 | Language-Specific Analyzers | `src/analyzers/` |
| Person 3 | Graph Visualization and Report Generation | `src/visualization/` |
| Person 4 | User Interface and Advanced Analysis Integration | `app/`, `src/analysis/` |

### 11.2 Branch Strategy

Each team member works on a separate Git branch.

| Team Member | Branch Name |
|---|---|
| Person 1 | `core-module` |
| Person 2 | `analyzer-module` |
| Person 3 | `graph-module` |
| Person 4 | `ui-analysis-module` |

### 11.3 Initial Branch Setup

After accepting the GitHub collaborator invitation, each member should clone the repository:

```bash
git clone https://github.com/abhishekmvilayil/automated-software-architecture-framework.git
```

Navigate into the project directory:

```bash
cd automated-software-architecture-framework
```

Create and switch to the assigned branch.

For example, Person 1:

```bash
git checkout -b core-module
```

Other members should use their respective branch names.

Push the newly created branch to GitHub:

```bash
git push -u origin core-module
```

Replace `core-module` with the assigned branch name.

### 11.4 Daily Development Workflow

Before starting new work, update the local main branch:

```bash
git checkout main
git pull origin main
```

Switch to your assigned branch:

```bash
git checkout core-module
```

Merge the latest main branch changes into your working branch:

```bash
git merge main
```

Make the required code changes.

Stage the changes:

```bash
git add .
```

Commit the changes:

```bash
git commit -m "Implement repository dependency analysis"
```

Push the changes:

```bash
git push origin core-module
```

### 11.5 Pull Request Process

After completing a development task:

1. Open the GitHub repository.
2. Navigate to the Pull Requests section.
3. Create a new Pull Request.
4. Select the member's branch as the source branch.
5. Select `main` as the target branch.
6. Provide a meaningful description of the changes.
7. Review and test the changes.
8. Merge the Pull Request into `main` after approval.

**Important:** Team members should avoid directly pushing their development changes to `main`. Development contributions should be integrated through Pull Requests.

---

## 12. Development Timeline

The project is planned to be developed over approximately 10 weeks by a four-member team.

The development process follows an incremental approach, starting with requirement analysis and system design, followed by implementation, integration, testing, and documentation.

| Week | Development Activity | Expected Outcome |
|---|---|---|
| Week 1 | Requirement analysis, literature review, technology selection, and project planning. | Finalized requirements and technology stack. |
| Week 2 | System architecture design, project structure setup, GitHub configuration, and development environment setup. | Initial project structure and development environment. |
| Week 3 | Implementation of repository loading, GitHub repository cloning, and source-code file scanning. | Repository processing and file identification modules. |
| Week 4 | Development of Python, Java, JavaScript, and PHP language analyzers and language routing. | Language-specific analysis modules. |
| Week 5 | Implementation of dependency extraction and file-level dependency identification. | File-level dependency relationships. |
| Week 6 | Development of module grouping, architecture recovery, and module connection analysis. | Module-level architecture representation. |
| Week 7 | Implementation of dependency graph visualization, file-level comments, and module-purpose analysis. | Architecture diagrams and code understanding features. |
| Week 8 | Development of architecture improvement suggestions and automated onboarding report generation. | Analysis insights and downloadable documentation. |
| Week 9 | Integration of modules with the Streamlit interface, functional testing, and debugging. | Integrated working prototype. |
| Week 10 | Testing with multiple GitHub repositories, performance improvements, documentation, deployment, and presentation preparation. | Tested prototype and final project documentation. |

### Development Approach

The project follows an incremental and modular development approach.

Each team member is assigned specific responsibilities, and independently developed modules are integrated through GitHub branches and Pull Requests.

Regular testing and integration are performed throughout development to identify errors and ensure compatibility between modules.

---

## 13. Current Scope

The current prototype focuses on the following capabilities:

- GitHub repository-based source-code analysis.
- Python, Java, JavaScript, and PHP static dependency analysis.
- Additional language analyzer implementations for C++, Go, and Rust.
- File-level dependency identification.
- Module-level architecture recovery.
- Dependency graph construction and visualization.
- Rule-based architecture and code-intent analysis.
- File-level comments and module-purpose summaries.
- Basic architecture improvement suggestions.
- Downloadable onboarding documentation in Markdown, DOCX, and PDF formats, subject to the required export libraries being installed.

---

## 14. Future Enhancements

The following capabilities are considered potential future improvements:

- Advanced Abstract Syntax Tree (AST)-based source-code parsing.
- AI-powered semantic code summarization.
- Improved module-purpose identification.
- Expanded programming language support, including C#, Ruby, and additional languages.
- Advanced architectural pattern detection.
- Improved dependency and architecture violation detection.
- Interactive architecture exploration.
- Enhanced code quality and maintainability analysis.
- Integration with additional software development tools.

---

## 15. Limitations

As a prototype framework, the system has certain limitations:

- Static dependency extraction may not identify all dynamic dependencies.
- Analysis accuracy depends on the implementation of individual language analyzers.
- Complex runtime behavior cannot be fully recovered through static analysis alone.
- Generated code comments and intent descriptions may require manual verification.
- Large repositories may require additional processing time and resources.
- Architecture suggestions are preliminary and should be reviewed by developers.
- The completeness of architecture recovery depends on the source code and available dependency information.

---

## 16. Expected Benefits

The framework aims to provide the following benefits:

1. Reduces manual effort in understanding unfamiliar software repositories.
2. Improves visibility into file-level and module-level dependencies.
3. Provides visual representations of software architecture.
4. Helps developers understand the purpose of individual files and modules.
5. Supports faster onboarding of developers into existing projects.
6. Provides structured documentation for software maintenance.
7. Encourages better understanding of software organization and dependencies.

---

## 17. Repository Information

**Project Name:** Automated Software Architecture Discovery and Analysis Framework

**Development Type:** Academic Prototype

**Team Size:** Four Members

**Programming Language:** Python

**User Interface:** Streamlit

**Version Control:** Git and GitHub

**GitHub Repository:**

https://github.com/abhishekmvilayil/automated-software-architecture-framework

---

## 18. Project Status

**Status: Prototype Development**

The framework is being developed collaboratively by a four-member team.

The project focuses on implementing repository analysis, language-specific dependency extraction, architecture recovery, graph visualization, code understanding, and automated software onboarding documentation.

The system is intended to demonstrate how static analysis and graph-based techniques can assist in recovering and understanding software architecture from existing source-code repositories.

---

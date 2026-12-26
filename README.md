# NeuroWeave

**AI-Powered JVM Dependency Intelligence and Relationship Analysis**

NeuroWeave is an intelligent dependency analysis system designed to help developers understand, investigate, and resolve complex relationships within Java application ecosystems.

By combining dependency graph analysis, AI-assisted reasoning, and constraint-solving techniques, NeuroWeave examines how software components interact, identifies dependency conflicts, and evaluates potential version upgrades.

Rather than treating dependencies as isolated packages, NeuroWeave models their relationships to provide a deeper understanding of the structure and compatibility of JVM applications.

## Features

- **Dependency Graph Analysis:** Parses Maven POM files, resolves transitive dependencies, and constructs graphs representing relationships between software components.
- **Conflict Detection:** Scans JAR files for duplicate classes and identifies selected JVM linkage errors.
- **AI-Assisted Reasoning:** Integrates Ollama and locally hosted language models to interpret dependency findings and generate explanations.
- **Dependency Intelligence:** Retrieves available dependency versions from Maven Central and examines potential compatibility issues.
- **Intelligent Upgrade Analysis:** Evaluates candidate dependency upgrades in isolated Maven projects to identify potentially incompatible changes.
- **Constraint-Based Reasoning:** Uses SAT and SMT solvers, including PySAT and Z3, to model dependency-version selection and evaluate constraints.
- **JVM Runtime Inspection:** Discovers running Java processes and examines runtime information using `jcmd`.

## Technology Stack

| Category | Technologies |
|---|---|
| Programming Languages | Python, Java |
| AI Integration | Ollama, LLMs |
| Constraint Solving | PySAT, Z3 |
| Dependency Analysis | Maven, NetworkX |
| Backend | FastAPI |
| Frontend | HTML, CSS, JavaScript |
| JVM Inspection | jcmd |

## Architecture

NeuroWeave combines multiple analysis components to examine dependency relationships and investigate compatibility across JVM applications.

- **Dependency Analysis Layer:** Extracts direct and transitive dependencies from Maven projects.
- **Relationship Modeling Layer:** Represents dependency structures through interconnected graph nodes and edges.
- **Intelligence Layer:** Uses locally hosted language models to interpret analysis results.
- **Constraint-Solving Layer:** Applies SAT and SMT techniques to evaluate dependency-version combinations.
- **Upgrade Evaluation Layer:** Tests potential upgrades in isolated Maven environments.
- **Runtime Inspection Layer:** Examines Java processes and JVM runtime information.

## Installation

Clone the repository:

```bash
git clone https://github.com/KrishanKuttuva/NeuroWeave.git
cd NeuroWeave
```

Create and activate a Python virtual environment:

```bash
python3 -m venv venv
source venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

For AI-assisted analysis, install [Ollama](https://ollama.com/) and pull the required model:

```bash
ollama pull llama3.2
```

## Running the Application

Start the application:

```bash
uvicorn app.web:app --reload
```

Open the dashboard:

```text
http://127.0.0.1:8000
```

Check API health:

```bash
curl http://127.0.0.1:8000/api/health
```

Run dependency analysis:

```bash
curl -X POST http://127.0.0.1:8000/api/analyze
```

## Project Structure

```text
NeuroWeave/
├── app/
│   ├── ai/          # AI-assisted dependency analysis
│   ├── analyzer/    # Dependency parsing and conflict detection
│   ├── jvm/         # JVM runtime inspection
│   ├── models/      # Data models
│   ├── solvers/     # SAT and SMT constraint solving
│   ├── upgrades/    # Dependency upgrade evaluation
│   ├── static/      # Web dashboard
│   ├── main.py
│   └── web.py
├── examples/        # Example constraint configurations
├── pom.xml
├── requirements.txt
└── README.md
```

## Development History

The original concept and initial implementation of NeuroWeave date back to September 2024, when I first encountered JVM dependency conflicts while working with Java applications.

In December 2026, I revisited the project and substantially expanded its architecture and capabilities. The redevelopment focused on moving beyond conventional dependency inspection toward a more intelligent approach to understanding software component relationships.

The expanded implementation introduced:

- Maven dependency analysis and transitive dependency resolution.
- Dependency relationship modeling and graph construction.
- Duplicate-class detection across JAR files.
- JVM process discovery and runtime inspection.
- AI-assisted dependency analysis using locally hosted language models.
- SAT- and SMT-based dependency-version constraint solving.
- Isolated dependency upgrade evaluation.

The current implementation represents a substantial redevelopment of the original project, rather than a project first created in December 2026.

---

**NeuroWeave — Connecting Software Dependencies Through Intelligent Reasoning.**
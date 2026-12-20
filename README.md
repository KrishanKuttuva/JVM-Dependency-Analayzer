# JVM Dependency Analyzer

An AI-assisted Java dependency analysis tool that helps developers investigate dependency conflicts, inspect JVM applications, and evaluate dependency-version combinations.

## Features

- **Maven Dependency Analysis:** Parses POM files, resolves transitive dependencies, and builds dependency graphs.
- **Conflict Detection:** Scans JAR files for duplicate classes and classifies selected JVM linkage errors.
- **AI-Assisted Analysis:** Uses Ollama and a local LLM to explain dependency findings.
- **Version Explorer:** Retrieves available dependency versions from Maven Central.
- **Upgrade Advisor:** Tests candidate dependency upgrades in isolated Maven projects.
- **SAT and SMT Solvers:** Models dependency-version selection using PySAT and Z3.
- **JVM Monitor:** Discovers running Java processes and inspects runtime information using jcmd.

## Technology Stack

Python, Java, Maven, FastAPI, NetworkX, PySAT, Z3, Ollama, HTML, CSS, and JavaScript.

## Installation

Clone the repository:

```bash
git clone https://github.com/KrishanKuttuva/JVM-Dependency-Analayzer.git
cd JVM-Dependency-Analayzer
```

Create a virtual environment:

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

For AI-assisted explanations, install Ollama and pull the model:

```bash
ollama pull llama3.2
```

## Running the Application

Start the dashboard:

```bash
uvicorn app.web:app --reload
```

Open http://127.0.0.1:8000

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
app/
├── ai/          # Local LLM analysis
├── analyzer/    # Dependency parsing and conflict detection
├── jvm/         # JVM runtime inspection
├── solvers/     # SAT and SMT solvers
├── upgrades/    # Dependency upgrade testing
├── static/      # Web dashboard
├── main.py
└── web.py
examples/        # Example constraint configurations
pom.xml
requirements.txt
README.md
```

## Development History

The original concept and initial implementation of this project
date back to September 2024, when I first encountered JVM dependency
conflicts while working with Java applications.

I revisited and substantially expanded the project in December 2026,
rebuilding its architecture and introducing additional capabilities,
including:

- Maven dependency analysis and transitive dependency resolution.
- Duplicate-class detection across JAR files.
- Live JVM process inspection.
- AI-assisted conflict analysis using a locally hosted LLM.
- SAT- and SMT-based dependency-version constraint solving.
- Isolated dependency upgrade testing.

The current GitHub version represents the expanded implementation.
The recent commit activity reflects this update and publication,
rather than the beginning of the original project.

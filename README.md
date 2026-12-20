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

## Limitations

- Duplicate-class scanning does not prove complete binary compatibility.
- JVM error classification operates on supplied log text.
- Available versions are not necessarily compatible versions.
- SAT and SMT results depend on supplied candidate versions and constraints.
- Successful Maven upgrade checks do not guarantee behavioral compatibility.
- AI-generated explanations should be verified against dependency evidence.

## License

No license has been specified yet.


from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.encoders import jsonable_encoder
from pydantic import BaseModel, Field
from app.upgrades.upgrade_advisor import DependencyUpgradeAdvisor
from concurrent.futures import ThreadPoolExecutor
from app.analyzer.pom_parser import MavenParser
from app.analyzer.conflict_detector import ConflictDetector
from app.analyzer.version_finder import VersionFinder
from app.jvm.inspector import JVMInspector
from app.ai.ollama_analyzer import OllamaAnalyzer

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DASHBOARD = Path(__file__).parent / "static" / "index.html"

app = FastAPI(
    title="JVM Dependency Analyzer",
    description="Dependency intelligence and JVM diagnostics",
    version="1.1.0"
)

class UpgradeTestRequest(BaseModel):
    group_id: str = Field(min_length=1, max_length=255)
    artifact_id: str = Field(min_length=1, max_length=255)
    candidate_version: str = Field(min_length=1, max_length=100)

version_finder = VersionFinder()


@app.get("/")
def dashboard():
    return FileResponse(DASHBOARD)


@app.get("/api/health")
def health():
    return {
        "status": "online",
        "project": PROJECT_ROOT.name
    }


@app.post("/api/analyze")
def analyze():
    try:
        parser = MavenParser(str(PROJECT_ROOT))
        dependency_data = parser.analyze()

        detector = ConflictDetector()
        scan_result = detector.scan_maven_dependencies(
            str(PROJECT_ROOT)
        )

        # Pass the actual conflict list to the AI, not the
        # surrounding scan-result dictionary.
        detected_conflicts = scan_result.get("duplicates", [])

        inspector = JVMInspector()
        java_processes = inspector.list_java_processes()

        ai = OllamaAnalyzer()
        ai_analysis = ai.explain_conflicts(
            detected_conflicts,
            dependency_data["direct_dependencies"]
        )

        return jsonable_encoder({
            "project": PROJECT_ROOT.name,
            "project_path": str(PROJECT_ROOT),
            "dependency_data": dependency_data,
            "duplicate_classes": scan_result,
            "detected_conflicts": detected_conflicts,
            "java_processes": java_processes,
            "ai_analysis": ai_analysis
        })

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Analysis failed: {str(error)}"
        )



@app.get("/api/versions")
def get_dependency_versions():
    try:
        parser = MavenParser(str(PROJECT_ROOT))
        dependency_data = parser.analyze()

        nodes = dependency_data["dependency_graph"]["nodes"]

        unique_dependencies = {}

        for node in nodes:
            if node.get("project_root"):
                continue

            key = (node["group"], node["artifact"])
            unique_dependencies[key] = node["version"]

        dependency_items = list(unique_dependencies.items())

        # Query Maven Central concurrently instead of one at a time.
        with ThreadPoolExecutor(max_workers=8) as executor:
            results = list(
                executor.map(
                    lambda item: version_finder.get_versions(
                        item[0][0],
                        item[0][1],
                        item[1]
                    ),
                    dependency_items
                )
            )

        return jsonable_encoder({
            "project": PROJECT_ROOT.name,
            "source": "Maven Central",
            "dependency_count": len(results),
            "dependencies": results
        })

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Version lookup failed: {str(error)}"
        )


@app.post("/api/upgrade-test")
def test_dependency_upgrade(request: UpgradeTestRequest):
    try:
        advisor = DependencyUpgradeAdvisor(
            project_path=PROJECT_ROOT
        )

        result = advisor.test_upgrade(
            group_id=request.group_id,
            artifact_id=request.artifact_id,
            candidate_version=request.candidate_version
        )

        return jsonable_encoder(result)

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Upgrade test failed: {str(error)}"
        )


# ==========================================
# LIVE JVM CONNECTION API
# ==========================================

from fastapi import HTTPException
from app.jvm.inspector import JVMInspector

jvm_inspector = JVMInspector()


@app.get("/api/jvm/processes")
def get_jvm_processes():
    """Return Java processes currently running on this machine."""

    result = jvm_inspector.list_java_processes()

    if result.get("error"):
        raise HTTPException(
            status_code=500,
            detail=result["error"]
        )

    return result


@app.get("/api/jvm/inspect/{pid}")
def inspect_jvm_process(pid: int):
    """Inspect a selected running JVM."""

    result = jvm_inspector.inspect_process(pid)

    if result.get("error"):
        raise HTTPException(
            status_code=400,
            detail=result["error"]
        )

    return result


from pathlib import Path
from fastapi.responses import FileResponse

@app.get("/jvm")
def jvm_dashboard():
    dashboard_file = Path(__file__).parent / "static" / "jvm.html"
    return FileResponse(dashboard_file)


from app.jvm.dependency_scanner import RuntimeDependencyScanner

runtime_dependency_scanner = RuntimeDependencyScanner()


@app.get("/api/jvm/dependencies/{pid}")
def scan_jvm_dependencies(pid: int):
    try:
        return runtime_dependency_scanner.analyze_process(pid)
    except Exception as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )



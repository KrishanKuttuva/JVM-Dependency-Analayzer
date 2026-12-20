
import argparse
import json
from pathlib import Path

from app.analyzer.pom_parser import MavenParser
from app.analyzer.conflict_detector import ConflictDetector
from app.analyzer.heuristic_ranker import HeuristicRanker
from app.jvm.inspector import JVMInspector
from app.solvers.sat_solver import DependencySATSolver
from app.solvers.smt_solver import DependencySMTSolver
from app.ai.ollama_analyzer import OllamaAnalyzer
from app.report_generator import ReportGenerator


def analyze_project(project_path):
    print("\n[1/6] Reading Maven dependencies...")

    parser = MavenParser(project_path)
    dependency_results = parser.analyze()

    print(f"Found {len(dependency_results['direct_dependencies'])} direct dependencies.")

    print("\n[2/6] Detecting duplicate classes...")

    detector = ConflictDetector()
    duplicate_results = detector.scan_maven_dependencies(project_path)

    duplicates = duplicate_results.get("duplicates", [])
    print(f"Found {len(duplicates)} duplicate classes.")

    print("\n[3/6] Inspecting running JVMs...")

    inspector = JVMInspector()
    processes = inspector.list_java_processes()

    print(f"Found {len(processes)} Java processes.")

    print("\n[4/6] Analyzing conflicts with local AI...")

    ai = OllamaAnalyzer()

    ai_analysis = ai.explain_conflicts(
        duplicates,
        dependency_results["direct_dependencies"]
    )

    print("\n[5/6] Generating report...")

    results = {
        "dependencies": dependency_results["direct_dependencies"],
        "resolution": dependency_results["resolution"],
        "dependency_graph": dependency_results["dependency_graph"],
        "duplicate_scan": duplicate_results,
        "duplicates": duplicates,
        "jvm_processes": processes,
        "ai_analysis": ai_analysis
    }

    report_generator = ReportGenerator()

    json_report = report_generator.generate(results)
    markdown_report = report_generator.generate_markdown(results)

    print("\n[6/6] Analysis complete.")

    print(f"\nJSON report: {json_report}")
    print(f"Markdown report: {markdown_report}")

    return results


def run_solver_demo():
    print("\n========== SAT / SMT DEMONSTRATION ==========")

    with open("examples/constraints.json") as file:
        constraints = json.load(file)

    artifacts = constraints["artifacts"]
    incompatible = constraints["incompatible"]

    sat_result = DependencySATSolver().solve(
        artifacts,
        incompatible
    )

    smt_result = DependencySMTSolver().solve(
        artifacts,
        incompatible
    )

    ranked = HeuristicRanker().rank(
        artifacts,
        incompatible,
        iterations=1000
    )

    print("\nSAT RESULT:")
    print(json.dumps(sat_result, indent=2))

    print("\nSMT RESULT:")
    print(json.dumps(smt_result, indent=2))

    print("\nHEURISTIC RANKING:")
    print(json.dumps(ranked[:5], indent=2))


def main():
    cli = argparse.ArgumentParser(
        description="JVM Dependency Analyzer"
    )

    cli.add_argument(
        "--project",
        default=".",
        help="Path to Maven project"
    )

    cli.add_argument(
        "--solver-demo",
        action="store_true",
        help="Run SAT, SMT and heuristic demonstrations"
    )

    args = cli.parse_args()

    if args.solver_demo:
        run_solver_demo()
    else:
        analyze_project(args.project)


if __name__ == "__main__":
    main()

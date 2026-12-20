
import shutil
import subprocess
import tempfile
import time
import xml.etree.ElementTree as ET

from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]

IGNORED_DIRECTORIES = {
    ".git",
    "venv",
    ".venv",
    "target",
    "__pycache__",
    ".idea",
    "reports",
}


class DependencyUpgradeAdvisor:

    def __init__(self, project_path=None, timeout=180):
        self.project_path = Path(
            project_path or PROJECT_ROOT
        ).resolve()

        self.timeout = timeout
        self.pom_path = self.project_path / "pom.xml"

        if not self.pom_path.exists():
            raise FileNotFoundError(
                f"No pom.xml found in {self.project_path}"
            )

    def _copy_project(self, destination):
        shutil.copytree(
            self.project_path,
            destination,
            ignore=shutil.ignore_patterns(*IGNORED_DIRECTORIES)
        )

    
    def _update_dependency(
        self,
        pom_path,
        group_id,
        artifact_id,
        candidate_version
    ):
        tree = ET.parse(pom_path)
        root = tree.getroot()

        namespace_uri = (
            "http://maven.apache.org/POM/4.0.0"
        )

        # Preserve Maven's default XML namespace.
        ET.register_namespace("", namespace_uri)

        namespace = f"{{{namespace_uri}}}"

        dependencies_tag = root.find(
            f"{namespace}dependencies"
        )

        if dependencies_tag is None:
            raise ValueError(
                "No direct dependencies section found in pom.xml"
            )

        for dependency in dependencies_tag.findall(
            f"{namespace}dependency"
        ):
            group = dependency.findtext(
                f"{namespace}groupId"
            )

            artifact = dependency.findtext(
                f"{namespace}artifactId"
            )

            if group == group_id and artifact == artifact_id:
                version_element = dependency.find(
                    f"{namespace}version"
                )

                if version_element is None:
                    raise ValueError(
                        "Dependency has no explicit version."
                    )

                original_version = (
                    version_element.text or ""
                ).strip()

                if original_version.startswith("${"):
                    raise ValueError(
                        "Property-managed versions are not supported yet."
                    )

                version_element.text = candidate_version

                tree.write(
                    pom_path,
                    encoding="UTF-8",
                    xml_declaration=True
                )

                return original_version

        raise ValueError(
            f"{group_id}:{artifact_id} is not a direct dependency."
        )


    def _run_maven(self, project_path, command):
        started = time.time()

        try:
            process = subprocess.run(
                command,
                cwd=project_path,
                capture_output=True,
                text=True,
                timeout=self.timeout
            )

            return {
                "passed": process.returncode == 0,
                "return_code": process.returncode,
                "duration_seconds": round(
                    time.time() - started, 2
                ),
                "output": (
                    process.stdout + "\n" + process.stderr
                )[-5000:],
                "timed_out": False
            }

        except subprocess.TimeoutExpired as error:
            output = error.stdout or ""
            if isinstance(output, bytes):
                output = output.decode(errors="replace")

            return {
                "passed": False,
                "return_code": None,
                "duration_seconds": round(
                    time.time() - started, 2
                ),
                "output": str(output)[-5000:],
                "timed_out": True
            }

        except FileNotFoundError:
            return {
                "passed": False,
                "return_code": None,
                "duration_seconds": round(
                    time.time() - started, 2
                ),
                "output": "Maven executable 'mvn' was not found.",
                "timed_out": False
            }

    def test_upgrade(
        self,
        group_id,
        artifact_id,
        candidate_version
    ):
        result = {
            "group_id": group_id,
            "artifact_id": artifact_id,
            "candidate_version": candidate_version,
            "status": "FAILED",
            "original_version": None,
            "checks": {},
            "message": None
        }

        try:
            with tempfile.TemporaryDirectory(
                prefix="jvm-upgrade-test-"
            ) as temporary_directory:

                temporary_project = (
                    Path(temporary_directory) / "project"
                )

                self._copy_project(temporary_project)

                temporary_pom = temporary_project / "pom.xml"

                original_version = self._update_dependency(
                    temporary_pom,
                    group_id,
                    artifact_id,
                    candidate_version
                )

                result["original_version"] = original_version

                if original_version == candidate_version:
                    result["status"] = "UNCHANGED"
                    result["message"] = (
                        "The candidate version is already installed."
                    )
                    return result

                compile_check = self._run_maven(
                    temporary_project,
                    [
                        "mvn",
                        "-B",
                        "-ntp",
                        "-DskipTests",
                        "compile"
                    ]
                )

                result["checks"]["compile"] = compile_check

                if not compile_check["passed"]:
                    result["message"] = (
                        "Maven compilation or dependency resolution failed."
                    )
                    return result

                convergence_check = self._run_maven(
                    temporary_project,
                    [
                        "mvn",
                        "-B",
                        "-ntp",
                        "org.apache.maven.plugins:maven-enforcer-plugin:3.5.0:enforce",
                        "-Drules=dependencyConvergence"
                    ]
                )

                result["checks"]["dependency_convergence"] = (
                    convergence_check
                )

                if not convergence_check["passed"]:
                    result["message"] = (
                        "Compilation passed, but dependency convergence failed."
                    )
                    return result

                result["status"] = "PASSED"
                result["message"] = (
                    "The candidate resolved, compiled, and passed "
                    "the dependency convergence check."
                )

                return result

        except Exception as error:
            result["message"] = str(error)
            return result

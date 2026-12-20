
import zipfile
from pathlib import Path
from collections import defaultdict


class ConflictDetector:

    def scan_jars(self, jar_paths):
        class_locations = defaultdict(list)

        for jar_path in jar_paths:
            path = Path(jar_path)

            if not path.exists() or not path.suffix == ".jar":
                continue

            try:
                with zipfile.ZipFile(path) as jar:
                    for entry in jar.namelist():
                        if entry.endswith(".class") and not entry.startswith("META-INF/"):
                            class_locations[entry].append(str(path))
            except (zipfile.BadZipFile, OSError):
                continue

        duplicates = []

        for class_name, locations in class_locations.items():
            if len(locations) > 1:
                duplicates.append({
                    "class": class_name.replace("/", "."),
                    "locations": locations
                })

        return duplicates

    def scan_maven_dependencies(self, project_path):
        import subprocess

        result = subprocess.run(
            ["mvn", "-q", "dependency:build-classpath",
             "-Dmdep.outputFile=target/analyzer-classpath.txt"],
            cwd=project_path,
            capture_output=True,
            text=True,
            timeout=180
        )

        if result.returncode != 0:
            return {
                "success": False,
                "error": result.stderr[-3000:],
                "duplicates": []
            }

        classpath_file = Path(project_path) / "target/analyzer-classpath.txt"

        if not classpath_file.exists():
            return {
                "success": False,
                "error": "Maven did not generate a classpath file.",
                "duplicates": []
            }

        jar_paths = classpath_file.read_text().strip().split(":")

        return {
            "success": True,
            "duplicates": self.scan_jars(jar_paths)
        }

    def analyze_error_log(self, log):
        patterns = {
            "missing_class": [
                "NoClassDefFoundError",
                "ClassNotFoundException"
            ],
            "method_incompatibility": [
                "NoSuchMethodError"
            ],
            "field_incompatibility": [
                "NoSuchFieldError"
            ],
            "linkage_conflict": [
                "LinkageError"
            ],
            "classloader_conflict": [
                "ClassCastException"
            ]
        }

        detected = []

        for category, signatures in patterns.items():
            for signature in signatures:
                if signature in log:
                    detected.append({
                        "category": category,
                        "signature": signature
                    })

        return detected

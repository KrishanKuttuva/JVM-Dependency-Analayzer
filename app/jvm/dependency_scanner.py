
import os
import re
import zipfile
import subprocess
import shutil
from pathlib import Path
from collections import defaultdict


class RuntimeDependencyScanner:
    """Inspect JAR files on a running JVM's actual classpath."""

    def __init__(self):
        self.jcmd = shutil.which("jcmd")

    def get_classpath(self, pid):
        if not self.jcmd:
            raise RuntimeError("jcmd was not found.")

        result = subprocess.run(
            [self.jcmd, str(int(pid)), "VM.command_line"],
            capture_output=True,
            text=True,
            timeout=20
        )

        if result.returncode != 0:
            raise RuntimeError(
                result.stderr.strip() or "Could not inspect JVM command line."
            )

        match = re.search(
            r"java_class_path \(initial\):\s*(.*?)(?:\nLauncher Type:|$)",
            result.stdout,
            re.DOTALL
        )

        if not match:
            raise RuntimeError(
                "Could not extract the JVM classpath. "
                "This process may use a different launch mechanism."
            )

        raw_classpath = match.group(1).strip()

        if not raw_classpath:
            return []

        return [
            Path(entry)
            for entry in raw_classpath.split(os.pathsep)
            if entry
        ]

    def scan_jar(self, jar_path):
        classes = set()

        try:
            with zipfile.ZipFile(jar_path, "r") as archive:
                for name in archive.namelist():
                    if not name.endswith(".class"):
                        continue

                    if name == "module-info.class" or name.endswith("/module-info.class"):
                        continue

                    if name.endswith("/package-info.class"):
                        continue

                    # Treat multi-release copies as the same logical class.
                    logical_name = re.sub(
                        r"^META-INF/versions/\d+/",
                        "",
                        name
                    )

                    if logical_name.endswith(".class"):
                        classes.add(logical_name)

            return {
                "path": str(jar_path),
                "name": jar_path.name,
                "class_count": len(classes),
                "classes": classes,
                "status": "scanned"
            }

        except (zipfile.BadZipFile, OSError, PermissionError) as error:
            return {
                "path": str(jar_path),
                "name": jar_path.name,
                "class_count": 0,
                "classes": set(),
                "status": "error",
                "error": str(error)
            }

    def analyze_process(self, pid):
        classpath_entries = self.get_classpath(pid)

        jars = []
        directories = []
        missing_entries = []

        for entry in classpath_entries:
            if not entry.exists():
                missing_entries.append(str(entry))
                continue

            if entry.is_dir():
                directories.append(str(entry))
                continue

            if entry.is_file() and entry.suffix.lower() == ".jar":
                jars.append(entry)

        class_owners = defaultdict(list)
        jar_results = []
        scan_errors = []

        for jar in jars:
            result = self.scan_jar(jar)

            if result["status"] == "error":
                scan_errors.append({
                    "jar": result["path"],
                    "error": result["error"]
                })
                continue

            for class_name in result["classes"]:
                class_owners[class_name].append(result["name"])

            jar_results.append({
                "name": result["name"],
                "path": result["path"],
                "class_count": result["class_count"],
                "status": result["status"]
            })

        duplicates = []

        for class_name, owners in class_owners.items():
            if len(owners) > 1:
                duplicates.append({
                    "class": class_name.replace("/", ".").removesuffix(".class"),
                    "jars": owners,
                    "count": len(owners)
                })

        duplicates.sort(
            key=lambda item: (-item["count"], item["class"])
        )

        return {
            "pid": int(pid),
            "classpath_entries": len(classpath_entries),
            "jar_count": len(jars),
            "scanned_jar_count": len(jar_results),
            "directory_count": len(directories),
            "duplicate_class_count": len(duplicates),
            "jars": jar_results,
            "duplicate_classes": duplicates,
            "directories": directories,
            "missing_entries": missing_entries,
            "scan_errors": scan_errors,
            "limitations": [
                "This scans class files present in classpath JARs.",
                "It does not prove binary incompatibility.",
                "It does not enumerate every class dynamically loaded at runtime.",
                "Custom classloaders and dynamically added JARs may require separate inspection."
            ]
        }

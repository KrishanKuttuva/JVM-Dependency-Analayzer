
import subprocess
import psutil
import re
import shutil


class JVMInspector:

    def __init__(self):
        self.jcmd = shutil.which("jcmd")

    def list_java_processes(self):
        """Discover running Java processes."""

        processes = []

        if not self.jcmd:
            return {
                "error": "jcmd not found. Check your JDK installation.",
                "processes": []
            }

        for process in psutil.process_iter(
            ["pid", "name", "cmdline"]
        ):
            try:
                info = process.info
                name = info.get("name") or ""
                cmdline = info.get("cmdline") or []

                if (
                    "java" in name.lower()
                    or any(
                        "java" in str(arg).lower()
                        for arg in cmdline[:2]
                    )
                ):
                    processes.append({
                        "pid": info["pid"],
                        "name": name,
                        "command": " ".join(cmdline)[:500]
                    })

            except (
                psutil.NoSuchProcess,
                psutil.AccessDenied,
                psutil.ZombieProcess
            ):
                continue

        return {
            "processes": sorted(
                processes,
                key=lambda item: item["pid"]
            )
        }

    def inspect_process(self, pid):
        """Inspect a selected running JVM."""

        if not self.jcmd:
            return {"error": "jcmd not found."}

        try:
            pid = int(pid)

            if not psutil.pid_exists(pid):
                return {"error": "Process does not exist."}

            process = psutil.Process(pid)

            result = {
                "pid": pid,
                "process_name": process.name(),
                "status": process.status(),
                "diagnostics": {}
            }

            commands = {
                "command_line": "VM.command_line",
                "system_properties": "VM.system_properties",
                "classloaders": "VM.classloaders",
                "version": "VM.version",
                "flags": "VM.flags"
            }

            for key, command in commands.items():
                try:
                    output = subprocess.run(
                        [self.jcmd, str(pid), command],
                        capture_output=True,
                        text=True,
                        timeout=15
                    )

                    result["diagnostics"][key] = (
                        output.stdout
                        if output.returncode == 0
                        else output.stderr
                    )

                except subprocess.TimeoutExpired:
                    result["diagnostics"][key] = (
                        "Diagnostic command timed out."
                    )

            return result

        except psutil.AccessDenied:
            return {
                "error": "Access denied. Check process permissions."
            }

        except Exception as error:
            return {"error": str(error)}

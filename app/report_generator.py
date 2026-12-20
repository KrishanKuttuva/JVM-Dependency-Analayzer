
import json
from pathlib import Path
from datetime import datetime


class ReportGenerator:

    def generate(self, results, output="reports/analysis_report.json"):
        output_path = Path(output)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        report = {
            "generated_at": datetime.now().isoformat(),
            "analyzer": "JVM Dependency Analyzer",
            "results": results
        }

        output_path.write_text(
            json.dumps(report, indent=4, default=str)
        )

        return str(output_path)

    def generate_markdown(self, results, output="reports/analysis_report.md"):
        output_path = Path(output)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        content = [
            "# JVM Dependency Analyzer Report",
            "",
            f"Generated: {datetime.now().isoformat()}",
            "",
            "## Direct Dependencies",
            ""
        ]

        for dependency in results.get("dependencies", []):
            content.append(
                f"- **{dependency['id']}** — {dependency['version']} "
                f"(scope: {dependency['scope']})"
            )

        content.extend(["", "## Duplicate Classes", ""])

        duplicates = results.get("duplicates", [])

        if not duplicates:
            content.append("No duplicate classes detected.")
        else:
            for duplicate in duplicates:
                content.append(f"- `{duplicate['class']}`")
                for location in duplicate["locations"]:
                    content.append(f"  - {location}")

        content.extend(["", "## AI Analysis", ""])
        content.append(results.get("ai_analysis", "Not available."))

        output_path.write_text("\n".join(content))

        return str(output_path)

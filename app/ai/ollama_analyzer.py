
import requests
import json


class OllamaAnalyzer:

    def __init__(self, model="llama3.2:latest"):
        self.model = model
        self.url = "http://localhost:11434/api/generate"

    def explain_conflicts(self, conflicts, dependencies):

        # Never ask the LLM to invent a conflict when none was detected.
        if not conflicts:
            return (
                "No duplicate-class conflicts were detected by the "
                "current scan. This does not prove that all dependencies "
                "are runtime-compatible. Version convergence, missing "
                "classes, binary incompatibilities, and classloader "
                "issues require separate checks."
            )

        prompt = f"""
You are a JVM dependency analysis assistant.

Analyze ONLY the evidence supplied below.

DIRECT DEPENDENCIES:
{json.dumps(dependencies, indent=2)}

DETECTED CONFLICTS:
{json.dumps(conflicts, indent=2)}

Rules:
- Do not invent conflicts.
- Do not claim two libraries conflict merely because both are present.
- Do not infer duplicate classes unless the evidence identifies the
  same fully qualified class in multiple JAR files.
- Distinguish confirmed findings from possible risks.
- Never invent compatible versions.
- Do not recommend changing versions without supporting evidence.

For each confirmed finding, explain:
1. What was detected.
2. Which classes or JAR files are involved.
3. Why it could cause a runtime problem.
4. What additional tests would verify the issue.

If evidence is insufficient, explicitly say so.
"""

        try:
            response = requests.post(
                self.url,
                json={
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": 0.1
                    }
                },
                timeout=120
            )

            response.raise_for_status()

            return response.json().get(
                "response",
                "No AI explanation returned."
            )

        except requests.RequestException as error:
            return f"Ollama analysis unavailable: {error}"

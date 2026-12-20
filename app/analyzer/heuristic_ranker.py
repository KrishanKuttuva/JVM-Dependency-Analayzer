
import random


class HeuristicRanker:

    def rank(self, artifacts, incompatible, current_versions=None, iterations=500):
        current_versions = current_versions or {}
        candidates = []

        def valid(solution):
            for conflict in incompatible:
                if (
                    solution[conflict["artifact1"]] == conflict["version1"]
                    and solution[conflict["artifact2"]] == conflict["version2"]
                ):
                    return False
            return True

        for _ in range(iterations):
            solution = {
                artifact: random.choice(versions)
                for artifact, versions in artifacts.items()
            }

            if not valid(solution):
                continue

            changes = sum(
                1 for artifact, version in solution.items()
                if artifact in current_versions
                and current_versions[artifact] != version
            )

            preference = sum(
                artifacts[artifact].index(version)
                for artifact, version in solution.items()
            )

            score = preference - (changes * 2)

            candidates.append({
                "solution": solution,
                "score": score,
                "changes": changes
            })

        candidates.sort(key=lambda item: item["score"], reverse=True)

        return candidates[:10]

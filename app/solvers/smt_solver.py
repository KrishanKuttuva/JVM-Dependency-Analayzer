
from z3 import Optimize, Int, Or, sat


class DependencySMTSolver:

    def solve(self, artifacts, incompatible):
        optimizer = Optimize()

        variables = {}
        version_indexes = {}

        for artifact, versions in artifacts.items():
            variable = Int(artifact.replace("-", "_").replace(".", "_"))
            variables[artifact] = variable

            for index, version in enumerate(versions):
                version_indexes[(artifact, version)] = index

            optimizer.add(variable >= 0)
            optimizer.add(variable < len(versions))

        for conflict in incompatible:
            first = variables[conflict["artifact1"]]
            second = variables[conflict["artifact2"]]

            first_index = version_indexes[
                (conflict["artifact1"], conflict["version1"])
            ]

            second_index = version_indexes[
                (conflict["artifact2"], conflict["version2"])
            ]

            optimizer.add(
                Or(first != first_index, second != second_index)
            )

        # Prefer newer versions within each supplied candidate list.
        for artifact, versions in artifacts.items():
            optimizer.maximize(variables[artifact])

        result = optimizer.check()

        if result != sat:
            return {
                "status": str(result),
                "solution": None
            }

        model = optimizer.model()
        solution = {}

        for artifact, versions in artifacts.items():
            index = model.eval(variables[artifact]).as_long()
            solution[artifact] = versions[index]

        return {
            "status": "satisfiable",
            "solution": solution
        }

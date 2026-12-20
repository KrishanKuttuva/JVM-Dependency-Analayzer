
from pysat.solvers import Solver
from itertools import combinations


class DependencySATSolver:

    def solve(self, artifacts, incompatible):
        variable_map = {}
        reverse_map = {}
        next_variable = 1

        for artifact, versions in artifacts.items():
            for version in versions:
                variable_map[(artifact, version)] = next_variable
                reverse_map[next_variable] = (artifact, version)
                next_variable += 1

        clauses = []

        # At least one version must be selected for each artifact.
        for artifact, versions in artifacts.items():
            clauses.append([
                variable_map[(artifact, version)]
                for version in versions
            ])

        # At most one version per artifact.
        for artifact, versions in artifacts.items():
            variables = [
                variable_map[(artifact, version)]
                for version in versions
            ]

            for first, second in combinations(variables, 2):
                clauses.append([-first, -second])

        # Encode incompatible version combinations.
        for conflict in incompatible:
            first = variable_map[
                (conflict["artifact1"], conflict["version1"])
            ]

            second = variable_map[
                (conflict["artifact2"], conflict["version2"])
            ]

            clauses.append([-first, -second])

        with Solver(name="g3", bootstrap_with=clauses) as solver:
            satisfiable = solver.solve()

            if not satisfiable:
                return {
                    "status": "unsatisfiable",
                    "solution": None
                }

            model = solver.get_model()

        solution = {}

        for variable in model:
            if variable > 0 and variable in reverse_map:
                artifact, version = reverse_map[variable]
                solution[artifact] = version

        return {
            "status": "satisfiable",
            "solution": solution
        }

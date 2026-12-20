import re
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path

import networkx as nx


class MavenParser:
    COORDINATE_PATTERN = re.compile(
        r"^([^:\s]+):([^:\s]+):([^:\s]+):([^:\s]+)(?::([^:\s]+))?$"
    )

    TREE_PATTERN = re.compile(
        r"^((?:\|  |   )*)(?:\+-|\\-)\s+(.+)$"
    )

    def __init__(self, project_path="."):
        self.project_path = Path(project_path).resolve()
        self.pom_path = self.project_path / "pom.xml"
        self.graph = nx.DiGraph()
        self.dependencies = []
        self.properties = {}

    def _local_name(self, element):
        return element.tag.split("}")[-1]

    def _child_text(self, element, name, default=""):
        for child in element:
            if self._local_name(child) == name:
                return (child.text or "").strip()
        return default

    def _resolve_property(self, value):
        if not value:
            return value

        for _ in range(10):
            match = re.search(r"\$\{([^}]+)\}", value)
            if not match:
                break

            property_name = match.group(1)
            replacement = self.properties.get(property_name)

            if replacement is None:
                break

            value = value.replace(match.group(0), replacement)

        return value

    def parse_pom(self):
        if not self.pom_path.exists():
            raise FileNotFoundError(f"pom.xml not found: {self.pom_path}")

        root = ET.parse(self.pom_path).getroot()

        # Read project properties.
        for element in root.iter():
            if self._local_name(element) == "properties":
                for prop in element:
                    self.properties[self._local_name(prop)] = (
                        prop.text or ""
                    ).strip()

        # Read direct dependencies only.
        dependencies_element = None

        for child in root:
            if self._local_name(child) == "dependencies":
                dependencies_element = child
                break

        self.dependencies = []

        if dependencies_element is not None:
            for dependency in dependencies_element:
                if self._local_name(dependency) != "dependency":
                    continue

                group = self._resolve_property(
                    self._child_text(dependency, "groupId")
                )
                artifact = self._resolve_property(
                    self._child_text(dependency, "artifactId")
                )
                version = self._resolve_property(
                    self._child_text(dependency, "version")
                )
                scope = self._child_text(dependency, "scope", "compile")

                if not group or not artifact:
                    continue

                item = {
                    "group": group,
                    "artifact": artifact,
                    "version": version or "managed-by-maven",
                    "scope": scope or "compile",
                    "id": f"{group}:{artifact}"
                }

                self.dependencies.append(item)

        return self.dependencies

    def _parse_coordinate(self, coordinate):
        match = self.COORDINATE_PATTERN.match(coordinate.strip())

        if not match:
            return None

        group, artifact, packaging, version, scope = match.groups()

        return {
            "group": group,
            "artifact": artifact,
            "packaging": packaging,
            "version": version,
            "scope": scope or "project"
        }

    def _node_id(self, dependency):
        return (
            f"{dependency['group']}:"
            f"{dependency['artifact']}:"
            f"{dependency['version']}"
        )

    def resolve_transitive_dependencies(self):
        command = [
            "mvn",
            "-Dstyle.color=never",
            "dependency:tree",
            "-Dverbose",
            "-DoutputType=text"
        ]

        try:
            result = subprocess.run(
                command,
                cwd=self.project_path,
                capture_output=True,
                text=True,
                timeout=120
            )
        except (subprocess.TimeoutExpired, FileNotFoundError) as error:
            return {
                "success": False,
                "error": str(error),
                "graph_nodes": 0,
                "graph_edges": 0
            }

        output = result.stdout + "\n" + result.stderr

        if result.returncode != 0:
            return {
                "success": False,
                "error": output[-4000:],
                "graph_nodes": 0,
                "graph_edges": 0
            }

        self.graph = nx.DiGraph()
        stack = []
        root_found = False

        for raw_line in output.splitlines():
            line = raw_line.strip()

            # Remove Maven's logging prefix.
            line = re.sub(r"^\[INFO\]\s*", "", line)

            # Skip empty lines and Maven build messages.
            if not line:
                continue

            tree_match = self.TREE_PATTERN.match(line)

            if tree_match:
                indentation, coordinate = tree_match.groups()
                depth = len(indentation) // 3 + 1

                dependency = self._parse_coordinate(coordinate)

                if dependency is None:
                    continue

                node_id = self._node_id(dependency)

                self.graph.add_node(
                    node_id,
                    **dependency
                )

                # Keep the parent at the preceding depth.
                # Retain only the ancestors at this node's depth.
                stack = stack[:depth]

                if stack:
                    self.graph.add_edge(stack[-1], node_id)

                stack.append(node_id)
                continue

            # Identify the project root coordinate.
            if not root_found:
                dependency = self._parse_coordinate(line)

                if dependency:
                    root_found = True
                    root_id = self._node_id(dependency)

                    self.graph.add_node(
                        root_id,
                        **dependency,
                        project_root=True
                    )

                    stack = [root_id]

        return {
            "success": True,
            "graph_nodes": self.graph.number_of_nodes(),
            "graph_edges": self.graph.number_of_edges()
        }

    def analyze(self):
        direct_dependencies = self.parse_pom()
        resolution = self.resolve_transitive_dependencies()

        graph_nodes = [
            {
                "id": node,
                **self.graph.nodes[node]
            }
            for node in self.graph.nodes
        ]

        graph_edges = [
            {
                "source": source,
                "target": target
            }
            for source, target in self.graph.edges
        ]

        return {
            "project": str(self.project_path),
            "direct_dependencies": direct_dependencies,
            "resolution": resolution,
            "dependency_graph": {
                "nodes": graph_nodes,
                "edges": graph_edges
            }
        }

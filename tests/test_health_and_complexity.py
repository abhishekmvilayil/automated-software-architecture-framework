import os
import tempfile
import unittest
import networkx as nx

from src.analysis.architecture_violations import (
    analyze_circular_dependencies,
    analyze_layer_violations,
    compute_architecture_health_score,
)
from src.analysis.complexity_analyzer import (
    analyze_file_complexity,
    analyze_repository_complexity,
)
from src.visualization.graphml_exporter import export_dot, export_graphml, export_json


class TestHealthAndComplexity(unittest.TestCase):
    def setUp(self):
        self.tmp_dir = tempfile.TemporaryDirectory()

    def tearDown(self):
        self.tmp_dir.cleanup()

    def _create_temp_file(self, filename: str, content: str) -> str:
        path = os.path.join(self.tmp_dir.name, filename)
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        return path

    def test_layer_violations(self):
        file_edges = [
            ("src/db/model.py", "src/ui/view.py"),  # Data importing Presentation -> Violation!
            ("src/ui/view.py", "src/db/model.py"),  # Presentation importing Data -> Allowed
        ]
        file_to_module = {
            "src/db/model.py": "db",
            "src/ui/view.py": "ui",
        }
        violations = analyze_layer_violations(file_edges, file_to_module)
        self.assertEqual(len(violations), 1)
        self.assertEqual(violations[0]["src_layer"], "Data")
        self.assertEqual(violations[0]["dst_layer"], "Presentation")

    def test_circular_dependencies(self):
        file_edges = [
            ("a.py", "b.py"),
            ("b.py", "c.py"),
            ("c.py", "a.py"),
        ]
        cycles = analyze_circular_dependencies(file_edges)
        self.assertEqual(len(cycles), 1)
        self.assertIn("a.py", cycles[0])

    def test_health_score_calculation(self):
        health = compute_architecture_health_score(
            total_files=10,
            file_edges=[("a", "b")],
            module_edges={("modA", "modB"): 1},
            unresolved_count=0,
            violations=[],
            cycles=[],
            avg_complexity=5.0,
        )
        self.assertEqual(health["score"], 100.0)
        self.assertTrue(health["grade"].startswith("A"))

    def test_complexity_analyzer(self):
        code = """
def sample_function(x, y):
    # This is a comment
    if x > 0 and y > 0:
        return x + y
    elif x < 0:
        for i in range(5):
            print(i)
    return 0
"""
        filepath = self._create_temp_file("sample.py", code)
        metrics = analyze_file_complexity(filepath)
        self.assertGreater(metrics["sloc"], 0)
        self.assertGreater(metrics["cyclomatic_complexity"], 1)

        repo_metrics = analyze_repository_complexity([filepath])
        self.assertEqual(len(repo_metrics["file_metrics"]), 1)

    def test_graphml_exporter(self):
        g = nx.DiGraph()
        g.add_edge("moduleA", "moduleB", weight=2)

        graphml = export_graphml(g)
        self.assertIn("<graphml", graphml)

        dot = export_dot(g)
        self.assertIn("digraph SoftwareArchitecture", dot)

        json_export = export_json(g)
        self.assertIn('"source": "moduleA"', json_export)


if __name__ == "__main__":
    unittest.main()

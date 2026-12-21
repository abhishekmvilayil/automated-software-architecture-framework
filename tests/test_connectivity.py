import os
import tempfile
import unittest
from src.analysis.connectivity_analyzer import (
    _extract_token,
    _normalize_import_token,
    _possible_paths,
    _resolve_local_target,
    build_connectivity,
    module_name_from_path,
)


class TestConnectivityAnalyzer(unittest.TestCase):
    def setUp(self):
        self.tmp_dir = tempfile.TemporaryDirectory()
        self.repo_path = self.tmp_dir.name

    def tearDown(self):
        self.tmp_dir.cleanup()

    def _make_file(self, rel_path: str) -> str:
        full_path = os.path.join(self.repo_path, rel_path)
        os.makedirs(os.path.dirname(full_path), exist_ok=True)
        with open(full_path, "w", encoding="utf-8") as f:
            f.write("# dummy")
        return os.path.normpath(full_path)

    def test_relative_python_import_resolution(self):
        scanner = self._make_file(os.path.join("src", "core", "file_scanner.py"))
        builder = self._make_file(os.path.join("src", "core", "dependency_builder.py"))

        normalized_files = {scanner, builder}
        basename_index = {"file_scanner": [scanner], "dependency_builder": [builder]}

        raw_statement = "from .file_scanner import scan_files"
        token = _extract_token(raw_statement)
        target = _resolve_local_target(
            source_file=builder,
            token=token,
            repo_path=self.repo_path,
            normalized_files=normalized_files,
            basename_index=basename_index,
        )
        self.assertEqual(target, scanner)

    def test_java_maven_layout_resolution(self):
        user_model = self._make_file(
            os.path.join("src", "main", "java", "com", "example", "model", "User.java")
        )
        user_service = self._make_file(
            os.path.join("src", "main", "java", "com", "example", "service", "UserService.java")
        )

        normalized_files = {user_model, user_service}
        basename_index = {"user": [user_model], "userservice": [user_service]}

        raw_statement = "import com.example.model.User;"
        token = _extract_token(raw_statement)
        target = _resolve_local_target(
            source_file=user_service,
            token=token,
            repo_path=self.repo_path,
            normalized_files=normalized_files,
            basename_index=basename_index,
        )
        self.assertEqual(target, user_model)

    def test_module_name_from_path(self):
        mod1 = module_name_from_path(
            self.repo_path,
            os.path.join(self.repo_path, "src", "main", "java", "com", "example", "App.java"),
        )
        self.assertEqual(mod1, "src/com/example")

        mod2 = module_name_from_path(
            self.repo_path,
            os.path.join(self.repo_path, "app", "controllers", "user.py"),
        )
        self.assertEqual(mod2, "app/controllers")

    def test_end_to_end_connectivity(self):
        scanner = self._make_file(os.path.join("src", "core", "file_scanner.py"))
        builder = self._make_file(os.path.join("src", "core", "dependency_builder.py"))

        dep_map = {
            builder: ["from .file_scanner import scan_files"],
            scanner: [],
        }

        file_edges, module_edges, unresolved = build_connectivity(self.repo_path, dep_map)
        self.assertEqual(len(file_edges), 1)
        self.assertEqual(unresolved, 0)



if __name__ == "__main__":
    unittest.main()

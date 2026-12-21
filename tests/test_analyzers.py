import os
import tempfile
import unittest
from src.analyzers.python_analyzer import analyze as analyze_python
from src.analyzers.js_analyzer import analyze as analyze_js
from src.analyzers.java_analyzer import analyze as analyze_java
from src.analyzers.php_analyzer import analyze as analyze_php
from src.analyzers.go_analyzer import analyze as analyze_go
from src.analyzers.cpp_analyzer import analyze as analyze_cpp
from src.analyzers.rust_analyzer import analyze as analyze_rust


class TestLanguageAnalyzers(unittest.TestCase):
    def setUp(self):
        self.tmp_dir = tempfile.TemporaryDirectory()

    def tearDown(self):
        self.tmp_dir.cleanup()

    def _create_temp_file(self, filename: str, content: str) -> str:
        path = os.path.join(self.tmp_dir.name, filename)
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        return path

    def test_python_analyzer_absolute_and_relative(self):
        code = """
import os
import sys as system
from src.core.file_scanner import scan_files
from .utils import format_path
from . import helper_module
from ..analyzers import language_router
"""
        filepath = self._create_temp_file("sample.py", code)
        deps = analyze_python(filepath)
        self.assertTrue(any("import os" in d for d in deps))
        self.assertTrue(any("from src.core.file_scanner" in d for d in deps))
        self.assertTrue(any("from .utils" in d for d in deps))
        self.assertTrue(any("from . import helper_module" in d for d in deps))
        self.assertTrue(any("from ..analyzers" in d for d in deps))

    def test_js_analyzer_multiline_and_exports(self):
        code = """
// import fake from 'fake-comment';
/*
import commented from 'commented';
*/
import {
    useState,
    useEffect
} from 'react';
import Header from './components/Header';
export { default as Footer } from './components/Footer';
const module = require('../services/api');
import('../utils/lazy');
"""
        filepath = self._create_temp_file("sample.js", code)
        deps = analyze_js(filepath)
        self.assertIn("react", deps)
        self.assertIn("./components/Header", deps)
        self.assertIn("./components/Footer", deps)
        self.assertIn("../services/api", deps)
        self.assertIn("../utils/lazy", deps)
        self.assertNotIn("fake-comment", deps)
        self.assertNotIn("commented", deps)

    def test_java_analyzer_imports(self):
        code = """
package com.example.service;

import java.util.List;
import static java.lang.Math.max;
import com.example.model.User;

public class UserService {}
"""
        filepath = self._create_temp_file("UserService.java", code)
        deps = analyze_java(filepath)
        self.assertIn("import java.util.List", deps)
        self.assertIn("import java.lang.Math.max", deps)
        self.assertIn("import com.example.model.User", deps)

    def test_php_analyzer_use_and_require(self):
        code = """<?php
namespace App\\Controllers;

use App\\Models\\User;
use App\\Services\\AuthService;
require_once __DIR__ . '/../config/database.php';
"""
        filepath = self._create_temp_file("Controller.php", code)
        deps = analyze_php(filepath)
        self.assertIn("App\\Models\\User", deps)
        self.assertIn("App\\Services\\AuthService", deps)
        self.assertTrue(any("config/database.php" in d for d in deps))

    def test_go_cpp_rust_analyzers(self):
        go_code = """
package main
// import "commented/package"
import (
    "fmt"
    "net/http"
)
import "os"
"""
        go_path = self._create_temp_file("main.go", go_code)
        go_deps = analyze_go(go_path)
        self.assertIn("fmt", go_deps)
        self.assertIn("os", go_deps)
        self.assertNotIn("commented/package", go_deps)

        cpp_code = """
// #include <commented.h>
#include <iostream>
#include "my_header.h"
"""
        cpp_path = self._create_temp_file("main.cpp", cpp_code)
        cpp_deps = analyze_cpp(cpp_path)
        self.assertIn("iostream", cpp_deps)
        self.assertIn("my_header.h", cpp_deps)
        self.assertNotIn("commented.h", cpp_deps)

        rust_code = """
// use commented::module;
use std::collections::HashMap;
pub mod service;
"""
        rust_path = self._create_temp_file("lib.rs", rust_code)
        rust_deps = analyze_rust(rust_path)
        self.assertIn("std::collections::HashMap", rust_deps)
        self.assertIn("mod::service", rust_deps)
        self.assertNotIn("commented::module", rust_deps)


if __name__ == "__main__":
    unittest.main()

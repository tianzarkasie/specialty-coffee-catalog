import ast
import os
import unittest


ROOT_DIR = os.path.dirname(os.path.dirname(__file__))

FORBIDDEN_MANUAL_NAMES = {
    "len",
    "sorted",
    "min",
    "max",
    "sum",
    "abs",
    "set",
    "frozenset",
    "range",
    "enumerate",
    "zip",
    "bisect",
    "heapq",
    "random",
    "math",
    "pandas",
    "numpy",
}

FORBIDDEN_MANUAL_ATTRS = {
    "lower",
    "split",
    "strip",
    "lstrip",
    "rstrip",
    "sort",
    "rank",
    "corr",
    "groupby",
    "value_counts",
    "quantile",
}


def _parse_file(filename):
    path = os.path.join(ROOT_DIR, filename)
    with open(path, "r", encoding="utf-8") as f:
        source = f.read()
    return source, ast.parse(source)


def _inspect_ast(tree):
    imports = set()
    name_calls = []
    attr_calls = []
    pd_calls = []
    set_literals = 0

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                imports.add(alias.name)
        elif isinstance(node, ast.ImportFrom):
            if node.module:
                imports.add(node.module)
        elif isinstance(node, (ast.Set, ast.SetComp)):
            set_literals += 1
        elif isinstance(node, ast.Call):
            if isinstance(node.func, ast.Name):
                name_calls.append(node.func.id)
            elif isinstance(node.func, ast.Attribute):
                attr_calls.append(node.func.attr)
                if isinstance(node.func.value, ast.Name) and node.func.value.id == "pd":
                    pd_calls.append(node.func.attr)

    return {
        "imports": imports,
        "name_calls": name_calls,
        "attr_calls": attr_calls,
        "pd_calls": pd_calls,
        "set_literals": set_literals,
    }


class TestPSDACompliance(unittest.TestCase):
    def test_algorithms_py_zero_forbidden_builtins_and_imports(self):
        _, tree = _parse_file("algorithms.py")
        info = _inspect_ast(tree)
        self.assertEqual(info["imports"], {"time"})
        self.assertEqual(info["set_literals"], 0)
        bad_names = [n for n in info["name_calls"] if n in FORBIDDEN_MANUAL_NAMES]
        bad_attrs = [a for a in info["attr_calls"] if a in FORBIDDEN_MANUAL_ATTRS]
        self.assertEqual(bad_names, [])
        self.assertEqual(bad_attrs, [])

    def test_analytics_py_zero_forbidden_builtins_and_imports(self):
        _, tree = _parse_file("analytics.py")
        info = _inspect_ast(tree)
        self.assertEqual(info["imports"], {"time", "algorithms"})
        self.assertEqual(info["set_literals"], 0)
        bad_names = [n for n in info["name_calls"] if n in FORBIDDEN_MANUAL_NAMES]
        bad_attrs = [a for a in info["attr_calls"] if a in FORBIDDEN_MANUAL_ATTRS]
        self.assertEqual(bad_names, [])
        self.assertEqual(bad_attrs, [])

    def test_app_py_zero_forbidden_builtins_and_pandas_analytics(self):
        _, tree = _parse_file("app.py")
        info = _inspect_ast(tree)
        forbidden_app_names = FORBIDDEN_MANUAL_NAMES - {"pandas"}
        forbidden_app_attrs = FORBIDDEN_MANUAL_ATTRS | {
            "nunique",
            "mean",
            "median",
            "std",
            "var",
            "unique",
            "sort_values",
        }
        self.assertEqual(info["set_literals"], 0)
        bad_names = [n for n in info["name_calls"] if n in forbidden_app_names]
        bad_attrs = [a for a in info["attr_calls"] if a in forbidden_app_attrs]
        self.assertEqual(bad_names, [])
        self.assertEqual(bad_attrs, [])
        self.assertTrue(set(info["pd_calls"]) <= {"read_csv", "DataFrame"})

    def test_no_raw_fuzzy_or_ai_dashes_in_ui_copy(self):
        source, _ = _parse_file("app.py")
        self.assertNotIn("fuzzy", source.lower())
        self.assertNotIn("Salah ketik tetap ditemukan", source)
        self.assertNotIn("—", source)
        self.assertNotIn("–", source)

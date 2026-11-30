"""Tests for .template/solution.py and the files new_problem.py scaffolds.

Run from the repo root: python3 -m unittest discover tests
"""
import importlib.util
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

REPO = Path(__file__).resolve().parent.parent
TEMPLATE = REPO / ".template" / "solution.py"
sys.path.insert(0, str(REPO))
import new_problem  # noqa: E402


def load_module(path):
    spec = importlib.util.spec_from_file_location("solution_under_test", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class TemplateReadsItsOwnInput(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)
        self.day = self.tmp / "2026" / "1-Example"
        self.day.mkdir(parents=True)
        shutil.copy(TEMPLATE, self.day / "solution.py")
        (self.day / "input.txt").write_text("real input\n")
        (self.day / "test.txt").write_text("example input\n")
        self.module = load_module(self.day / "solution.py")

    def test_reads_input_next_to_the_file_not_the_cwd(self):
        with mock.patch.object(sys, "argv", ["solution.py"]), \
             mock.patch("os.getcwd", return_value=str(self.tmp)):
            self.assertEqual(self.module.read_input(), "real input\n")

    def test_test_argument_reads_test_txt(self):
        with mock.patch.object(sys, "argv", ["solution.py", "test"]):
            self.assertEqual(self.module.read_input(), "example input\n")

    def test_runs_from_the_repo_root(self):
        # The original failure: running from elsewhere could not find input.txt.
        result = subprocess.run(
            [sys.executable, str(self.day / "solution.py")],
            cwd=self.tmp, capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_runs_in_test_mode_from_the_repo_root(self):
        result = subprocess.run(
            [sys.executable, str(self.day / "solution.py"), "test"],
            cwd=self.tmp, capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)


class ScaffoldCreatesTestFile(unittest.TestCase):
    def test_creates_empty_test_txt_beside_input(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp)
        with mock.patch.object(new_problem, "__file__", str(tmp / "new_problem.py")):
            ok = new_problem.create_problem_directory("2026", "1", "Example", "# t\n", "1 2\n")
        day = tmp / "2026" / "1-Example"
        self.assertTrue(ok)
        self.assertEqual((day / "input.txt").read_text(), "1 2\n")
        self.assertTrue((day / "test.txt").exists())
        self.assertEqual((day / "test.txt").read_text(), "")


if __name__ == "__main__":
    unittest.main()

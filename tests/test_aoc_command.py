"""Tests for the `aoc` shell command in aoc_new.sh, in bash and zsh.

Each test copies aoc_new.sh into a throwaway repo with a fake day folder
and a fake new_problem.py, so nothing touches the network or the real repo.

Run from the repo root: python3 -m unittest discover tests
"""
import datetime
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent

FAKE_SOLUTION = """\
import os, sys
mode = "test" if "test" in sys.argv[1:] else "input"
print(f"mode={mode} cwd={os.path.basename(os.getcwd())}")
sys.exit(int(os.environ.get("FAKE_EXIT", "0")))
"""

FAKE_NEW_PROBLEM = """\
import os, sys
year, day = sys.argv[1], sys.argv[2]
d = os.path.join(os.path.dirname(os.path.abspath(__file__)), year, f"{day}-Fake")
os.makedirs(d, exist_ok=True)
print(f"args={year},{day}")
print(f"Created directory: {d}")
"""

SHELLS = {"bash": ["bash", "-c"], "zsh": ["zsh", "-fc"]}


class AocCommand:
    """Mixin; subclasses set SHELL."""

    SHELL = None

    def setUp(self):
        if not shutil.which(self.SHELL):
            self.skipTest(f"{self.SHELL} not installed")
        self.root = Path(tempfile.mkdtemp()).resolve()
        self.addCleanup(shutil.rmtree, self.root)
        shutil.copy(REPO / "aoc_new.sh", self.root / "aoc_new.sh")
        (self.root / "new_problem.py").write_text(FAKE_NEW_PROBLEM)
        self.day = self.root / "2026" / "1-Example"
        (self.day / "sub").mkdir(parents=True)
        (self.day / "solution.py").write_text(FAKE_SOLUTION)

    def aoc(self, args, cwd, env_extra=""):
        script = f'{env_extra} source "{self.root}/aoc_new.sh"; aoc {args}; rc=$?; echo "pwd=$(pwd)"; exit $rc'
        return subprocess.run(
            [*SHELLS[self.SHELL], script], cwd=cwd, capture_output=True, text=True
        )

    # --- running the current day ---

    def test_t_and_test_run_on_example(self):
        for word in ("t", "test"):
            out = self.aoc(word, self.day)
            self.assertEqual(out.returncode, 0, out.stderr)
            self.assertIn("mode=test cwd=1-Example", out.stdout, word)

    def test_r_and_run_run_on_input(self):
        for word in ("r", "run"):
            out = self.aoc(word, self.day)
            self.assertEqual(out.returncode, 0, out.stderr)
            self.assertIn("mode=input cwd=1-Example", out.stdout, word)

    def test_works_from_a_subfolder_and_runs_inside_the_day_folder(self):
        # Old solutions open("input.txt") relative to the cwd.
        out = self.aoc("r", self.day / "sub")
        self.assertIn("mode=input cwd=1-Example", out.stdout)

    def test_does_not_change_your_directory(self):
        out = self.aoc("t", self.day / "sub")
        self.assertIn(f"pwd={self.day / 'sub'}", out.stdout)

    def test_outside_a_day_folder_fails_clearly(self):
        out = self.aoc("t", self.root)
        self.assertNotEqual(out.returncode, 0)
        self.assertIn("day folder", out.stdout + out.stderr)
        self.assertNotIn("mode=", out.stdout)

    def test_passes_on_the_solution_exit_code(self):
        out = self.aoc("r", self.day, env_extra="export FAKE_EXIT=3;")
        self.assertEqual(out.returncode, 3)

    # --- setting up a day ---

    def test_single_number_means_current_year(self):
        year = datetime.date.today().year
        out = self.aoc("5", self.root)
        self.assertEqual(out.returncode, 0, out.stdout + out.stderr)
        self.assertIn(f"args={year},5", out.stdout)
        self.assertIn(f"pwd={self.root / str(year) / '5-Fake'}", out.stdout)

    def test_year_and_day_still_work(self):
        out = self.aoc("2025 7", self.day)
        self.assertEqual(out.returncode, 0, out.stdout + out.stderr)
        self.assertIn("args=2025,7", out.stdout)
        self.assertIn(f"pwd={self.root / '2025' / '7-Fake'}", out.stdout)

    def test_no_arguments_goes_to_repo(self):
        out = self.aoc("", self.day / "sub")
        self.assertIn(f"pwd={self.root}", out.stdout)

    def test_unknown_word_shows_usage(self):
        out = self.aoc("frobnicate", self.day)
        self.assertNotEqual(out.returncode, 0)
        self.assertIn("Usage", out.stdout + out.stderr)


class AocInBash(AocCommand, unittest.TestCase):
    SHELL = "bash"


class AocInZsh(AocCommand, unittest.TestCase):
    SHELL = "zsh"


if __name__ == "__main__":
    unittest.main()

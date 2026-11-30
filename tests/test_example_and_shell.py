"""Tests for example prefill (test.txt) and aoc_new.sh's repo detection.

Run from the repo root: python3 -m unittest discover tests
"""
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))
import new_problem  # noqa: E402


def page(body):
    return f'<main><article class="day-desc"><h2>--- Day 1: Test ---</h2>{body}</article></main>'


class ExtractExample(unittest.TestCase):
    def test_takes_first_code_block_after_for_example(self):
        html = page(
            "<p>The map looks like <code>#</code>.</p>"
            "<pre><code>not the example</code></pre>"
            "<p>For example:</p>"
            "<pre><code>3   4\n4   3\n</code></pre>"
            "<pre><code>later block</code></pre>"
        )
        self.assertEqual(new_problem.extract_example(html), "3   4\n4   3\n")

    def test_unescapes_entities_and_strips_inline_tags(self):
        html = page("<p>For example:</p><pre><code>a -&gt; b &amp; c\n<em>d</em>\n</code></pre>")
        self.assertEqual(new_problem.extract_example(html), "a -> b & c\nd\n")

    def test_falls_back_to_first_block_without_example_wording(self):
        html = page("<p>Consider:</p><pre><code>1\n2\n</code></pre>")
        self.assertEqual(new_problem.extract_example(html), "1\n2\n")

    def test_returns_none_without_code_block(self):
        self.assertIsNone(new_problem.extract_example(page("<p>No blocks here.</p>")))

    def test_ignores_inline_code_before_the_block(self):
        html = page("<p>For example, with <code>x=1</code>:</p><pre><code>real\n</code></pre>")
        self.assertEqual(new_problem.extract_example(html), "real\n")


class ParseName(unittest.TestCase):
    def test_parses_and_compacts_title(self):
        self.assertEqual(
            new_problem.parse_problem_name("<h2>--- Day 2: Red-Nosed Reports ---</h2>"),
            "RedNosedReports",
        )

    def test_none_when_no_title(self):
        self.assertIsNone(new_problem.parse_problem_name("<p>nothing</p>"))


class ScaffoldWritesExample(unittest.TestCase):
    def test_example_goes_into_test_txt(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp)
        with mock.patch.object(new_problem, "__file__", str(tmp / "new_problem.py")):
            ok = new_problem.create_problem_directory(
                "2026", "1", "Example", "# t\n", "real\n", "example\n"
            )
        self.assertTrue(ok)
        self.assertEqual((tmp / "2026" / "1-Example" / "test.txt").read_text(), "example\n")


class AocShellRoot(unittest.TestCase):
    """aoc_new.sh must find the repo from its own location, not the caller's cwd."""

    def check(self, shell, flags):
        if not shutil.which(shell):
            self.skipTest(f"{shell} not installed")
        script = REPO / "aoc_new.sh"
        with tempfile.TemporaryDirectory() as elsewhere:
            out = subprocess.run(
                [shell, *flags, f'source "{script}"; aoc >/dev/null; pwd'],
                cwd=elsewhere, capture_output=True, text=True,
            )
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertEqual(Path(out.stdout.strip()).resolve(), REPO)

    def test_bash(self):
        self.check("bash", ["-c"])

    def test_zsh(self):
        self.check("zsh", ["-fc"])


if __name__ == "__main__":
    unittest.main()

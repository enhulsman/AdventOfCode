"""Tests for new_problem.py's requests to adventofcode.com.

Run from the repo root: python3 -m unittest discover tests
"""
import ssl
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import new_problem  # noqa: E402


class FakeResponse:
    def __init__(self, body):
        self._body = body

    def read(self):
        return self._body


def call_and_capture(func, *args, body=b""):
    """Call func with urlopen mocked; return (request, kwargs) urlopen got."""
    with mock.patch.object(new_problem, "urlopen", return_value=FakeResponse(body)) as m:
        func(*args)
    assert m.call_count == 1, "expected exactly one request"
    (request,), kwargs = m.call_args
    return request, kwargs


def assert_verifies_tls(test, kwargs):
    ctx = kwargs.get("context")
    if ctx is None:
        return  # urllib's default context verifies certificates
    test.assertTrue(ctx.check_hostname, "hostname checking must stay on")
    test.assertEqual(ctx.verify_mode, ssl.CERT_REQUIRED, "certificates must be verified")


def assert_identifies_itself(test, request):
    ua = request.get_header("User-agent")
    test.assertIsNotNone(ua)
    test.assertIn("github.com/enhulsman/AdventOfCode", ua)
    test.assertNotIn("Mozilla", ua)


class PuzzleInputRequest(unittest.TestCase):
    def setUp(self):
        self.request, self.kwargs = call_and_capture(
            new_problem.fetch_puzzle_input, "2026", "1", "secret-cookie", body=b"1 2\n"
        )

    def test_verifies_tls_certificates(self):
        # The session cookie must never travel over an unverified connection.
        assert_verifies_tls(self, self.kwargs)

    def test_identifies_itself_per_aoc_automation_guidelines(self):
        assert_identifies_itself(self, self.request)

    def test_sends_session_cookie(self):
        self.assertEqual(self.request.get_header("Cookie"), "session=secret-cookie")


class ProblemNameRequest(unittest.TestCase):
    def setUp(self):
        html = b"<h2>--- Day 1: Red-Nosed Reports ---</h2>"
        self.request, self.kwargs = call_and_capture(
            new_problem.fetch_problem_name, "2026", "1", body=html
        )

    def test_verifies_tls_certificates(self):
        assert_verifies_tls(self, self.kwargs)

    def test_identifies_itself_per_aoc_automation_guidelines(self):
        assert_identifies_itself(self, self.request)

    def test_does_not_send_session_cookie(self):
        # The title page is public; no reason to expose the cookie there.
        self.assertIsNone(self.request.get_header("Cookie"))


class ParsesProblemName(unittest.TestCase):
    def test_strips_spaces_and_punctuation(self):
        html = b"<h2>--- Day 2: Red-Nosed Reports ---</h2>"
        with mock.patch.object(new_problem, "urlopen", return_value=FakeResponse(html)):
            self.assertEqual(new_problem.fetch_problem_name("2024", "2"), "RedNosedReports")


if __name__ == "__main__":
    unittest.main()

#!/usr/bin/env python3
"""
Script to create a new Advent of Code problem directory structure.

Usage:
    python new_problem.py <year> <day> [problem_name]

Examples:
    python new_problem.py 2024 3                    # Automatically fetch problem name
    python new_problem.py 2024 3 TobogganTrajectory # Manually specify problem name
"""

import os
import re
import sys
from html import unescape
from pathlib import Path
from urllib.request import urlopen, Request
from urllib.error import URLError, HTTPError

# AoC asks automated tools to identify themselves in the User-Agent.
USER_AGENT = "github.com/enhulsman/AdventOfCode new_problem.py"

def load_template():
    """
    Load the solution template from the template file.

    Returns:
        The template content as a string, or None if the template file is not found.
    """
    # Get the script's directory (repository root)
    repo_root = Path(__file__).parent
    template_file = repo_root / ".template" / "solution.py"

    try:
        return template_file.read_text()
    except FileNotFoundError:
        print(f"❌ Error: Template file not found at {template_file}")
        print("Please ensure .template/solution.py exists in the repository root.")
        return None

def load_session_cookie():
    """
    Load the session cookie from .env/session_cookie file.

    Returns:
        The session cookie as a string, or None if not found.
    """
    # Get the script's directory (repository root)
    repo_root = Path(__file__).parent
    cookie_file = repo_root / ".env" / "session_cookie"

    try:
        return cookie_file.read_text().strip()
    except FileNotFoundError:
        print(f"⚠️  Warning: Session cookie not found at {cookie_file}")
        print("Input will not be fetched automatically.")
        return None

def fetch_puzzle_input(year, day, session_cookie):
    """
    Fetch the puzzle input from the Advent of Code website.

    Args:
        year: The year (e.g., 2024)
        day: The day number (e.g., 1-25)
        session_cookie: The session cookie for authentication

    Returns:
        The puzzle input as a string, or None if the fetch fails
    """
    if not session_cookie:
        return None

    url = f"https://adventofcode.com/{year}/day/{day}/input"

    try:
        print(f"🌐 Fetching puzzle input from {url}...")

        # Create a request with the session cookie
        req = Request(url, headers={
            'User-Agent': USER_AGENT,
            'Cookie': f'session={session_cookie}'
        })

        response = urlopen(req, timeout=10)
        puzzle_input = response.read().decode('utf-8')

        print(f"✅ Successfully fetched puzzle input ({len(puzzle_input)} characters)")
        return puzzle_input

    except HTTPError as e:
        if e.code == 404:
            print(f"⚠️  Input not available. Day {day} may not be released yet for {year}.")
        elif e.code == 400:
            print(f"⚠️  Session cookie may be invalid or expired.")
        else:
            print(f"⚠️  HTTP Error {e.code}: {e.reason}")
        return None
    except URLError as e:
        print(f"⚠️  Network error: {e.reason}")
        return None
    except Exception as e:
        print(f"⚠️  Error fetching puzzle input: {e}")
        return None

def parse_problem_name(html):
    """
    Parse the problem name from a puzzle page.

    The title looks like: <h2>--- Day X: Problem Name ---</h2>

    Returns:
        The name with spaces and punctuation removed (e.g., "RedNosedReports"),
        or None if there is no title.
    """
    match = re.search(r'<h2>---\s*Day\s*\d+:\s*(.+?)\s*---</h2>', html)
    if not match:
        print("⚠️  Could not parse problem name from the page")
        return None

    problem_title = match.group(1).strip()
    problem_name = re.sub(r'[^a-zA-Z0-9]', '', ''.join(problem_title.split()))
    print(f"✅ Found problem: {problem_title}")
    return problem_name


def extract_example(html):
    """
    Best guess at the puzzle's example input.

    Takes the first <pre><code> block after a paragraph mentioning "example",
    or the first block on the page if none does. Only part 1 is on the page
    (it is fetched without logging in), and some days have several examples,
    so the result is a guess to check against the puzzle text.

    Returns:
        The example text, or None if the page has no code block.
    """
    blocks = list(re.finditer(r'<pre><code>(.*?)</code></pre>', html, re.DOTALL))
    if not blocks:
        return None

    chosen = blocks[0]
    for block in blocks:
        before = html[:block.start()]
        last_paragraph = before[before.rfind('<p>'):]
        if re.search(r'example', last_paragraph, re.IGNORECASE):
            chosen = block
            break

    text = re.sub(r'<[^>]+>', '', chosen.group(1))
    return unescape(text)


def fetch_problem_name(year, day):
    """Fetch the puzzle page and return its problem name (or None)."""
    html = fetch_problem_page(year, day)
    return parse_problem_name(html) if html else None


def fetch_problem_page(year, day):
    """
    Fetch the public puzzle page (no session cookie needed).

    Returns:
        The page HTML, or None if the fetch fails.
    """
    url = f"https://adventofcode.com/{year}/day/{day}"

    try:
        print(f"🌐 Fetching puzzle page from {url}...")

        req = Request(url, headers={'User-Agent': USER_AGENT})

        # Certificates are verified. If this fails with CERTIFICATE_VERIFY_FAILED
        # (python.org Python on macOS), run "Install Certificates.command" once.
        response = urlopen(req, timeout=10)
        return response.read().decode('utf-8')

    except HTTPError as e:
        if e.code == 404:
            print(f"❌ Problem not found. Day {day} may not be released yet for {year}.")
        else:
            print(f"❌ HTTP Error {e.code}: {e.reason}")
        return None
    except URLError as e:
        print(f"❌ Network error: {e.reason}")
        return None
    except Exception as e:
        print(f"❌ Error fetching puzzle page: {e}")
        return None

def create_problem_directory(year, day, problem_name, template_content, puzzle_input, example=None):
    """
    Create a new Advent of Code problem directory with solution and input files.

    Args:
        year: The year (e.g., 2024)
        day: The day number (e.g., 1-25)
        problem_name: The name of the problem (e.g., TobogganTrajectory)
        template_content: The content of the solution template
        puzzle_input: The puzzle input content (or None for empty file)
        example: The example input for test.txt (or None for empty file)
    """
    # Get the script's directory (repository root)
    repo_root = Path(__file__).parent

    # Create directory path: {year}/{day}-{problem_name}/
    problem_dir = repo_root / str(year) / f"{day}-{problem_name}"

    # Check if directory already exists
    if problem_dir.exists():
        print(f"❌ Error: Directory already exists: {problem_dir}")
        return False

    # Create the directory
    problem_dir.mkdir(parents=True, exist_ok=True)
    print(f"✅ Created directory: {problem_dir}")

    # Create solution.py from template
    solution_file = problem_dir / "solution.py"
    solution_file.write_text(template_content)
    print(f"✅ Created solution file: {solution_file}")

    # Create input.txt with puzzle input or empty
    input_file = problem_dir / "input.txt"
    input_file.write_text(puzzle_input if puzzle_input else "")
    if puzzle_input:
        print(f"✅ Created input file with puzzle input: {input_file}")
    else:
        print(f"✅ Created empty input file: {input_file}")

    # The puzzle's example; run with `python3 solution.py test`
    test_file = problem_dir / "test.txt"
    test_file.write_text(example if example else "")
    if example:
        print(f"✅ Created example file (best guess, check it against the puzzle): {test_file}")
    else:
        print(f"✅ Created empty example file: {test_file}")

    print(f"\n🎄 Ready to solve! Open {problem_dir} and start coding!")
    return True

def main():
    if len(sys.argv) < 3 or len(sys.argv) > 4:
        print("Usage: python new_problem.py <year> <day> [problem_name]")
        print("\nExamples:")
        print("    python new_problem.py 2024 3                    # Automatically fetch problem name")
        print("    python new_problem.py 2024 3 TobogganTrajectory # Manually specify problem name")
        sys.exit(1)

    year = sys.argv[1]
    day = sys.argv[2]
    problem_name = sys.argv[3] if len(sys.argv) == 4 else None

    # Validate inputs
    try:
        year_int = int(year)
        day_int = int(day)
        if not (2015 <= year_int <= 2030):
            print("❌ Error: Year should be between 2015 and 2030")
            sys.exit(1)
        if not (1 <= day_int <= 25):
            print("❌ Error: Day should be between 1 and 25")
            sys.exit(1)
    except ValueError:
        print("❌ Error: Year and day must be numbers")
        sys.exit(1)

    # Load the template
    template_content = load_template()
    if not template_content:
        sys.exit(1)

    # Load session cookie for fetching input
    session_cookie = load_session_cookie()

    # One page fetch serves both the problem name and the example
    page = fetch_problem_page(year, day)
    example = extract_example(page) if page else None

    # Parse problem name if not provided
    if not problem_name:
        problem_name = parse_problem_name(page) if page else None
        if not problem_name:
            print("\n❌ Failed to fetch problem name automatically.")
            print("Please provide the problem name manually:")
            print(f"    python new_problem.py {year} {day} <problem_name>")
            sys.exit(1)

    if not problem_name:
        print("❌ Error: Problem name cannot be empty")
        sys.exit(1)

    # Fetch puzzle input
    puzzle_input = fetch_puzzle_input(year, day, session_cookie)

    # Create the problem directory
    success = create_problem_directory(year, day, problem_name, template_content, puzzle_input, example)

    if success:
        sys.exit(0)
    else:
        sys.exit(1)

if __name__ == '__main__':
    main()

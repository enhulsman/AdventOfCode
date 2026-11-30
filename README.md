# Advent of Code

My solutions for Advent of Code challenges across multiple years.

## Structure

```text
AdventOfCode/
├── 2024/           # Advent of Code 2024 solutions
│   ├── 1-HistorianHysteria/
│   └── ...
├── 2025/           # Advent of Code 2025 solutions
│   ├── 1-SecretEntrance/
│   ├── 2-GiftShop/
│   └── ...
├── 2026/           # Advent of Code 2026 solutions
└── 20XX/           # Future years...
```

## Getting Started

### Creating a New Problem

Use the `new_problem.py` script to automatically create a new problem directory with the template files.

**Automatic mode** (fetches problem name and input from Advent of Code):

```bash
python3 new_problem.py <year> <day>
```

**Manual mode** (specify problem name yourself):

```bash
python3 new_problem.py <year> <day> <problem_name>
```

**Examples:**

```bash
# Automatic - fetches "Red-Nosed Reports" and puzzle input automatically
python3 new_problem.py 2024 2

# Manual - specify the name yourself
python3 new_problem.py 2024 3 TobogganTrajectory
```

This will automatically:

- Fetch the problem name from Advent of Code
- Fetch your personalized puzzle input using your session cookie
- Create `{year}/{day}-{ProblemName}/` directory
- Create `solution.py` with the starter template
- Create `input.txt` with your puzzle input

### Setup

To enable automatic input fetching, ensure your Advent of Code session cookie is stored in `.env/session_cookie`.

For the `aoc` shell command (bash or zsh), add to your shell rc file:

```bash
source ~/Coding/AdventOfCode/aoc_new.sh
```

### Workflow

1. Create a new problem directory: `aoc 3` for day 3 of the current year, or `aoc 2024 3` (or `python3 new_problem.py 2024 3`, which does not `cd`)
2. Check `test.txt` against the puzzle: it is prefilled with a best guess at the part 1 example (gitignored like `input.txt`); replace it if the guess is wrong or part 2 has its own example
3. Implement `part1()` and `part2()` in `solution.py`
4. Check against the example: `aoc test` (or `aoc t`)
5. Run on your input: `aoc run` (or `aoc r`)

`aoc test` and `aoc run` work from the day folder or any folder inside it, and run `solution.py` from inside the day folder. Without the `aoc` command: `python3 solution.py test` and `python3 solution.py`.

Tests for the scaffolding: `python3 -m unittest discover tests`

That's it! No need to manually copy puzzle inputs.

## Years

- [2024](./2024/)
- [2025](./2025/) - Previous year
- [2026](./2026/) - Current year

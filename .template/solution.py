import sys
from pathlib import Path


def read_input():
    """Read input.txt next to this file; `python3 solution.py test` reads test.txt."""
    name = "test.txt" if "test" in sys.argv[1:] else "input.txt"
    return (Path(__file__).parent / name).read_text()


def solution():
    lines = read_input().splitlines()

    some_list = []

    for line in lines:
        pass

    def part1():
        pass

    def part2():
        pass

    print("Part 1:", part1())
    print("Part 2:", part2())

if __name__ == '__main__':
    solution()

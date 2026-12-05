import sys
sys.setrecursionlimit(10000)
from pathlib import Path


def read_input():
    """Read input.txt next to this file; `python3 solution.py test` reads test.txt."""
    name = "test.txt" if "test" in sys.argv[1:] else "input.txt"
    return (Path(__file__).parent / name).read_text()


def solution():
    lines = read_input()

    colors = ['r', 'o', 'y', 'g', 'b', 'v']

    def find_smallest_subset(ss: list[str], line: str):
        FAIL = len(line) + 1
        idx = len(ss)
        # Basecase 1: ss fits repeating line
        if len(ss) > 0:
            repeated = ss * (len(line) // len(ss) + 1)
            for i in range(len(line)):
                if repeated[i] == line[i] or line[i] == "?":
                    continue
                else:
                    if i < len(ss):
                        return FAIL # Fail case never continue, value TBD
                    break
            else: # For loop completed, so ss matches, return it's length
                return len(ss)
        # Basecase 2: no more options left
        if idx >= len(line):
            return FAIL # is this the new fail-case return value then that we compare everywhere?

        smallest: int = FAIL
        # Recursive case 1: letter found, 1 option to continue
        if line[idx] != "?":
            smallest = min(find_smallest_subset(ss + [line[idx]], line), smallest)
        # Recursive case 2: ? found, 6 options to continue
        else:
            for color in colors:
                smallest = min(find_smallest_subset(ss + [color], line), smallest)

        return smallest
    
    def part1():
        total_instructions = 0
        for line in lines.splitlines():
            total_instructions += find_smallest_subset([], line)
            # print(total_instructions)
        return total_instructions

    def bucket_matches(b: list[str]):
        s = set(b)
        if len(s) > 2: return False
        if len(s) == 2:
            return list(s).count("?") > 0
        return True

    def find_smallest_subset_big(k: int, line: str):
        subsets: list[list[str]] = [[line[i]] for i in range(k)]
        for idx, c in enumerate(line):
            subsets[idx % k].append(c)
            if not bucket_matches(subsets[idx % k]):
                return -1
        else:
            return 1

    def part2():
        line = lines.replace("\n", "")
        for k in range(1, len(line) + 1):
            r = find_smallest_subset_big(k, line)
            if r > 0:
                return k
        return 0

    print("Part 1:", part1())
    print("Part 2:", part2())

if __name__ == '__main__':
    solution()

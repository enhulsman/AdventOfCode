import sys
from pathlib import Path


def read_input():
    """Read input.txt next to this file; `python3 solution.py test` reads test.txt."""
    name = "test.txt" if "test" in sys.argv[1:] else "input.txt"
    return (Path(__file__).parent / name).read_text()


def solution():
    lines = read_input().splitlines()

    some_list: list[str] = []

    for line in lines:
        some_list.append(line)

    def sorted_ids(greatest: bool):
        id_set = set(some_list)
        id_counts: list[tuple[int, int]] = []
        for ids in id_set:
            tup = (int(ids), some_list.count(ids))
            id_counts.append(tup)

        id_counts.sort(key=lambda tup: tup[1], reverse=greatest)
        print(id_counts[:3])
        return id_counts[0][0] * id_counts[1][0] * id_counts[2][0]

    def part1():
        return sorted_ids(True)

    def part2():
        return sorted_ids(False)

    print("Part 1:", part1())
    print("Part 2:", part2())

if __name__ == '__main__':
    solution()

import sys
from pathlib import Path


def read_input():
    """Read input.txt next to this file; `python3 solution.py test` reads test.txt."""
    name = "test.txt" if "test" in sys.argv[1:] else "input.txt"
    return (Path(__file__).parent / name).read_text()


def solution():
    lines = read_input().splitlines()

    seed = ""
    start_idx = 0
    pwd_length = 0

    for line in lines:
        l = line.split(": ")
        if l[0].startswith("Seed"):
            seed = l[1]
        elif l[0].count("start"):
            start_idx = int(l[1])
        elif l[0].count("length"):
            pwd_length = int(l[1])

    # print(seed, start_idx, pwd_length)

    def find_password_letter(n: int):
        if n <= len(seed):
            return seed[n-1]
        n -= len(seed)
        row = 1
        while ((row * (row+1)) // 2) < n:
            row += 1
        row_max = (row * (row+1)) // 2
        return find_password_letter(row + (row_max - n))

    def part1():
        pwd = seed
        N = 1
        while len(pwd) < start_idx + pwd_length:
            s = pwd[N-1:N-1+N]
            pwd += s[::-1]
            N += 1 
        return pwd[start_idx-1:start_idx+pwd_length-1]

    def part2():
        nonlocal start_idx
        start_idx += 100000000000000
        pwd = ""
        for i in range(start_idx, start_idx + pwd_length):
            pwd += find_password_letter(i)
        return pwd

    print("Part 1:", part1())
    print("Part 2:", part2())

if __name__ == '__main__':
    solution()

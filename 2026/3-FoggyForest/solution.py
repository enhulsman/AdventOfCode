import sys
from pathlib import Path


def read_input():
    """Read input.txt next to this file; `python3 solution.py test` reads test.txt."""
    name = "test.txt" if "test" in sys.argv[1:] else "input.txt"
    return (Path(__file__).parent / name).read_text()


def solution():
    lines = read_input().splitlines()

    for line in lines:
        pass

    # print(lines)
    m_x = len(lines[0])
    m_y = len(lines)

    def check_square(x: int, y: int) -> int:
        total = 0
        for i in range(1, min(m_x - x, m_y - y)):
            # print(i)
            if is_space_tree(x, y+i) and is_space_tree(x+i, y) and is_space_tree(x+i, y+i):
                total += 1
        return total

    def is_space_tree_t(c: tuple[int,  int]):
        if c[1] >= len(lines) or c[1] < 0 or c[0] >= len(lines[0]) or c[0] < 0:
            return False
        return is_tree(lines[c[1]][c[0]])

    def is_space_tree(x: int, y: int):
        if y > len(lines) or x > len(lines[0]):
            return False
        return is_tree(lines[y][x])

    def is_tree(space: str):
        return space == '#'
    
    def part1():
        total_squares = 0
        for y, line in enumerate(lines):
            for x, d in enumerate(line):
                if d == "#":
                    total_squares += check_square(x, y)
        return total_squares

    def check_rotated_square(x: int, y: int) -> int:
        def rotate(c: tuple[int, int]):

            pass
        """
        (1,0)(4,1) -> +3,+1
        (0,3)(3,4) -> -1,+3, +2,+4

        (0,2)(4,0) -> +4,-2
        (2,6)(6,4) -> +2,+4, +6,+2
        """
        total = 0
        for i in range(1, min(m_x - x, m_y - y)):
            for j in range(i+1):
                # print(i, j, m)
                # p1 = (x+i, y+(j*m))
                # p2 = (x+(j*m), y+i)
                # p3 = (x+i-(j*m), y+i+(j*m))
                # if is_space_tree_t(p1) and is_space_tree_t(p2) and is_space_tree_t(p3):
                #     total += 1
                for k in range(2):
                    m = 1 if k > 0 else -1
                    if j == i and m == -1:
                        continue
                    elif m == 1 and j == 0:
                        continue
                    # print(i, j, m)
                    p1 = (x+i, y+(j*m))
                    p2 = (x-(j*m), y+i)
                    p3 = (x+i-(j*m), y+i+(j*m))
                    if is_space_tree_t(p1) and is_space_tree_t(p2) and is_space_tree_t(p3):
                        print(f"Found square --> {(x,y)} - {p1} - {p2} - {p3} ----- ({i}, {j}, {m})")
                        total += 1
        return total

    def part2():
        total_squares = 0
        for y, line in enumerate(lines):
            for x, d in enumerate(line):
                if d == "#":
                    # total_squares += check_square(x, y)
                    total_squares += check_rotated_square(x, y)
        return total_squares

    print("Part 1:", part1())
    print("Part 2:", part2())

if __name__ == '__main__':
    solution()

import sys
from pathlib import Path
from enum import IntEnum

def read_input():
    """Read input.txt next to this file; `python3 solution.py test` reads test.txt."""
    name = "test.txt" if "test" in sys.argv[1:] else "input.txt"
    return (Path(__file__).parent / name).read_text()

class WP(IntEnum):
    R = 0
    O = 1
    Y = 2
    G = 3
    B = 4
    V = 5

def solution():
    lines = read_input()[:-1]
    waypoints = {'r': WP.R, 'o': WP.O, 'y': WP.Y, 'g': WP.G, 'b': WP.B, 'v': WP.V}

    def part1():
        cur_program = waypoints['r']
        distance = 0
        for l in lines:
            dis = (waypoints[l] - cur_program)
            distance += dis if dis > 0 else 6 - abs(dis)
            cur_program = distance % 6
        return distance

    def part2():
        cur_program = waypoints['r']
        distance = 0
        for l in ['r', 'v', 'b', 'g', 'y', 'o']: # Longest order of distances by waypoint/letter
            lc = lines.count(l)
            dis = waypoints[l] - cur_program
            distance += (lc - 1) * 6 + (dis if dis > 0 else 6 - abs(dis))
            cur_program = waypoints[l]
        return distance
            
    print("Part 1:", part1())
    print("Part 2:", part2())

if __name__ == '__main__':
    solution()

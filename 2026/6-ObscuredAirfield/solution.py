import sys
from pathlib import Path
from collections import defaultdict

def read_input():
    """Read input.txt next to this file; `python3 solution.py test` reads test.txt."""
    name = "test.txt" if "test" in sys.argv[1:] else "input.txt"
    return (Path(__file__).parent / name).read_text()


def solution():
    lines = read_input().splitlines()

    connections: defaultdict[str, set[str]] = defaultdict(set)

    for line in lines:
        n, c = line.split("-")
        for d in c.split(","):
            connections[d].add(n)
            connections[n].add(d)

    def distances_from(start: str) -> dict[str, int]:
        dist = {start: 0}
        frontier = [start]
        while frontier:
            next_frontier: list[str] = []
            for light in frontier:
                for nb in connections[light]:
                    if nb not in dist:
                        dist[nb] = dist[light] + 1
                        next_frontier.append(nb)
            frontier = next_frontier

        return dist

    corners: list[str] = []
    for light in connections:
        if len(connections[light]) == 2:
            corners.append(light)            
    assert len(corners) == 4

    def part1():
        distances: list[dict[str, int]] = []
        for corner in corners:
            distances.append(distances_from(corner))
        assert len(distances) == 4
        
        for d in distances[0]:
            if distances[0][d] == distances[1][d] == distances[2][d] == distances[3][d]:
                return d

    def part2():
        corner_a = corners[0]
        distances_a = distances_from(corner_a)
        corner_b = corners[1] if distances_a[corners[1]] <= distances_from(corner_a)[corners[2]] else corners[2]
        distances_b = distances_from(corner_b)

        len_grid = distances_a[corner_b]

        def local_coordinates(light: str):
            x = (distances_a[light] - distances_b[light] + len_grid)//2
            y = (distances_a[light] + distances_b[light] - len_grid)//2
            return (x,y)
        
        id_coordinates: list[tuple[int,int]] = [local_coordinates('1'), local_coordinates('2'), local_coordinates('3'), local_coordinates('2026')]
        print(id_coordinates)

        def swap(p: tuple[int,int]):
            return (p[1], p[0])

        def rotate_clockwise(p: tuple[int, int]):
            return (len_grid-p[1],p[0])

        def swap_times(p, t):
            res = p
            for _ in range(t % 2):
                res = swap(res)
            return res

        def rotate_clockwise_times(p, t):
            res = p
            for _ in range(t % 4):
                res = rotate_clockwise(res)
            return res

        def add_coordinates(p1: tuple[int,int], p2: tuple[int,int]):
            return (p1[0] + p2[0], p1[1] + p2[1])

        def subtract_coordinates(p1: tuple[int,int], p2: tuple[int,int]):
            return (p1[0] - p2[0], p1[1] - p2[1])

        def orient(p, i, j, s):
            return add_coordinates(rotate_clockwise_times(swap_times(p, i), j), s)
        
        l1c = (47, 30)
        l2c = (29, 59)
        l3c = (56, 35)
        p1 = id_coordinates[0]
        ops = (0,0)
        shift = (0,0)
        found = False
        for i in range(2):
            if found: break
            if i % 2: p1 = swap(p1)
            for j in range(4):
                shift = subtract_coordinates(l1c, p1)
                if (orient(id_coordinates[1], i, j, shift) == l2c and 
                    orient(id_coordinates[2], i, j, shift) == l3c):
                    ops = (i, j)
                    found = True
                    break

                p1 = rotate_clockwise(p1)

        res = orient(id_coordinates[3], ops[0], ops[1], shift)

        print(res)
        return res

    print("Part 1:", part1())
    print("Part 2:", part2())

if __name__ == '__main__':
    solution()

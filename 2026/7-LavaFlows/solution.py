import sys
from pathlib import Path
from collections import defaultdict

PRINT = False

def dprint(*args, **kwargs):
    if PRINT: print(*args, **kwargs)

def read_input():
    """Read input.txt next to this file; `python3 solution.py test` reads test.txt."""
    name = "test.txt" if "test" in sys.argv[1:] else "input.txt"
    return (Path(__file__).parent / name).read_text()


def solution():
    lines = read_input().splitlines()

    locations: defaultdict[str, tuple[int, int, str, str]] = defaultdict(tuple[int,int,str,str])
    location_rules: defaultdict[str, list[tuple]] = defaultdict(list[tuple])

    for line in lines:
        parts = line.split(" ")
        p = parts[0]
        if parts[2] == "at":
            x, y = parts[3].split(",")
            locations[p] = (int(x), int(y), "", "")
            location_rules[p].append(("at", int(x), int(y)))
        elif parts[2] == "between":
            locations[p] = (0, 0, parts[3], parts[5])
            location_rules[p].append(("between", parts[3], parts[5]))
        else:
            x, y = parts[2].split(",")
            locations[p] = (int(x), int(y), parts[4], "") 
            location_rules[p].append(("offset", int(x), int(y), parts[4]))

    dprint(location_rules)

    def is_coordinates(l: tuple[int,int,str,str]):
        return l[2] == "" and l[3] == ""

    def get_coordinates(l: tuple[int,int,str,str]):
        return (l[0], l[1])

    def add_coordinates(p1: tuple[int,int], p2: tuple[int,int]):
        return (p1[0] + p2[0], p1[1] + p2[1])

    def subtract_coordinates(p1: tuple[int,int], p2: tuple[int,int]):
        return (p1[0] - p2[0], p1[1] - p2[1])

    def get_middle_coordinates(p1: tuple[int,int], p2: tuple[int,int]):
        return ((p1[0] + p2[0])//2, (p1[1] + p2[1])//2)

    def get_coordinates_from_middle(m: tuple[int,int], p2: tuple[int,int]):
        return add_coordinates(subtract_coordinates(m, p2), m)

    def half_coordinates(p: tuple[int,int]):
        return (p[0] // 2, p[1] // 2)

    def double_coordinate(p: tuple[int,int]):
        return (p[0] * 2, p[1] * 2)
    
    def resolve_location(p: str):
        location = locations[p]
        if is_coordinates(location):
            return get_coordinates(location)

        if location[3] == "":
            return add_coordinates(get_coordinates(location), resolve_location(location[2]))
        else:
            return get_middle_coordinates(resolve_location(location[2]), resolve_location(location[3]))

    def part1():
        return resolve_location("SHOVEL")


    def part2():
        known: dict[str, tuple] = {}
        between_rules = []

        def get_known_entry(n: str):
            if n not in known:
                known[n] = (n, 0, 0)
            return known[n]
            
        def step(p: str, q: str):
            a = get_known_entry(p)
            b = get_known_entry(q)
            if a[0] == b[0]:
                return subtract_coordinates((b[1], b[2]), (a[1], a[2]))
            return None

        def learn(point1: str, point2: str, offset: tuple[int,int]):
            p1_entry = get_known_entry(point1)
            p2_entry = get_known_entry(point2)
            p1_leader = p1_entry[0]
            p2_leader = p2_entry[0]
            
            if p1_leader == p2_leader:
                return False
            
            r = add_coordinates((p1_entry[1], p1_entry[2]), offset)
            shift = subtract_coordinates(r, (p2_entry[1], p2_entry[2]))
            for name, entry in known.items():
                entry_leader = entry[0]
                if entry_leader == p2_leader:
                    res = add_coordinates(shift, (entry[1], entry[2]))
                    known[name] = (p1_leader, res[0], res[1])
            
            return True

        def between_checks(left1, right1, middle1, left2, right2, middle2):
            middle_step = step(middle1, middle2)
            left_step = step(left1, left2)
            right_step = step(right1, right2)
            if (not right_step) and middle_step and left_step:
                right_step = subtract_coordinates(double_coordinate(middle_step), left_step)
                if learn(right1, right2, right_step):
                    changed = True
            if (not left_step) and middle_step and right_step:
                left_step = subtract_coordinates(double_coordinate(middle_step), right_step)
                if learn(left1, left2, left_step):
                    changed = True
            if (not middle_step) and left_step and right_step:
                middle_step = half_coordinates(add_coordinates(left_step, right_step))
                if learn(middle1, middle2, middle_step):
                    changed = True

        for name, rules in location_rules.items():
            for rule in rules:
                if rule[0] == "between":
                    between_rules.append((name, rule[1], rule[2]))
        dprint(between_rules)

        changed = True
        while changed:
            changed = False
            for name, rules in location_rules.items():
                for rule in rules:
                    rule_type = rule[0]
                    # dprint(name, rule)
                    
                    if rule_type == "at":
                        if learn("ZERO", name, (rule[1], rule[2])):
                            changed = True

                    if rule_type == "offset":
                        if learn(rule[3], name, (rule[1], rule[2])):
                            changed = True

                    if rule_type == "between":
                        left_end = rule[1]
                        right_end = rule[2]
                        middle = step(left_end, right_end)
                        if middle and middle[0] % 2 == 0 and middle[1] % 2 == 0:
                            if learn(left_end, name, half_coordinates(middle)):
                                changed = True
                        right = step(left_end, name)
                        if right:
                            if learn(name, right_end, right):
                                changed = True
                        left = step(right_end, name)
                        if left:
                            if learn(name, left_end, left):
                                changed = True

            l = len(between_rules)
            for i, rule in enumerate(between_rules):
                for j in range(i+1, l):
                    next_rule = between_rules[j]
                    middle1 = rule[0]
                    left1 = rule[1]
                    right1 = rule[2]
                    middle2 = next_rule[0]
                    left2 = next_rule[1]
                    right2 = next_rule[2]
                    between_checks(left1, right1, middle1, left2, right2, middle2)
                    between_checks(left1, right1, middle1, right2, left2, middle2)
        
        # dprint(known)
        # dprint(step("ZERO", "B"))

        return step("ZERO", "X")

    print("Part 1:", part1())
    print("Part 2:", part2())

if __name__ == '__main__':
    solution()

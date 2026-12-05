import sys
from pathlib import Path


def read_input():
    """Read input.txt next to this file; `python3 solution.py test` reads test.txt."""
    name = "test.txt" if "test" in sys.argv[1:] else "input.txt"
    return (Path(__file__).parent / name).read_text()


def solution():
    buttons = read_input().split()

    for i in range(len(buttons)):
        buttons[i] = buttons[i].strip("[]")

    def apply_button(btn: str, num: int):
        if len(btn) == 1:
            return num * 10 + int(btn)
        elif btn[0] == "*":
            return num * int(btn[1:])
        elif btn[0] == "/":
            return num // int(btn[1:])
        elif btn[2] == ">":
            return int(str(num).replace(btn[0], btn[3]))
        elif btn == "oct":
            return int(oct(num)[2:])
        else:
            return num // 10

    def part1():
        results = set()
        start_buttons = []
        for btn in buttons:
            if len(btn) == 1 or btn[0] == '0':
                start_buttons.append(btn)
        for sb in start_buttons:
            s = apply_button(sb, 0)
            results.add(s)
            for btn in buttons:
                t = apply_button(btn, s)
                results.add(t)
                for btn in buttons:
                    r = apply_button(btn, t)
                    results.add(r)
        print(sorted(results))
        total = 0
        for i in results:
            total += i
        return total


    def part2():
        results = set()

        def try_all_buttons():
            changed = False
            for num in results.copy():
                for btn in buttons:
                    r = safe_apply(btn, num)
                    if r not in results and not changed:
                        changed = True
                    results.add(r)
                
            return changed

        def safe_apply(btn: str, num: int):
            r = apply_button(btn, num)
            if r > 9999:
                return num
            return r

        start_buttons = []
        for btn in buttons:
            if len(btn) == 1 or btn[0] == '0':
                start_buttons.append(btn)

        for sb in start_buttons:
            s = safe_apply(sb, 0)
            results.add(s)
            while try_all_buttons():
                continue
        
        total = 0
        for i in results:
            total += i
        return total

    print("Part 1:", part1())
    print("Part 2:", part2())

if __name__ == '__main__':
    solution()

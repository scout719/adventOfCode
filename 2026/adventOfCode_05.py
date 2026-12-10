# -*- coding: utf-8 -*-
# pylint: disable=wrong-import-position
import os
import sys
sys.setrecursionlimit(1500)

FILE_DIR = os.path.dirname(os.path.realpath(__file__))
sys.path.insert(0, FILE_DIR + "/")
sys.path.insert(0, FILE_DIR + "/../")
from common.utils import main  # NOQA: E402
from common.utils import day_with_validation  # NOQA: E402

YEAR = 2026
DAY = 5
EXPECTED_1 = 4268
EXPECTED_2 = 35332647

def day5_append(display, num):
    if display == "0":
        return str(num)
    return display + str(num)

def day5_mul(display, num):
    return str(int(display) * num)

def day5_div(display, num):
    return str(int(display) // num)

def day5_repl(display, num1, num2):
    return display.replace(num1, num2)

def day5_oct(display):
    return oct(int(display))[2:]

def day5_bksp(display):
    if len(display) == 1:
        return "0"
    return display[:-1]

def day5_parse(data: list[str]):
    buttons = set()
    for button in data[0].split(" "):
        assert button[0] == "[" and button[-1] == "]"
        button = button[1:-1]
        if button == "bksp":
            buttons.add((day5_bksp))
        elif button == "oct":
            buttons.add((day5_oct))
        elif "->" in button:
            a, b = button.split("->")
            buttons.add((lambda display, a=a, b=b: day5_repl(display, a, b)))
        elif button.startswith("/"):
            a = button.split("/")[1]
            buttons.add((lambda display, a=int(a): day5_div(display, a)))
        elif button.startswith("*"):
            a = button.split("*")[1]
            print(button)
            buttons.add((lambda display, a=int(a): day5_mul(display, a)))
        else:
            assert button.isdigit()
            buttons.add((lambda display, a=int(
                button): day5_append(display, a)))
    return buttons

def day5_apply(buttons, display, i, mem, part2):
    if i == 3 and not part2:
        return {display}

    res = {display}
    for button in buttons:
        new_display = button(display)
        if new_display == display or len(new_display) > 4:
            continue
        if new_display in mem:
            continue
        mem.add(new_display)
        res = res.union(day5_apply(buttons, new_display, i + 1, mem, part2))
    return res

def day5_solve(data, part2):
    buttons = day5_parse(data)

    ans = 0
    for d in day5_apply(buttons, "0", 0, set(), part2):
        ans += int(d)
    return ans

def day5_1(data):
    return day5_solve(data, False)

def day5_2(data):
    return day5_solve(data, True)


""" MAIN FUNCTION """

if __name__ == "__main__":
    main(sys.argv, {
        f"day{DAY}_1": lambda data: day_with_validation(globals(),
                                                        YEAR, DAY, EXPECTED_1, 1, data),
        f"day{DAY}_2": lambda data: day_with_validation(globals(),
                                                        YEAR, DAY, EXPECTED_2, 2, data),
    }, YEAR)

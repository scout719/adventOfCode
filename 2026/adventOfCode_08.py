# -*- coding: utf-8 -*-
# pylint: disable=wrong-import-position
import os
import sys

FILE_DIR = os.path.dirname(os.path.realpath(__file__))
sys.path.insert(0, FILE_DIR + "/")
sys.path.insert(0, FILE_DIR + "/../")
from common.utils import main  # NOQA: E402
from common.utils import day_with_validation  # NOQA: E402

YEAR = 2026
DAY = 8
EXPECTED_1 = "dceacbed"
EXPECTED_2 = "edebcaac"

def day8_parse(data: list[str]):
    seed = data[0].split(" ")[-1]
    # Nth char is at position n-1
    start = int(data[1].split(": ")[-1]) - 1
    length = int(data[2].split(": ")[-1])
    return seed, start, length

def day8_nth(seed, n, mem) -> str:
    if n < len(seed):
        return seed[n]

    if n in mem:
        return mem[n]

    # Find which step produces the Nth char
    i = 1
    acc = 1
    curr = n - len(seed)
    while acc <= curr:
        i += 1
        acc += i

    # Find the exact position within that step
    target_n = i + (acc - 1 - curr) - 1

    res = day8_nth(seed, target_n, mem)
    mem[n] = res
    return res

def day8_solve(data, part2):
    seed, start, length = day8_parse(data)
    mem = {}

    if part2:
        start += 100000000000000

    return "".join(day8_nth(seed, i, mem) for i in range(start, start + length))

def day8_1(data):
    return day8_solve(data, False)

def day8_2(data):
    return day8_solve(data, True)


""" MAIN FUNCTION """

if __name__ == "__main__":
    main(sys.argv, {
        f"day{DAY}_1": lambda data: day_with_validation(globals(),
                                                        YEAR, DAY, EXPECTED_1, 1, data),
        f"day{DAY}_2": lambda data: day_with_validation(globals(),
                                                        YEAR, DAY, EXPECTED_2, 2, data),
    }, YEAR)

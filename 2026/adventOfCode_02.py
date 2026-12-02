# -*- coding: utf-8 -*-
# pylint: disable=wrong-import-position
from collections import defaultdict
import os
import sys
from typing import Counter

FILE_DIR = os.path.dirname(os.path.realpath(__file__))
sys.path.insert(0, FILE_DIR + "/")
sys.path.insert(0, FILE_DIR + "/../")
from common.utils import main  # NOQA: E402
from common.utils import day_with_validation  # NOQA: E402

YEAR = 2026
DAY = 2
EXPECTED_1 = 23
EXPECTED_2 = 103

def day2_parse(data: list[str]):
    return list(data[0])

def day2_dists(pattern):
    dist = defaultdict(defaultdict)
    for i, c in enumerate(pattern):
        for j, cc in enumerate(pattern):
            dist[c][cc] = (j - i) % 6 if (j - i) % 6 > 0 else 6
    return dist


def day2_solve(data, part2):
    program = day2_parse(data)
    pattern = "roygbv"
    dist = day2_dists(pattern)

    if part2:
        left = Counter(program)
        curr = 'r'
        st = 0
        while any(left[c] > 0 for c in pattern):
            next_ = [(dist[curr][c], c) for c in pattern if left[c] > 0]
            d, c = max(next_)
            st += d
            curr = c
            left[c] -= 1
        return st

    st = 0
    curr = 0
    i = 0
    while i < len(program):
        st += 1
        curr = (curr + 1) % len(pattern)
        while program[i] != pattern[curr]:
            st += 1
            curr = (curr + 1) % len(pattern)
        i += 1
    return st

def day2_1(data):
    return day2_solve(data, False)

def day2_2(data):
    return day2_solve(data, True)


""" MAIN FUNCTION """

if __name__ == "__main__":
    main(sys.argv, {
        f"day{DAY}_1": lambda data: day_with_validation(globals(),
                                                        YEAR, DAY, EXPECTED_1, 1, data),
        f"day{DAY}_2": lambda data: day_with_validation(globals(),
                                                        YEAR, DAY, EXPECTED_2, 2, data),
    }, YEAR)

# -*- coding: utf-8 -*-
# pylint: disable=wrong-import-position
from collections import Counter
import os
import sys

FILE_DIR = os.path.dirname(os.path.realpath(__file__))
sys.path.insert(0, FILE_DIR + "/")
sys.path.insert(0, FILE_DIR + "/../")
from common.utils import main  # NOQA: E402
from common.utils import day_with_validation  # NOQA: E402

YEAR = 2026
DAY = 1
EXPECTED_1 = 186276
EXPECTED_2 = 193050

def day1_parse(data: list[str]):
    return Counter([int(line) for line in data])

def day1_solve(data, part2):
    ids_counter = day1_parse(data)
    sorted_ids = sorted(ids_counter.items(), key=lambda e: e[1])
    (a, _), (b, _), (c, _) = sorted_ids[-3:] if not part2 else sorted_ids[:3]
    return a * b * c

def day1_1(data):
    return day1_solve(data, False)

def day1_2(data):
    return day1_solve(data, True)


""" MAIN FUNCTION """

if __name__ == "__main__":
    main(sys.argv, {
        f"day{DAY}_1": lambda data: day_with_validation(globals(),
                                                        YEAR, DAY, EXPECTED_1, 1, data),
        f"day{DAY}_2": lambda data: day_with_validation(globals(),
                                                        YEAR, DAY, EXPECTED_2, 2, data),
    }, YEAR)

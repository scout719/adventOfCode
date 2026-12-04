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
DAY = 4
EXPECTED_1 = 31
EXPECTED_2 = 16

def day4_parse(data: list[str]):
    return data

def day4_min_insts(code, curr_code, insts):
    if len(insts) > 0:
        match = True
        mapping = {}
        for new_curr_code in range(curr_code, len(code)):
            if code[new_curr_code] == "?":
                continue

            curr_seq = (new_curr_code - curr_code) % len(insts)
            if insts[curr_seq] == "?":
                if curr_seq not in mapping:
                    mapping[curr_seq] = code[new_curr_code]
            else:
                mapping[curr_seq] = insts[curr_seq]

            match &= mapping[curr_seq] == code[new_curr_code]
            if not match:
                break
        if match:
            return len(insts)

    return day4_min_insts(code, curr_code + 1, insts + code[curr_code])

def day4_solve(data, part2):
    codes = day4_parse(data)
    if part2:
        codes = ["".join(codes)]
    return sum(day4_min_insts(code, 0, "") for code in codes)

def day4_1(data):
    return day4_solve(data, False)

def day4_2(data):
    return day4_solve(data, True)


""" MAIN FUNCTION """

if __name__ == "__main__":
    main(sys.argv, {
        f"day{DAY}_1": lambda data: day_with_validation(globals(),
                                                        YEAR, DAY, EXPECTED_1, 1, data),
        f"day{DAY}_2": lambda data: day_with_validation(globals(),
                                                        YEAR, DAY, EXPECTED_2, 2, data),
    }, YEAR)

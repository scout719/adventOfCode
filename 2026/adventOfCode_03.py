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
DAY = 3
EXPECTED_1 = 1
EXPECTED_2 = 5

def day3_parse(data: list[str]):
    R = len(data)
    C = len(data[0])
    trees = set()
    for r in range(R):
        for c in range(C):
            if data[r][c] == "#":
                trees.add((r, c))
    return R, C, trees

def day3_solve(data, part2):
    R, C, trees = day3_parse(data)

    count = 0
    for (r, c) in trees:
        for sz in range(1, min(R, C)):
            for rt in range(sz if part2 else 1):
                square = True

                # part 2

                # A...B
                # .....
                # .....
                # .....
                # C...D

                # rt = 0
                # 0,4  4,4  4,0
                # rt = 1
                # 1,3  4,2  3,-1
                # rt = 2
                # 2,2  4,0  2,-2
                # rt = 3
                # 3,1  4,-2 1,-3

                # General rule: B = 0 + rt, sz - rt. D = sz, sz - rt * 2. C = sz - rt, 0 - rt.
                # B moves down and left
                # C moves up and left
                # D moves left twice because it doesn't move up or down

                for dr, dc in [(0 + rt, sz - rt), (sz, sz - rt * 2), (sz - rt, 0 - rt)]:
                    rr, cc = r + dr, c + dc
                    if (rr, cc) not in trees:
                        square = False
                        break
                if square:
                    count += 1
    return count

def day3_1(data):
    return day3_solve(data, False)

def day3_2(data):
    return day3_solve(data, True)


""" MAIN FUNCTION """

if __name__ == "__main__":
    main(sys.argv, {
        f"day{DAY}_1": lambda data: day_with_validation(globals(),
                                                        YEAR, DAY, EXPECTED_1, 1, data),
        f"day{DAY}_2": lambda data: day_with_validation(globals(),
                                                        YEAR, DAY, EXPECTED_2, 2, data),
    }, YEAR)

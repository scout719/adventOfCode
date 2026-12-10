# -*- coding: utf-8 -*-
# pylint: disable=wrong-import-position
from heapq import heappop, heappush
import os
import sys
import time

FILE_DIR = os.path.dirname(os.path.realpath(__file__))
sys.path.insert(0, FILE_DIR + "/")
sys.path.insert(0, FILE_DIR + "/../")
from common.utils import BLUE_CIRCLE, RED_SMALL_SQUARE, WHITE_SQUARE, main  # NOQA: E402
from common.utils import day_with_validation  # NOQA: E402

YEAR = 2026
DAY = 10
EXPECTED_1 = 48384
EXPECTED_2 = 21 * 16 * 34

def day10_parse(data: list[str]):
    regions = []
    curr_map = set()
    curr_robots = []
    curr_shelters = []
    r = 0
    for line in data:
        if len(line) == 0:
            regions.append((curr_map, curr_robots, curr_shelters))
            curr_map = set()
            curr_robots = []
            curr_shelters = []
            r = 0
            continue

        for c, curr in enumerate(line):
            if curr == "#":
                curr_map.add((r, c))
            elif curr == "S":
                curr_shelters.append((r, c))
            elif curr == "@":
                curr_robots.append((r, c))
            else:
                assert curr == "."
        r += 1
    regions.append((curr_map, curr_robots, curr_shelters))
    return regions

def day10_print(map_, robots, shelters):
    R = max(r for (r, _) in map_) + 1
    C = max(c for (_, c) in map_) + 1

    for r in range(R):
        line = ""
        for c in range(C):
            if (r, c) in map_:
                line += WHITE_SQUARE
            elif (r, c) in robots:
                line += RED_SMALL_SQUARE
            elif (r, c) in shelters:
                line += BLUE_CIRCLE
            else:
                line += " "
        print(line)
    time.sleep(.2)

def day10_cost(robots, cost_m, cost):
    total = 0
    for (r, c) in robots:
        total = max(total, cost_m[(r, c)])
    return cost + total

def day10_solve(data, part2):
    regions = day10_parse(data)

    ans = 1
    for map_, robots, shelters in regions:
        cost_m = {}
        for r, c in shelters:
            seen = set()
            q = [(0, (r, c))]
            while q:
                cost, (r, c) = q.pop(0)
                if (r, c) in seen:
                    continue
                seen.add((r, c))
                cost_m[(r, c)] = cost
                for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                    rr, cc = r + dr, c + dc
                    if (rr, cc) not in map_:
                        q.append((cost + 1, (rr, cc)))

        if not part2:
            ans *= sum(cost_m[(r, c)] for (r, c) in robots)
            continue

        seen = set()
        q = [(day10_cost(robots, cost_m, 0), 0, tuple(robots))]
        while q:
            _, cost, curr_robots = heappop(q)
            if curr_robots in seen:
                continue
            seen.add(curr_robots)
            if all((r, c) in shelters for (r, c) in list(curr_robots)):
                ans *= cost
                break
            for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                new_robots = []
                for r, c in curr_robots:
                    rr, cc = r + dr, c + dc
                    if (rr, cc) not in map_:
                        new_robots.append((rr, cc))
                    else:
                        new_robots.append((r, c))
                assert len(curr_robots) == len(new_robots)
                heappush(q, (day10_cost(new_robots, cost_m, cost + 1),
                             cost + 1, tuple(new_robots)))
    # high 10783582488
    return ans

def day10_1(data):
    return day10_solve(data, False)

def day10_2(data):
    return day10_solve(data, True)


""" MAIN FUNCTION """

if __name__ == "__main__":
    main(sys.argv, {
        f"day{DAY}_1": lambda data: day_with_validation(globals(),
                                                        YEAR, DAY, EXPECTED_1, 1, data),
        f"day{DAY}_2": lambda data: day_with_validation(globals(),
                                                        YEAR, DAY, EXPECTED_2, 2, data),
    }, YEAR)

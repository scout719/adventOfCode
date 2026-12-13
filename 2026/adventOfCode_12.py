# -*- coding: utf-8 -*-
# pylint: disable=wrong-import-position
from collections import defaultdict
from copy import deepcopy
from heapq import heappop, heappush
import os
import sys
import time

FILE_DIR = os.path.dirname(os.path.realpath(__file__))
sys.path.insert(0, FILE_DIR + "/")
sys.path.insert(0, FILE_DIR + "/../")
from common.utils import RED_SMALL_SQUARE, main  # NOQA: E402
from common.utils import day_with_validation  # NOQA: E402

YEAR = 2026
DAY = 12
EXPECTED_1 = 19472200
EXPECTED_2 = None

def day12_parse(data: list[str]):
    rooms = {}
    room_name = None
    starting = False
    in_recursive = False
    recursive = []
    mundane = []

    for line in data:
        if not line:
            if starting:
                assert in_recursive is False
                in_recursive = True
                starting = False
            elif in_recursive:
                assert starting is False
                in_recursive = False
            continue
        if line.startswith("Room"):
            if room_name:
                rooms[room_name] = (recursive, mundane)
            room_name = line.split("\"")[1]
            recursive = []
            mundane = []
            starting = True
            continue

        if in_recursive:
            recursive.append(list(line))
        else:
            mundane.append(list(line))
    rooms[room_name] = [recursive, mundane]
    return rooms

def day12_print(room, r=None, c=None):
    if r and c:
        room = deepcopy(room)
        room[r][c] = RED_SMALL_SQUARE
    R = len(room)
    for r in range(R):
        line = "".join(room[r])
        print(line)
    print()
    time.sleep(0.5)

def day12_recursive_idxs(R, C, iters, r, c):
    start_r = r
    start_c = c

    idx = []
    for _ in range(iters):
        idx.append((start_r % R, start_c % C))
        start_r = start_r // R
        start_c = start_c // C
    return list(reversed(idx))

def day12_get_outgoing_positions(R, C, edges, rooms, curr_iter, room, r, c, dr, dc):

    if (room, curr_iter, r, c, dr, dc) in edges:
        return edges[(room, curr_iter, r, c, dr, dc)]

    if curr_iter == 1:
        room_mundane = rooms[room][1]
        new_r, new_c = day12_recursive_idxs(R, C, curr_iter, r, c)[0]
        q2: list[tuple[int, int, int, int, int]] = [(0, dr, dc, new_r, new_c)]
        seen = {(new_r + dr * -1, new_c + dc * -1)}
        res = set()
        while q2:
            d, ddr, ddc, rr, cc = q2.pop(0)
            if (rr, cc) in seen:
                continue
            seen.add((rr, cc))

            if rr < 0 or rr >= R**(curr_iter) or cc < 0 or cc >= C**(curr_iter):
                res.add((d, (ddr, ddc), (rr, cc)))
                continue

            if room_mundane[rr][cc] == "#":
                continue

            for dddr, dddc in [(-1, 0), (0, 1), (1, 0), (0, -1)]:
                rrr, ccc = rr + dddr, cc + dddc
                q2.append((d + 1, dddr, dddc, rrr, ccc))

        edges[(room, curr_iter, r, c, dr, dc)] = res
        return res

    q = [(0, 0, dr, dc, r, c)]
    seen = set()
    while q:
        (_, cost, ddr, ddc, rr, cc) = heappop(q)
        if (rr, cc) in seen:
            continue
        seen.add((rr, cc))

        if rr < 0 or rr >= R**(curr_iter) or cc < 0 or cc >= C**(curr_iter):
            edges[(room, curr_iter, r, c, dr, dc)].add(
                (cost, (ddr, ddc), (rr, cc)))
            continue

        idx_r, idx_c = day12_recursive_idxs(R, C, curr_iter, rr, cc)[0]
        base_r = R**(curr_iter - 1) * idx_r
        new_r = rr - base_r
        base_c = C**(curr_iter - 1) * idx_c
        new_c = cc - base_c
        assert 0 <= new_r < R**(curr_iter - 1)
        assert 0 <= new_c < C**(curr_iter - 1)
        new_room = rooms[room][0][idx_r][idx_c]

        for (new_cost, (dddr, dddc), (rrr, ccc)) in \
                day12_get_outgoing_positions(R, C, edges, rooms, curr_iter - 1, new_room, new_r, new_c, ddr, ddc):
            heappush(q, (0, cost + new_cost, dddr, dddc,
                     base_r + rrr, base_c + ccc))

    return edges[(room, curr_iter, r, c, dr, dc)]

def day12_solve(data, _):
    rooms = day12_parse(data)
    R = len(rooms["T"][1])
    C = len(rooms["T"][1][0])

    edges = defaultdict(set)
    # # recursive + # mundane + 1
    iters = 8 + 1 + 1

    # For some reason, the solution is always starting at the middle of the left side
    outgoing = day12_get_outgoing_positions(
        R, C, edges, rooms, iters, "T", R ** iters // 2, 0, 0, 1)
    assert len(outgoing) == 1
    # (cost, (dr,dc), (r,c))
    # Since cost includes going out fof the square, subtract 1
    return outgoing.pop()[0] - 1

def day12_1(data):
    return day12_solve(data, False)

def day12_2(data):
    return day12_solve(data, True)


""" MAIN FUNCTION """

if __name__ == "__main__":
    main(sys.argv, {
        f"day{DAY}_1": lambda data: day_with_validation(globals(),
                                                        YEAR, DAY, EXPECTED_1, 1, data),
        f"day{DAY}_2": lambda data: day_with_validation(globals(),
                                                        YEAR, DAY, EXPECTED_2, 2, data),
    }, YEAR)

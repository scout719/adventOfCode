# -*- coding: utf-8 -*-
# pylint: disable=wrong-import-position
from collections import defaultdict
import math
import os
import sys

FILE_DIR = os.path.dirname(os.path.realpath(__file__))
sys.path.insert(0, FILE_DIR + "/")
sys.path.insert(0, FILE_DIR + "/../")
from common.utils import main  # NOQA: E402
from common.utils import day_with_validation  # NOQA: E402

YEAR = 2026
DAY = 6
EXPECTED_1 = "6"
EXPECTED_2 = None  # (12, 22)

def day6_parse(data: list[str]):
    lights = defaultdict(set)
    for line in data:
        id1, rest = line.split("-")
        for id2 in rest.split(","):
            lights[id1].add(id2)
            lights[id2].add(id1)
    return lights

def day6_distance(lights, all_dist, id1, id2):
    seen = set()
    q = [(0, id1)]
    while q:
        # dist, curr = heappop(q)
        dist, curr = q.pop(0)
        if curr in seen:
            continue
        # print(dist)
        seen.add(curr)
        if (id1, curr) not in all_dist:
            all_dist[(id1, curr)] = dist
            all_dist[(curr, id1)] = dist
        if curr == id2:
            return dist
        for other in lights[curr]:
            # if (curr, id2) in all_dist:
            # q.append((dist + all_dist[(other, id2)], id2))
            # heappush(q, (dist + all_dist[(curr, id2)], id2))
            # continue
            # heappush(q, (dist + 1, other))
            q.append((dist + 1, other))

def manhattan_trilaterate(anchors, lights, id1, extra_point=None):
    """
    anchors: [(anchor_x, anchor_y, measured_distance), ...]
    bounds: (min_x, max_x, min_y, max_y)
    Returns all integer (x, y) points matching every measurement.
    """
    distances = [
        day6_distance(lights, {}, "1", id1),
        day6_distance(lights, {}, "2", id1),
        day6_distance(lights, {}, "3", id1)]
    if extra_point:
        distances.append(day6_distance(lights, {}, extra_point, id1))
    min_x, max_x, min_y, max_y = [0, 100, 0, 100]
    solutions = []

    for x in range(min_x, max_x + 1):
        for y in range(min_y, max_y + 1):
            if all(abs(ax - x) + abs(ay - y) == distances[i]
                   for i, (ax, ay) in enumerate(anchors)):
                solutions.append((x, y))

    return solutions

def day6_solve(data, part2):
    lights = day6_parse(data)
    all_dist = defaultdict()
    max_len = math.sqrt(len(lights)) // 2 * 2

    if part2:
        anchors = [(47, 30), (29, 59), (56, 35)]
        target = "2026"
        middle = "972"
        if len(data) < 10:
            anchors = [(11, 20), (10, 22), (12, 20)]
            target = "7"
            middle = "6"

        corners = [id1 for id1, edges in lights.items() if len(edges) == 2]
        assert all(day6_distance(lights, {}, id1, middle) ==
                   max_len for id1 in corners), corners

        min_x = min(x for x, _ in anchors)
        min_y = min(y for _, y in anchors)
        max_x = max(x for x, _ in anchors)

        # Find which are the bottom left and right corners
        bottom_left = bottom_right = None
        for id1 in corners:
            coords = manhattan_trilaterate(anchors, lights, id1)
            if any(x <= min_x and y <= min_y for x, y in coords):
                bottom_left = id1
            elif any(x >= max_x and y <= min_y for x, y in coords):
                bottom_right = id1

        assert bottom_left is not None and bottom_right is not None

        for x1, y1 in manhattan_trilaterate(anchors, lights, bottom_left):
            # Find the x,y coordinate for bottom_left
            # that makes bottom_right match the distances to 1, 2 and 3
            # after 'moving' bottom_left to 0,0

            # move anchors to new 0,0 origin
            new_anchors = [(x - x1, y - y1) for x, y in anchors]

            # bottom_right: (40,0)
            converted_bottom_right_dists = tuple(
                [abs(40 - x) + abs(- y) for x, y in new_anchors])
            real_bottom_right_dists = tuple([
                day6_distance(lights, all_dist, "1", bottom_right),
                day6_distance(lights, all_dist, "2", bottom_right),
                day6_distance(lights, all_dist, "3", bottom_right)])

            if converted_bottom_right_dists == real_bottom_right_dists:
                # Found the right coordinate for bottom_left,
                # use that extra point to 'pin' the possible solution
                return manhattan_trilaterate(anchors + [(x1, y1)], lights, target, bottom_left)[0]

        assert False

    for id1 in lights.keys():
        safe = True
        for id2 in lights.keys():
            if id1 == id2:
                continue
            if (id1, id2) in all_dist:
                safe = all_dist[(id1, id2)] <= max_len
                if not safe:
                    break
                continue

            day6_distance(lights, all_dist, id1, id2)

            safe = all_dist[(id1, id2)] <= max_len
            if not safe:
                break
        if safe:
            return id1

    assert False

def day6_1(data):
    return day6_solve(data, False)

def day6_2(data):
    return day6_solve(data, True)


""" MAIN FUNCTION """

if __name__ == "__main__":
    main(sys.argv, {
        f"day{DAY}_1": lambda data: day_with_validation(globals(),
                                                        YEAR, DAY, EXPECTED_1, 1, data),
        f"day{DAY}_2": lambda data: day_with_validation(globals(),
                                                        YEAR, DAY, EXPECTED_2, 2, data),
    }, YEAR)

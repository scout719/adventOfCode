# -*- coding: utf-8 -*-
# pylint: disable=wrong-import-position
from collections import Counter, defaultdict
from copy import deepcopy
import datetime
from heapq import heappop, heappush
import math
import os
import sys
import time

FILE_DIR = os.path.dirname(os.path.realpath(__file__))
sys.path.insert(0, FILE_DIR + "/")
sys.path.insert(0, FILE_DIR + "/../")
from common.utils import BLUE_CIRCLE, RED_SMALL_SQUARE, main  # NOQA: E402
from common.utils import day_with_validation  # NOQA: E402

YEAR = 2026
DAY = 9
EXPECTED_1 = None  # 1853455
EXPECTED_2 = 2663193  # 662985

def day9_parse(data: list[str]):
    E = defaultdict(set)
    traces = {}
    R = len(data)
    C = len(data[0])
    for r in range(R):
        for c in range(C):
            traces[(r, c)] = data[r][c]
            if data[r][c] == "#":
                continue

            if data[r][c] != ".":
                for rr, cc in day9_pos(r, c, data[r][c]):
                    if 0 <= rr < R and 0 <= cc < C:
                        E[(r, c)].add((rr, cc))
            else:
                for rr, cc in day9_pos(r, c, data[r][c]):
                    if 0 <= rr < R and 0 <= cc < C and data[rr][cc] != "#":
                        E[(r, c)].add((rr, cc))

    # for r, c in E:
    #     for rr, cc in E:
    #         if (rr, cc) in E[(r, c)] and not (r, c) in E[(rr, cc)]:
    #             E[(r, c)].remove((rr, cc))

    return R, C, E, traces

def day9_pos(r, c, trace):
    if trace == "|":
        return {(r - 1, c), (r + 1, c)}
    if trace == "-":
        return {(r, c - 1), (r, c + 1)}
    if trace == "F":
        return {(r + 1, c), (r, c + 1)}
    if trace == "7":
        return {(r + 1, c), (r, c - 1)}
    if trace == "L":
        return {(r - 1, c), (r, c + 1)}
    if trace == "J":
        return {(r - 1, c), (r, c - 1)}
    if trace == "#":
        return set()
    assert trace == "."
    return {(r - 1, c), (r, c + 1), (r + 1, c), (r, c - 1)}

def day9_pos_inv(r, c, r1, c1, r2, c2):
    s = {(r1, c1), (r2, c2)}
    for trace in ["|", "-", "F", "7", "L", "J"]:
        s2 = day9_pos(r, c, trace)
        if len(s.difference(s2)) == 0:
            return trace
    assert False

def day9_cost(r, c, trace):
    cost_map = {
        "|": 2,
        "-": 3,
        "F": 5,
        "7": 7,
        "L": 11,
        "J": 13,
    }
    base_time = 1 + r + 1000 * c

    cost = cost_map.get(trace, None)
    assert cost is not None
    return base_time * cost

def day9_print(traces, curr=None):
    if curr is not None:
        r, c = curr
        traces = deepcopy(traces)
        traces[(r, c)] = RED_SMALL_SQUARE
    R = max(r for r, _ in traces.keys())
    C = max(c for _, c in traces.keys())
    for r in range(R):
        line = ""
        for c in range(C):
            line += traces[(r, c)]
        print(line)
    print("-" * 20)
    time.sleep(.1)

def day9_search2(r, c, prev_r, prev_c, start_r, start_c, traces, n_visited, missing_n):
    # if (r,c) == (0,5):
    #     sys.exit()

    # tmp_traces = deepcopy(traces)
    # # for rr,cc in visited:
    # #     tmp_traces[(rr,cc)] = BLUE_CIRCLE
    # tmp_traces[(r, c)] = RED_SMALL_SQUARE
    # R = max(r for r, _ in traces.keys())
    # C = max(c for _, c in traces.keys())
    # print(r, c)
    # day9_print(R, C, tmp_traces)
    # print("-" * 20)
    # time.sleep(.5)
    # if (missing_n - n_visited) / missing_n < 0.25:
    #     print(missing_n - n_visited)
    # if n_visited > 600:
    #     print(n_visited)

    o_r, o_c = r, c
    if (r, c) == (start_r, start_c):
        return n_visited == missing_n

    if traces[(r, c)] == "#":
        return False

    assert traces[(r, c)] == "."
    # while trace[(r, c)] != ".":
    # if traces[(r, c)] != ".":
    #     siblings = day9_pos(r, c, traces[(r, c)])
    #     if (prev_r, prev_c) in siblings:
    #         next_r, next_c = siblings.difference({(prev_r, prev_c)}).pop()

    #         success = day9_search(next_r, next_c, r, c,
    #                               start_r, start_c, traces, visited, all_pos)
    #         if not success:
    #             visited.remove((r, c))
    #         return success

    #     visited.remove((r, c))
    #     return False

    # poss = day9_possibilities(r, c, traces)
    # for trace in sorted(poss):
    #     siblings = day9_pos(r, c, trace)
    #     if (prev_r, prev_c) in siblings:
    #         next_r, next_c = siblings.difference({(prev_r, prev_c)}).pop()

    #         changed, valid = day9_apply(r, c, trace, traces)
    #         if valid and day9_search(next_r, next_c, r, c,
    #                                  start_r, start_c, traces, visited, all_pos):
    #             return True

    #         for rr, cc in changed:
    #             traces[(rr, cc)] = "."

    curr_trace = traces[(r, c)]
    rr, cc = prev_r, prev_c
    rrr, ccc = r, c
    for trace in day9_possibilities(r, c, traces):
        siblings = day9_pos(r, c, trace)
        if (prev_r, prev_c) in siblings:
            traces[(r, c)] = trace
            next_r, next_c = siblings.difference({(prev_r, prev_c)}).pop()
            fail = False
            while traces[(next_r, next_c)] != "." and (next_r, next_c) != (start_r, start_c):
                prev_r, prev_c = r, c
                r, c = next_r, next_c
                if (r, c) == (rrr, ccc):
                    fail = True
                    break
                # tmp_traces = deepcopy(traces)
                # # for rr,cc in visited:
                # #     tmp_traces[(rr,cc)] = BLUE_CIRCLE
                # tmp_traces[(r, c)] = BLUE_CIRCLE
                # R = max(r for r, _ in traces.keys())
                # C = max(c for _, c in traces.keys())
                # print(r, c)
                # day9_print(R, C, tmp_traces)
                # print("-" * 20)
                # time.sleep(.5)
                siblings = day9_pos(r, c, traces[(r, c)])
                assert (prev_r, prev_c) in siblings
                next_r, next_c = siblings.difference({(prev_r, prev_c)}).pop()
            if not fail:
                success = day9_search2(next_r, next_c, r, c,
                                       start_r, start_c, traces, n_visited + 1, missing_n)
                if success:
                    return True
            r, c = rrr, ccc
            prev_r, prev_c = rr, cc
            traces[(r, c)] = curr_trace
    return False

def day9_search(r, c, prev_r, prev_c, start_r, start_c, traces, visited, all_pos):
    if (r, c) in visited:
        return False

    visited.add((r, c))
    o_r, o_c = r, c
    if (r, c) == (start_r, start_c):
        all_visited = len(all_pos.difference(visited)) == 0
        if all_visited:
            return True
        else:
            visited.remove((r, c))
            return False

    if traces[(r, c)] == "#":
        visited.remove((r, c))
        return False

    # while trace[(r, c)] != ".":
    if traces[(r, c)] != ".":
        siblings = day9_pos(r, c, traces[(r, c)])
        if (prev_r, prev_c) in siblings:
            next_r, next_c = siblings.difference({(prev_r, prev_c)}).pop()

            success = day9_search(next_r, next_c, r, c,
                                  start_r, start_c, traces, visited, all_pos)
            if not success:
                visited.remove((r, c))
            return success

        visited.remove((r, c))
        return False

    for trace in ["|", "-", "F", "7", "L", "J"]:
        siblings = day9_pos(r, c, trace)
        if (prev_r, prev_c) in siblings:

            (r3, c3), (r4, c4) = day9_all(r, c).difference(siblings)
            s3 = day9_pos(r3, c3, traces[(r3, c3)])
            s4 = day9_pos(r4, c4, traces[(r4, c4)])
            if (len(s3) == 2 and (r, c) in s3) or (len(s4) == 2 and (r, c) in s4):
                continue

            next_r, next_c = siblings.difference({(prev_r, prev_c)}).pop()
            curr_trace = traces[(r, c)]
            traces[(r, c)] = trace
            success = day9_search(next_r, next_c, r, c,
                                  start_r, start_c, traces, visited, all_pos)
            if success:
                return True
            else:
                traces[(r, c)] = curr_trace

    visited.remove((o_r, o_c))
    return False


def day9_search3(r, c, prev_r, prev_c, start_r, start_c, traces, all_pos):
    if (r, c) == (start_r, start_c):
        return day9_valid(traces, all_pos)

    poss = day9_possibilities(r, c, traces)
    for trace in poss:
        siblings = day9_pos(r, c, trace)
        if (prev_r, prev_c) in siblings:
            next_r, next_c = siblings.difference({(prev_r, prev_c)}).pop()
            new_prev_r, new_prev_c = r, c
            changed, valid = day9_apply(r, c, trace, traces)

            if valid:
                cycle, seen = (False, {})  # day9_is_cycle(r, c, traces)

                if (not cycle or len(seen) == all_pos):

                    if cycle:
                        return True

                    l = 1
                    while traces[(next_r, next_c)] != "." and (next_r, next_c) != (r, c):
                        siblings = day9_pos(
                            next_r, next_c, traces[(next_r, next_c)])
                        assert (new_prev_r, new_prev_c) in siblings
                        tmp_r, tmp_c = next_r, next_c
                        next_r, next_c = siblings.difference(
                            {(new_prev_r, new_prev_c)}).pop()
                        new_prev_r, new_prev_c = tmp_r, tmp_c
                        l += 1

                    if (next_r, next_c) == (r, c):
                        if l == all_pos:
                            return True
                    elif day9_search3(next_r, next_c, new_prev_r, new_prev_c, start_r, start_c, traces, all_pos):
                        return True

            for rr, cc in changed:
                traces[(rr, cc)] = "."

    return False

def day9_is_cycle(r, c, traces):
    assert traces[(r, c)] not in ["#", "."]
    siblings = day9_pos(r, c, traces[(r, c)])
    prev_r, prev_c = (r, c)
    curr_r, curr_c = siblings.pop()
    seen = {(r, c)}
    while (curr_r, curr_c) != (r, c):
        assert (curr_r, curr_c) not in seen

        # day9_print(traces, (curr_r, curr_c))

        seen.add((curr_r, curr_c))
        siblings = day9_pos(curr_r, curr_c, traces[(curr_r, curr_c)])
        assert (prev_r, prev_c) in siblings, (r, c)
        if len(siblings) == 2:
            next_r, next_c = siblings.difference({(prev_r, prev_c)}).pop()
            prev_r, prev_c = curr_r, curr_c
            curr_r, curr_c = next_r, next_c
        else:
            return False, seen
    assert (curr_r, curr_c) == (r, c)
    return True, seen

def day9_valid(traces, all_pos):
    # all_pos = {p for p, trace in traces.items() if trace != "#"}

    # for (r, c), trace in traces.items():
    #     if trace == "#":
    #         continue
    #     assert traces[(r, c)] != "."
    #     siblings = day9_pos(r, c, trace)
    #     (r1, c1), (r2, c2) = siblings.pop(), siblings.pop()
    #     if (r, c) not in day9_pos(r1, c1, traces[(r1, c1)]) or \
    #        (r, c) not in day9_pos(r2, c2, traces[(r2, c2)]):
    #         return False

    # siblings = day9_pos(r, c, traces[(r, c)])
    # if (prev_r, prev_c) in siblings:
    #      next_r, next_c = siblings.difference({(prev_r, prev_c)}).pop()
    #       success = day9_search(next_r, next_c, r, c,
    #                              start_r, start_c, traces, visited, all_pos)
    #        if not success:
    #             visited.remove((r, c))
    #         return success

    is_cycle, seen = day9_is_cycle(0, 0, traces)
    return is_cycle and len(seen) == all_pos

    seen = set()
    q = [(0, 0)]
    while q:
        r, c = q.pop()
        if (r, c) in seen:
            continue
        seen.add((r, c))
        for rr, cc in day9_pos(r, c, traces[(r, c)]):
            if (rr, cc) in seen:
                continue
            q.append((rr, cc))

    return len(seen) == all_pos
    return True


def day9_complete(traces, others, r, c):
    all_pos = {(r, c) for (r, c), trace in traces.items() if trace != "#"}
    seen = set()
    q = []
    while q:
        rr, cc = q.pop(0)
        if (rr, cc) in seen:
            continue
        seen.add((rr, cc))

    return len(all_pos.difference(seen)) == 0

def day9_possibilities(r, c, traces, t=False):
    fixed = []
    for (rr, cc) in day9_all(r, c):
        if traces[(rr, cc)] in [".", "#"]:
            continue
        s3 = day9_pos(rr, cc, traces[(rr, cc)])
        assert len(s3) == 2
        if (r, c) in s3:
            fixed.append((rr, cc))
    if len(fixed) > 2:
        # Impossible
        return []

    assert len(fixed) <= 2, (r, c, traces[(r, c)], traces[(
        r - 1, c)], traces[(r + 1, c)], traces[(r, c - 1)], traces[(r, c + 1)])

    if len(fixed) == 2:
        m = {
            tuple(sorted([(r - 1, c), (r + 1, c)])): "|",
            tuple(sorted([(r, c - 1), (r, c + 1)])): "-",
            tuple(sorted([(r + 1, c), (r, c + 1)])): "F",
            tuple(sorted([(r + 1, c), (r, c - 1)])): "7",
            tuple(sorted([(r - 1, c), (r, c + 1)])): "L",
            tuple(sorted([(r - 1, c), (r, c - 1)])): "J"
        }
        return [m[tuple(sorted(fixed))]]

    if t:
        return [".", ".", "."]

    poss = []
    for trace in ["|", "-", "F", "7", "L", "J"]:
        siblings = day9_pos(r, c, trace)
        assert len(siblings) == 2
        (r1, c1), (r2, c2) = siblings.pop(), siblings.pop()
        s1 = day9_pos(r1, c1, traces[(r1, c1)])
        s2 = day9_pos(r2, c2, traces[(r2, c2)])

        (r3, c3), (r4, c4) = day9_all(r, c).difference({(r1, c1), (r2, c2)})
        s3 = day9_pos(r3, c3, traces[(r3, c3)])
        s4 = day9_pos(r4, c4, traces[(r4, c4)])
        if (len(s3) == 2 and (r, c) in s3) or (len(s4) == 2 and (r, c) in s4):
            continue

        if (r, c) in s1 and \
           (r, c) in s2:  # and len(s1) == 2 and len(s2) == 2:
            poss.append(trace)
    return poss

def day9_all(r, c):
    return {
        (r - 1, c),
        (r + 1, c),
        (r, c - 1),
        (r, c + 1),
    }

def day9_apply(r, c, trace, traces):
    assert traces[(r, c)] != "#"
    if traces[(r, c)] != ".":
        return {}, True

    traces[(r, c)] = trace
    changed = {(r, c)}
    for rr, cc in day9_all(r, c):
        if traces[(rr, cc)] == "#":
            continue
        poss = day9_possibilities(rr, cc, traces, True)
        if len(poss) == 0:
            return changed, False
        if len(poss) == 1:
            other_changed, valid = day9_apply(rr, cc, poss[0], traces)
            changed.update(other_changed)
            if not valid:
                return changed, False
    return changed, True

def day9_complete2(missing, traces, all_pos):
    if len(missing) == 0:
        return day9_valid(traces, all_pos)

    if len(missing) % 100 == 0:
        print((time.time() * 10) // 1 / 10, len(missing))

    # cost, r, c = heappop(missing)
    (r, c) = missing.pop()
    # while traces[(r, c)] != ".":
    #     if len(missing) == 0:
    #         return day9_valid(traces, all_pos)
    #     (r, c) = missing.pop()

    assert traces[(r, c)] == ".", traces[(r, c)]

    # if (r,c) == (0,5):
    #     sys.exit()

    day9_print(traces, (r, c))

    # tmp = traces[(r, c)]
    # traces[(r, c)] = "@"
    # R = max(r for r, _ in traces.keys())
    # C = max(c for _, c in traces.keys())
    # day9_print(R, C, traces)
    # print("-" * 20)
    # traces[(r, c)] = tmp

    # poss = []
    # for trace in ["|", "-", "F", "7", "L", "J"]:
    #     siblings = day9_pos(r, c, trace)
    #     assert len(siblings) == 2
    #     (r1, c1), (r2, c2) = siblings.pop(), siblings.pop()
    #     s1 = day9_pos(r1, c1, traces[(r1, c1)])
    #     s2 = day9_pos(r2, c2, traces[(r2, c2)])

    #     (r3, c3), (r4, c4) = day9_all(r, c).difference({(r1, c1), (r2, c2)})
    #     s3 = day9_pos(r3, c3, traces[(r3, c3)])
    #     s4 = day9_pos(r4, c4, traces[(r4, c4)])
    #     if (len(s3) == 2 and (r, c) in s3) or (len(s4) == 2 and (r, c) in s4):
    #         continue
    #     if (r, c) in s1 and \
    #        (r, c) in s2:  # and len(s1) == 2 and len(s2) == 2:
    #         poss.append((len(s1) + len(s2), trace))

    poss = day9_possibilities(r, c, traces)
    for trace in sorted(poss):

        # new_missing = deepcopy(missing)
        # new_traces = deepcopy(traces)
        # new_traces[(r, c)] = trace
        # day9_converge(new_traces, new_missing)

        changed, valid = day9_apply(r, c, trace, traces)
        missing.difference_update(changed)
        # for _, r2, c2 in missing:
        #     new_poss = day9_possibilities(r2, c2, traces)
        #     heappush(new_missing, (len(new_poss), r2, c2))
        if valid and day9_complete2(missing, traces, all_pos):
            # for (rr, cc), trace2 in new_traces.items():
            #     traces[(rr, cc)] = trace2
            return True

        for rr, cc in changed:
            traces[(rr, cc)] = "."
        missing.update(changed)

    # new_cost = day9_possibilities(r, c, traces)
    # heappush(missing, (0, r, c))
    # missing.add((r, c))
    return False

def day9_complete3(missing, traces, all_pos, possibilites):
    if len(missing) == 0:
        # day9_print(traces)
        return day9_valid(traces, all_pos)

    if len(missing) % 100 == 0:
        print((time.time() * 10) // 1 / 10, len(missing))

    (r, c) = missing.pop()
    assert traces[(r, c)] == ".", traces[(r, c)]

    poss = day9_possibilities(r, c, traces)
    for trace in poss:

        changed, valid = day9_apply(r, c, trace, traces)
        missing.difference_update(changed)

        if valid:
            cycle, seen = day9_is_cycle(r, c, traces)

            if (not cycle or len(seen) == all_pos) and day9_complete3(missing, traces, all_pos, possibilites):
                return True

        for rr, cc in changed:
            traces[(rr, cc)] = "."
        missing.update(changed)
    return False

def day9_total_cost(traces):
    ans = 0
    for (r, c), trace in traces.items():
        if trace not in ["#", "."]:
            ans += day9_cost(r, c, trace)
    return ans

def day9_converge(traces, missing):
    while True:
        changed = False
        for (r, c) in list(missing):
            trace = traces[(r, c)]
            poss = day9_possibilities(r, c, traces)
            if len(poss) == 1:
                trace = poss[0]
                traces[(r, c)] = trace
                changed = True
                missing.remove((r, c))

        if not changed:
            break

def day9_solve(data, part2):
    R, C, E, traces = day9_parse(data)

    for r in range(-1, R + 1):
        for c in range(-1, C + 1):
            if r == -1 or r == R or c == -1 or c == C:
                traces[(r, c)] = "#"

    E = defaultdict(set)
    missing = set()
    for (r, c), trace in traces.items():
        if trace == ".":
            missing.add((r, c))
            for dr, dc in [(-1, 0), (0, 1), (1, 0), (0, -1)]:
                rr, cc = r + dr, c + dc
                if 0 <= rr < R and 0 <= cc < C:
                    E[(r, c)].add((rr, cc))

    day9_converge(traces, missing)
    ans = day9_total_cost(traces)

    # 2616584648 low
    if not part2:
        return ans

    assert len(missing) == len(
        [1 for trace in traces.values() if trace == "."])

    all_pos = {(r, c) for (r, c), trace in traces.items() if trace != "#"}

    # while True:
    #     changed = False

    #     if not changed:
    #         return day9_total_cost(traces)

    # while traces[(start_r, start_c)] != ".":
    #     prev_r, prev_c = start_r, start_c
    #     siblings = day9_pos(start_r, start_c, traces[(start_r, start_c)])
    #     start_r, start_c = siblings.difference(
    #         {(prev_r, prev_c)}).pop()
    #     assert (prev_r, prev_c) in siblings

    # poss = {}
    # for (r, c) in traces.keys():
    #     poss[(r, c)] = day9_possibilities(r, c, traces)
    # return poss

    # TRY 1
    # (start_r, start_c) = [(r, c) for (r, c),
    #                       trace in traces.items() if trace not in ["#", "."]][0]
    # prev_r, prev_c = day9_pos(
    #     start_r, start_c, traces[(start_r, start_c)]).pop()
    # day9_search(start_r, start_c, prev_r, prev_c,
    #             prev_r, prev_c, traces, set(), all_pos)

    # TRY 2
    # (start_r, start_c) = [(r, c) for (r, c),
    #                       trace in traces.items() if trace not in [".", "#"]][0]
    # prev_r, prev_c = day9_pos(
    #     start_r, start_c, traces[(start_r, start_c)]).pop()
    # while traces[(start_r, start_c)] != ".":
    #     siblings = day9_pos(start_r, start_c, traces[(start_r, start_c)])
    #     rr, cc = start_r, start_c
    #     start_r, start_c = siblings.difference({(prev_r, prev_c)}).pop()
    #     prev_r, prev_c = rr, cc

    # day9_search2(start_r, start_c, prev_r, prev_c,
    #              prev_r, prev_c, traces, 0, len(missing))

    # TRY 3
    # all_pos = len(all_pos)
    # assert day9_complete2(missing, traces, all_pos)

    # TRY 4
    # map_poss = {}
    # for (r, c) in missing:
    #     map_poss[(r, c)] = day9_possibilities(r, c, traces)

    # assert day9_complete3(missing, traces, len(all_pos), map_poss)

    # TRY 5
    (start_r, start_c) = [(r, c) for (r, c),
                          trace in traces.items() if trace not in ["#", "."]][0]
    prev_r, prev_c = day9_pos(
        start_r, start_c, traces[(start_r, start_c)]).pop()
    day9_search3(start_r, start_c, prev_r, prev_c,
                 prev_r, prev_c, traces, len(all_pos))

    # F-7#F7
    # L7|FJ|
    # F|LJFJ
    # L|F7L7
    # FLJL-J
    # L-J#LJ
    return day9_total_cost(traces)


def day9_1(data):
    return day9_solve(data, False)

def day9_2(data):
    return day9_solve(data, True)


""" MAIN FUNCTION """

if __name__ == "__main__":
    main(sys.argv, {
        f"day{DAY}_1": lambda data: day_with_validation(globals(),
                                                        YEAR, DAY, EXPECTED_1, 1, data),
        f"day{DAY}_2": lambda data: day_with_validation(globals(),
                                                        YEAR, DAY, EXPECTED_2, 2, data),
    }, YEAR)

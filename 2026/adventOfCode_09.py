# -*- coding: utf-8 -*-
# pylint: disable=wrong-import-position
from copy import deepcopy
import os
import sys
import time

FILE_DIR = os.path.dirname(os.path.realpath(__file__))
sys.path.insert(0, FILE_DIR + "/")
sys.path.insert(0, FILE_DIR + "/../")
from common.utils import RED_SMALL_SQUARE, main  # NOQA: E402
from common.utils import day_with_validation  # NOQA: E402

YEAR = 2026
DAY = 9
EXPECTED_1 = 1853455
EXPECTED_2 = 2663193

def day9_parse(data: list[str]):
    traces = {}
    R = len(data)
    C = len(data[0])
    for r in range(R):
        for c in range(C):
            traces[(r, c)] = data[r][c]
            if data[r][c] == "#":
                continue

    return R, C, traces

def day9_siblings(r, c, trace):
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

def day9_neighbors(r, c):
    return {
        (r - 1, c),
        (r + 1, c),
        (r, c - 1),
        (r, c + 1),
    }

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

def day9_total_cost(traces):
    ans = 0
    for (r, c), trace in traces.items():
        if trace not in ["#", "."]:
            ans += day9_cost(r, c, trace)
    return ans

def day9_print(traces: dict[tuple[int, int], str], curr=None):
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

def day9_is_cycle(r, c, traces):
    assert traces[(r, c)] not in ["#", "."]
    siblings = day9_siblings(r, c, traces[(r, c)])
    prev_r, prev_c = (r, c)
    curr_r, curr_c = siblings.pop()
    seen = {(r, c)}
    while (curr_r, curr_c) != (r, c):
        assert (curr_r, curr_c) not in seen

        seen.add((curr_r, curr_c))
        siblings = day9_siblings(curr_r, curr_c, traces[(curr_r, curr_c)])
        assert (prev_r, prev_c) in siblings, (r, c)
        if len(siblings) == 2:
            next_r, next_c = siblings.difference({(prev_r, prev_c)}).pop()
            prev_r, prev_c = curr_r, curr_c
            curr_r, curr_c = next_r, next_c
        else:
            return False, seen
    assert (curr_r, curr_c) == (r, c)
    return True, seen

def day9_is_valid(traces, all_pos):
    is_cycle, seen = day9_is_cycle(0, 0, traces)
    return is_cycle and len(seen) == all_pos

def day9_possibilities(r, c, traces, t=False):
    fixed = []
    for (rr, cc) in day9_neighbors(r, c):
        if traces[(rr, cc)] in [".", "#"]:
            continue
        s3 = day9_siblings(rr, cc, traces[(rr, cc)])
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
        siblings = day9_siblings(r, c, trace)
        assert len(siblings) == 2
        (r1, c1), (r2, c2) = siblings.pop(), siblings.pop()
        s1 = day9_siblings(r1, c1, traces[(r1, c1)])
        s2 = day9_siblings(r2, c2, traces[(r2, c2)])

        (r3, c3), (r4, c4) = day9_neighbors(
            r, c).difference({(r1, c1), (r2, c2)})
        s3 = day9_siblings(r3, c3, traces[(r3, c3)])
        s4 = day9_siblings(r4, c4, traces[(r4, c4)])
        if (len(s3) == 2 and (r, c) in s3) or (len(s4) == 2 and (r, c) in s4):
            continue

        if (r, c) in s1 and \
           (r, c) in s2:
            poss.append(trace)
    return poss

def day9_apply(r, c, trace, traces):
    assert traces[(r, c)] != "#"
    if traces[(r, c)] != ".":
        return {}, True

    traces[(r, c)] = trace
    changed = {(r, c)}
    for rr, cc in day9_neighbors(r, c):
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

def day9_fill_missing(missing, traces, all_pos):
    if len(missing) == 0:
        return day9_is_valid(traces, all_pos)

    (r, c) = sorted(missing)[0]
    missing.remove((r, c))
    assert traces[(r, c)] == ".", traces[(r, c)]

    poss = day9_possibilities(r, c, traces)

    for trace in poss:

        changed, valid = day9_apply(r, c, trace, traces)
        missing.difference_update(changed)

        if valid:
            cycle, seen = day9_is_cycle(r, c, traces)

            if (not cycle or len(seen) == all_pos) and day9_fill_missing(missing, traces, all_pos):
                return True

        for rr, cc in changed:
            traces[(rr, cc)] = "."
        missing.update(changed)
    return False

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

def day9_complete_cyle(r, c, prev_r, prev_c, start_r, start_c, traces, all_pos):
    if (r, c) == (start_r, start_c):
        return day9_is_valid(traces, all_pos)

    poss = day9_possibilities(r, c, traces)
    for trace in poss:
        siblings = day9_siblings(r, c, trace)
        if (prev_r, prev_c) in siblings:
            next_r, next_c = siblings.difference({(prev_r, prev_c)}).pop()
            new_prev_r, new_prev_c = r, c
            changed, valid = day9_apply(r, c, trace, traces)

            if valid:
                l = 1
                while traces[(next_r, next_c)] != "." and (next_r, next_c) != (r, c):
                    siblings = day9_siblings(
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
                elif day9_complete_cyle(next_r, next_c, new_prev_r, new_prev_c, start_r, start_c, traces, all_pos):
                    return True

            for rr, cc in changed:
                traces[(rr, cc)] = "."

    return False

def day9_solve(data, part2):
    R, C, traces = day9_parse(data)

    for r in range(-1, R + 1):
        for c in range(-1, C + 1):
            if r == -1 or r == R or c == -1 or c == C:
                traces[(r, c)] = "#"

    missing = {(r, c) for (r, c), trace in traces.items() if trace == "."}

    day9_converge(traces, missing)
    ans = day9_total_cost(traces)

    if not part2:
        # 2616584648 low
        return ans

    # Try to apply each possibility on each cell
    # if it turns out there is only 1 solution
    # because the others would cause an invalid board
    # or a smaller cycle, then set it
    changed = True
    while changed:
        changed = False
        new_missing = set()
        for (r, c) in list(sorted(missing)):
            if traces[(r, c)] != ".":
                continue
            poss = day9_possibilities(r, c, traces)
            valids = set()
            if len(poss) > 1:
                for trace in poss:
                    new_traces = deepcopy(traces)
                    _, valid = day9_apply(r, c, trace, new_traces)

                    if valid:
                        cycle, _ = day9_is_cycle(r, c, new_traces)

                        if not cycle:
                            valids.add(trace)
                            if len(valids) > 1:
                                break
            else:
                assert len(poss) == 1
                valids.add(poss[0])
            if len(valids) == 1:
                day9_apply(r, c, valids.pop(), traces)
                changed = True
            else:
                new_missing.add((r, c))
        missing = new_missing

    assert len(missing) == len(
        [1 for trace in traces.values() if trace == "."])

    all_pos = {(r, c) for (r, c), trace in traces.items() if trace != "#"}

    # TRY 4
    # assert day9_fill_missing(missing, traces, len(all_pos))

    # TRY 5
    (start_r, start_c) = [(r, c) for (r, c),
                          trace in traces.items() if trace not in ["#", "."]][0]
    prev_r, prev_c = day9_siblings(
        start_r, start_c, traces[(start_r, start_c)]).pop()
    assert day9_complete_cyle(start_r, start_c, prev_r, prev_c,
                              prev_r, prev_c, traces, len(all_pos))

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

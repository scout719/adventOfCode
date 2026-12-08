# -*- coding: utf-8 -*-
# pylint: disable=wrong-import-position
from collections import defaultdict
import os
import sys
import z3

FILE_DIR = os.path.dirname(os.path.realpath(__file__))
sys.path.insert(0, FILE_DIR + "/")
sys.path.insert(0, FILE_DIR + "/../")
from common.utils import main  # NOQA: E402
from common.utils import day_with_validation  # NOQA: E402

YEAR = 2026
DAY = 7
EXPECTED_1 = (10185, 13797)
EXPECTED_2 = None  # (1,33)

def day7_at(alias, pos, id1, x, y, _):
    id1 = day7_alias(alias, id1)
    if id1 not in pos:
        pos[id1] = (x, y)
        return True
    assert pos[id1] == (x, y)
    return False

def day7_from(alias, pos, id1, dx, dy, id2):
    id1 = day7_alias(alias, id1)
    id2 = day7_alias(alias, id2)
    if id2 not in pos:
        # If ID1 is known, apply inverse operation to calculate ID2
        if id1 in pos:
            x, y = pos[id1]
            pos[id2] = (x - dx, y - dy)
        return id1 in pos
    if id1 in pos:
        return False
    x, y = pos[id2]
    pos[id1] = (x + dx, y + dy)
    return True

def day7_between(alias, pos, id1, a, b, _):
    id1 = day7_alias(alias, id1)
    a = day7_alias(alias, a)
    b = day7_alias(alias, b)

    # If 2 of the 3 IDs are known, apply inverse operation to calculate the last one
    updated = False
    if a not in pos and b in pos and id1 in pos:
        ax, ay = pos[b]
        bx, by = pos[id1]
        pos[a] = (bx + (bx - ax), by + (by - ay))
        updated = True

    if b not in pos and a in pos and id1 in pos:
        ax, ay = pos[a]
        bx, by = pos[id1]
        pos[b] = (bx + (bx - ax), by + (by - ay))
        updated = True

    if a not in pos or b not in pos:
        return updated

    if id1 in pos:
        return updated

    ax, ay = pos[a]
    bx, by = pos[b]
    pos[id1] = (ax + (bx - ax) // 2, ay + (by - ay) // 2)
    return True

def day7_alias(alias, id1):
    if id1 in alias:
        while id1 in alias and id1 != sorted(alias[id1])[0]:
            id1 = sorted(alias[id1])[0]
    return id1

def day7_update_alias(alias, id1, id2):
    new_alias1 = set()
    new_alias2 = set()
    for id1_ in alias.get(id1, [id1]):
        for id2_ in alias.get(id2, [id2]):
            new_alias1.update([id1_, id2_])
            new_alias2.update([id1_, id2_])
    alias[id1].update(new_alias1)
    alias[id2].update(new_alias2)

def day7_calculate_alias(between, from_):
    alias = defaultdict(set)
    while True:
        before = len(alias)

        # A is DX,DY from B
        # A is DX,DY from C
        # Then B == C
        for same in from_.values():
            for id1, x1, y1 in same:
                for id2, x2, y2 in same:
                    if id1 != id2 and x1 == x2 and y1 == y2:
                        day7_update_alias(alias, id1, id2)

        # A is DX,DY from B
        # C is DX,DY from B
        # Then A == C
        for id1, froms1 in from_.items():
            for id2, froms2 in from_.items():
                if id1 == id2:
                    continue

                a = set((day7_alias(alias, idd), x, y) for idd, x, y in froms1)
                b = set((day7_alias(alias, idd), x, y) for idd, x, y in froms2)

                if len(a.intersection(b)) > 0:
                    day7_update_alias(alias, id1, id2)

        # A is between B and C
        # A is between B and D
        # Then C == D
        # Applies to any match between the first and second rule,
        # as long as there is a matching ID of both
        for pairs in between.values():
            if len(pairs) == 2:
                a1, b1 = sorted(pairs)[0]
                a2, b2 = sorted(pairs)[1]
                a1 = day7_alias(alias, a1)
                b1 = day7_alias(alias, b1)
                a2 = day7_alias(alias, a2)
                b2 = day7_alias(alias, b2)

                if a1 == a2:
                    day7_update_alias(alias, b1, b2)
                elif b1 == b2:
                    day7_update_alias(alias, a1, a2)
                elif a1 == b2:
                    day7_update_alias(alias, a2, b1)
                elif a2 == b1:
                    day7_update_alias(alias, a1, b2)
            else:
                assert len(pairs) == 1

        # A is between B and C
        # D is between B and C
        # Then A == D
        for id1, between1 in between.items():
            for id2, between2 in between.items():
                if id1 == id2:
                    continue

                a = set((day7_alias(alias, idd1), day7_alias(alias, idd2))
                        for idd1, idd2 in between1)
                b = set((day7_alias(alias, idd1), day7_alias(alias, idd2))
                        for idd1, idd2 in between2)

                if len(a.intersection(b)) > 0:
                    day7_update_alias(alias, id1, id2)

        if len(alias) == before:
            break

    return alias

def day7_z3_var(id1):
    return z3.Real(f"{id1}_x"), z3.Real(f"{id1}_y")

def day7_parse(data: list[str]):
    insts = []
    conds = []
    between = defaultdict(set)
    from_ = defaultdict(set)

    for line in data:
        id1, rest = line.split(" is ")
        if rest.startswith("at"):
            x, y = rest.replace("at ", "").split(",")
            x, y = int(x), int(y)
            insts.append((id1, day7_at, x, y, None))

            id1_x, id1_y = day7_z3_var(id1)
            conds.append(id1_x == x)
            conds.append(id1_y == y)

        elif rest.startswith("between"):
            a, b = rest.replace("between ", "").split(" and ")
            insts.append((id1, day7_between, a, b, None))

            id1_x, id1_y = day7_z3_var(id1)
            a_x, a_y = day7_z3_var(a)
            b_x, b_y = day7_z3_var(b)
            conds.append(id1_x == a_x + (b_x - a_x) / 2)
            conds.append(id1_y == a_y + (b_y - a_y) / 2)

            between[id1].add((a, b))

        else:
            assert " from " in line
            coords, id2 = rest.split(" from ")
            dx, dy = coords.split(",")
            dx = dx[1:] if dx.startswith("+") else dx
            dy = dy[1:] if dy.startswith("+") else dy
            dx, dy = int(dx), int(dy)
            insts.append((id1, day7_from, int(dx), int(dy), id2))

            id1_x, id1_y = day7_z3_var(id1)
            id2_x, id2_y = day7_z3_var(id2)
            conds.append(id1_x == id2_x + dx)
            conds.append(id1_y == id2_y + dy)

            from_[id1].add((id2, dx, dy))

    alias = day7_calculate_alias(between, from_)

    return insts, conds, alias

def day7_solve(data, part2):
    insts, conds, alias = day7_parse(data)

    if part2:
        solver = z3.Solver()
        for c in conds:
            solver.add(c)
        solver.check()

        m = solver.model()
        X_x, X_y = day7_z3_var("X")
        return m[X_x], m[X_y]

    pos = {}
    target = "SHOVEL" if not part2 else "X"

    while True:
        changed = False
        for id1, f, a, b, c in insts:
            changed |= f(alias, pos, id1, a, b, c)

            if target in pos:
                return pos[target]

        if not changed:
            break

    # 16169, 20415
    return pos.get(day7_alias(alias, target), None)

def day7_1(data):
    return day7_solve(data, False)

def day7_2(data):
    return day7_solve(data, True)


""" MAIN FUNCTION """

if __name__ == "__main__":
    main(sys.argv, {
        f"day{DAY}_1": lambda data: day_with_validation(globals(),
                                                        YEAR, DAY, EXPECTED_1, 1, data),
        f"day{DAY}_2": lambda data: day_with_validation(globals(),
                                                        YEAR, DAY, EXPECTED_2, 2, data),
    }, YEAR)

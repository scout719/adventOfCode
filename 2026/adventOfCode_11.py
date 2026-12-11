# -*- coding: utf-8 -*-
# pylint: disable=wrong-import-position
# pylint: disable=self-assigning-variable
# pylint: disable=unused-argument
import os
import sys

FILE_DIR = os.path.dirname(os.path.realpath(__file__))
sys.path.insert(0, FILE_DIR + "/")
sys.path.insert(0, FILE_DIR + "/../")
from common.utils import main  # NOQA: E402
from common.utils import day_with_validation  # NOQA: E402

YEAR = 2026
DAY = 11
EXPECTED_1 = 3545
EXPECTED_2 = 40

def day11_parse(data: list[str]):
    P = []
    P2 = []
    for line in data:
        def true_cond(acc, val=0):
            return True
        curr_cond = true_cond
        cond = None
        if "if" in line:
            line, cond = line.split(" if ")
            a, comp, val = cond.split(" ")
            assert a == "acc"
            val = int(val)
            if comp == ">":
                def greater_cond(acc, val=val):
                    return acc > val
                curr_cond = greater_cond
            else:
                assert comp == "<"

                def less_cond(acc, val=val):
                    return acc < val
                curr_cond = less_cond
        rest = line.split(" = ")[1]
        left, op, right = rest.split(" ")

        if op == "+":
            curr_op = None
            val = None
            if left == "acc":
                val = int(right)
            else:
                assert right == "acc"
                val = int(left)

            def inc(acc, val=val):
                return acc + val
            curr_op = inc
        else:
            assert op == "-"
            curr_op = None
            val = None
            signal = 1
            if left == "acc":
                val = int(right)
                assert val > 0
            else:
                signal = -1
                assert right == "acc"
                val = int(left)

            def dec(acc, val=val, signal=signal):
                return acc * signal - val * signal
            curr_op = dec

        P.append((curr_op, curr_cond))
        P2.append((line.split(" ")[2:], cond.split(" ") if cond else None))

    return P, P2

def day11_apply(P, acc):
    for curr_op, curr_cond in P:
        if curr_cond(acc):
            acc = curr_op(acc)
    return acc

def day11_part2_try1(P, P2):
    poss = {2026}
    for i, (op, cond) in enumerate(reversed(P2)):
        l, o, r = op
        val = None
        if o == "+":
            assert l == "acc"
            val = int(r)
        else:
            assert o == "-"
            assert r == "acc"
            val = int(l)

        if not cond:
            if o == "+":
                poss = {n - val for n in poss}
            else:
                assert o == "-"
                poss = {val - n for n in poss}
        else:
            new_poss = set()
            l, cmp, r = cond
            num = int(r)
            assert l == "acc"
            if cmp == "<":
                new_poss.update({n for n in poss if n >= num})
                if o == "+":
                    tmp = {n for n in poss if n < num + val}
                    new_poss.update({n - val for n in tmp})

                else:
                    tmp = {n for n in poss if n > val - num}
                    new_poss.update({val - n for n in tmp})
            else:
                assert cmp == ">"
                new_poss.update({n for n in poss if n <= num})
                if o == "+":
                    tmp = {n for n in poss if n > num + val}
                    new_poss.update({n - val for n in tmp})
                else:
                    tmp = {n for n in poss if n < val - num}
                    new_poss.update({val - n for n in tmp})
            poss = new_poss
        assert all(day11_apply(P[len(P) - 1 - i:], n)
                   == 2026 for n in poss), poss
    return len(poss)

def day11_part2_try2(P, P2):
    # acc =  acc  + <val> -> [v1, v2[ -> [v1 - <val>, v2 - <val>[
    # acc = <val> -  acc  -> [v1, v2[ -> [<val> - v1, <val> - v2[
    # acc = ... if acc < <num>  intervals: -, <num>[ and [num, +[
    #               { keep poss that are >= num } and
    #               if <val> - acc,
    #                   flip range to ]<val> - <num>, +[ -> keep poss that are > <val> - <num>
    #                   For those map v -> <val>-v
    #               if acc + <val>,
    #                   update range to ]-, <num> + <val>[ -> keep poss that are < <num> + <val>
    #                   For those map v -> v-<val>
    # acc = ... if acc > <num>  intervals: ]-, <num>] and ]num, +[
    #               { keep poss that are <= num } and
    #               if <val> - acc,
    #                   flip range to ]-, <val> - <num>[ -> keep poss that are < <val> - <num>
    #                   For those map v -> <val>-v
    #               if acc + <val>,
    #                   update range to ]<num> + <val>, +[ -> keep poss that are > <num> + <val>
    #                   For those map v -> v-<val>

    poss = {(2026, 2027)}
    for i, (op, cond) in enumerate(reversed(P2)):
        l, o, r = op
        val = None
        if o == "+":
            assert l == "acc"
            val = int(r)
        else:
            assert o == "-"
            assert r == "acc"
            val = int(l)

        if not cond:
            if o == "+":
                poss = {(l - val, r - val) for (l, r) in poss}
            else:
                assert o == "-"
                poss = {(val - (r - 1), val - l + 1) for (l, r) in poss}
        else:
            new_poss = set()
            l, cmp, r = cond
            num = int(r)
            assert l == "acc"
            if cmp == "<":
                for (l, r) in poss:
                    # [l, r[ | [num, +[
                    if num >= r:
                        # interval lower than bound
                        continue
                    if num <= l:
                        # interval already greater than bound
                        new_poss.add((l, r))
                    else:
                        assert l < num < r
                        # intersection, keep only greater than num
                        new_poss.add((num, r))

                if o == "+":
                    #  ]-, <num>[ will generate ]-, <num> + <val>[
                    # After intersect, reverse interval to v - <val>
                    new_r = num + val
                    for (l, r) in poss:
                        # [l, r[ | ]-, num]
                        if l >= new_r:
                            # interval greater than bound
                            continue
                        if r < new_r:
                            # interval already lower than bound
                            new_poss.add((l - val, r - val))
                        else:
                            assert l < new_r <= r
                            # intersection, keep only lower than num
                            new_poss.add((l - val, new_r - val))
                else:
                    # ]-, <num>[ will generate ]<val> - <num>, +[
                    # After intersect, reverse interval to <val> - v
                    new_l = val - num + 1
                    for (l, r) in poss:
                        # [l, r[ | [num, +[
                        if new_l >= r:
                            # interval lower than bound
                            continue
                        if new_l <= l:
                            # interval already greater than bound
                            new_poss.add((val - (r - 1), val - l + 1))
                        else:
                            assert l < new_l < r
                            # intersection, keep only greater than num
                            new_poss.add((val - (r - 1), val - new_l + 1))

            else:
                assert cmp == ">"
                for (l, r) in poss:
                    # [l, r[ | ]-, num]
                    if l >= num + 1:
                        # interval greater than bound
                        continue
                    if r <= num + 1:
                        # interval already lower than bound
                        new_poss.add((l, r))
                    else:
                        assert l <= num + 1 < r
                        # intersection, keep only lower than num
                        new_poss.add((l, num + 1))
                if o == "+":
                    #  ]<num>, +[ will generate ]<num> + <val>, +[
                    # After intersect, reverse interval to v - <val>
                    new_l = num + val + 1
                    for (l, r) in poss:
                        # [l, r[ | ]num, +[
                        if new_l >= r:
                            # interval lower than bound
                            continue
                        if new_l <= l:
                            # interval already greater than bound
                            new_poss.add((l - val, r - val))
                        else:
                            assert l < new_l < r
                            # intersection, keep only greater than num
                            new_poss.add((new_l - val, r - val))
                else:
                    # ]<num>, +[ will generate ]-, <val> - <num>[
                    # After intersect, reverse interval to <val> - v
                    new_r = val - num
                    for (l, r) in poss:
                        # [l, r[ | ]-, num[
                        if l >= new_r:
                            # interval greater than bound
                            continue
                        if r <= new_r:
                            # interval already lower than bound
                            new_poss.add((val - (r - 1), val - l + 1))
                        else:
                            assert l < new_r < r
                            # intersection, keep only lower than num
                            new_poss.add((val - (new_r - 1), val - l + 1))
            poss = new_poss

        # Merge intervals
        new_poss = set()
        sorted_poss = sorted(poss)
        (l1, r1) = sorted_poss[0]
        t = 1
        while t < len(sorted_poss):
            (l2, r2) = sorted_poss[t]
            t += 1
            if r1 < l2:
                # New interval after current one
                # Add current and start a new one
                new_poss.add((l1, r1))
                l1, r1 = l2, r2
                continue
            if l1 <= l2 and r2 <= r1:
                # range2 is fully contained
                # Nothing to do
                pass
            elif l1 == l2 and r1 <= r2:
                # Current is fully contained in range2
                # use just range2
                l1, r1 = l2, r2
            else:
                # Overlap on the right bound
                # Union of both ranges
                assert l1 < l2 and r1 <= r2
                l1, r1 = l1, r2
        new_poss.add((l1, r1))
        poss = new_poss
        assert all(l < r for [l, r] in poss), poss
        for [l, r] in poss:
            assert \
                day11_apply(P[len(P) - 1 - i:], l) == 2026 and \
                day11_apply(P[len(P) - 1 - i:], r - 1) == 2026, (l, r)

    assert all(l < r for [l, r] in poss), poss
    for [l, r] in poss:
        assert day11_apply(
            P, l) == 2026 and day11_apply(P, r - 1) == 2026, (l, r)

    ans = 0
    for l, r in poss:
        ans += r - l
    return ans

def day11_solve(data, part2):
    P, P2 = day11_parse(data)

    if not part2:
        return day11_apply(P, 2026)

    return day11_part2_try2(P, P2)

def day11_1(data):
    return day11_solve(data, False)

def day11_2(data):
    return day11_solve(data, True)


""" MAIN FUNCTION """

if __name__ == "__main__":
    main(sys.argv, {
        f"day{DAY}_1": lambda data: day_with_validation(globals(),
                                                        YEAR, DAY, EXPECTED_1, 1, data),
        f"day{DAY}_2": lambda data: day_with_validation(globals(),
                                                        YEAR, DAY, EXPECTED_2, 2, data),
    }, YEAR)

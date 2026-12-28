"""Independent, offline certificates for the station-65 priority audit.

Use only the bundled readings and Python's standard library. The first proof
needs A and N only. The second counts size orders for A, M, N and T. It
checks one common construction for every admitted arc, without fitting dates.
"""
import csv
from collections import Counter
from functools import cache
from itertools import accumulate, combinations, pairwise, product
from math import prod
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def rows(path):
    with (ROOT / path).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def day(s):
    digits = list(map(int, s.split(".")))
    return sum(x * y for x, y in zip(digits[::-1], [1, 20, 360, 7200, 144000]))


def fits(months, days, last_six=False):
    """Group counts allowed by an elapsed time. No limit on the short fraction."""
    for groups in range((months + 5) // 6, months // 5 + 1):
        short = 6 * groups - months
        long = groups - short
        if last_six and not long:
            continue
        extra = days - 148 * short - 177 * long
        if 0 <= extra <= long:
            yield groups


def two_records(span, a_length, period, target):
    # Precision of a mean lunation is used only to identify the integer 373.
    # From the end of A's sixth month to N's first, remove one full cycle.
    residue = round(span / 29.53059) - 1 - 223
    left = span - a_length - period
    # The start of the 65-month segment is required to be a group boundary.
    arcs = (65, 223 - residue, residue - 65)
    costs = (target, period - left, left - target)
    choices = [tuple(fits(n, t, i == 1)) for i, (n, t) in enumerate(zip(arcs, costs))]
    return arcs, costs, set(product(*choices))


def previous_diagram(stations):
    # Gaida and Tear, pp. 351-352. Their diagram is a month grouping.
    # Both sets of cumulative numbers below use our zero convention.
    chart = rows("data/priority/gaida_tear.csv")
    assert [int(r["group"]) for r in chart] == list(range(1, 17))
    copan = [int(r["copan_size"]) for r in chart]
    dresden = [int(r["table16_dresden_size"]) for r in chart]
    assert [[n for n, r in zip(copan, chart) if int(r["table15_line"]) == i]
            for i in range(1, 6)] == [[6, 5, 6, 6], [6] * 3, [6] * 4, [6, 5, 6], [6, 6]]
    c = list(accumulate(copan, initial=0))
    d = list(accumulate(dresden, initial=0))
    assert c[1:] == [int(r["copan_end_from_zero"]) for r in chart]
    assert d[1:] == [int(r["dresden_end_from_zero"]) for r in chart]
    assert d[1:] == [int(s["lunation"]) for s in stations[:16]]
    assert [(i, x, y) for i, (x, y) in enumerate(zip(c, d)) if x != y] == [(2, 11, 12)]
    anchors = {r["copan_record"]: (c[i], int(r["ordinal"]), int(r["age_days"]),
                                    int(r["length_days"]))
               for i, r in enumerate(chart) if r["copan_record"]}
    assert anchors == {"M": (0, 5, 5, 30), "N": (65, 1, 1, 30), "T": (88, 6, 11, 30)}
    prior = rows("results/five/stelae_sparse.csv")
    assert len(prior) == 44
    assert sum([int(m) for m in r["unrolled"].split()] == c for r in prior) == 1
    assert 23 in c and 12 not in c and 12 == (211 + 4 * 6) % 223
    print("Gaida and Tear: 15 of 16 endpoints agree. Only 11 versus 12 differs.")


def forward(age, period, length):
    """Check the A and N months by moving forward one group at a time."""
    # Start 65 months before N. The start of A's sixth month recurs at 138.
    # Derive the separation from the Long Count difference of 11,000 days
    # and trial ages, independently of the three-stretch day bounds.
    gap = 2 * period - (11000 + 15 - age)
    # State at a boundary = (group count, elapsed days, day of N's start).
    possible = [set() for _ in range(224)]
    possible[0].add((0, 0, 0))
    for i in range(223):
        if not possible[i]:
            continue
        for size in (5, 6):
            end = i + size
            if end > 223 or i < 65 < end:
                continue
            have_a = i <= 138 < end
            if have_a and (i, size) != (133, 6):
                continue
            allowed = (148,) if size == 5 else (177, 178)
            options = {
                (sum(w), sum(w[:5]) if have_a else 0)
                for w in product((29, 30), repeat=size)
                if sum(w) in allowed and (not have_a or w[5] == length)
                and (i != 65 or w[0] == 30)
            }
            for k, days, n_start in possible[i]:
                for duration, prefix in options:
                    if have_a and days + prefix - n_start != gap:
                        continue
                    elapsed = days + duration
                    possible[end].add((k + 1, elapsed, elapsed if end == 65 else n_start))
    return {(k, n) for k, d, n in possible[223] if d == period}


def check_pair(A, N, period, target):
    assert (A[1], N[1], N[2]) == (6, 1, 30)
    span = N[0] - A[0]
    assert (span, A[2], round(span / 29.53059)) == (11014, 29, 373)
    args = (span, A[2], period)
    arcs, costs, counts = two_records(*args, target)
    assert (arcs, costs, counts) == ((65, 74, 84), (1919, 2187, 2480), {(11, 13, 14)})
    # Cover even impossible day counts in the full 29/30-day range.
    attainable = {}
    for t in range(65 * 29, 65 * 30 + 1):
        for g in two_records(*args, t)[2]:
            attainable.setdefault(sum(g), set()).add(t)
    assert attainable == {38: {1918, 1919, 1920, 1921}, 39: {1918, 1921}}
    # N age zero adds one day to the A-N interval. This is a trial reading.
    changed = two_records(span + 1, A[2], period, target)[2]
    assert (11, 13, 15) in changed
    assert (11, 13, 15) in two_records(span, A[2], 6585, target)[2]
    assert (11, 14, 14) in two_records(span, 30, period, target)[2]
    assert forward(1, period, A[2]) == {(k, d) for k in attainable for d in attainable[k]}
    for variant in ((0, 6586, 29), (1, 6585, 29), (1, 6586, 30)):
        assert (39, target) in forward(*variant)
    print("A and N only: 1,919 requires 11 + 13 + 14 = 38 groups.")
    print("With 39 groups the only possible totals are 1,918 and 1,921.")


def words(n, k, first_ordinal):
    """Every k-group order of n moons with the specified opening ordinal."""
    for indices in combinations(range(k), 6 * k - n):
        seq = tuple(5 if i in indices else 6 for i in range(k))
        if seq[0] >= first_ordinal:
            yield seq


def runs(seq, start):
    boundaries = set(accumulate(seq, initial=start))
    stop = start + sum(seq)
    for b in (76, 211):
        for j in range(-1, 6):
            m = (b + 6 * j) % 223
            if start <= m < stop and (m in boundaries) != (0 <= j < 5):
                return False
    return True


@cache
def month_word(size, total, prefix=0, ordinal=0, length=0):
    """Construct a witness or fail, with no assumption of strict alternation."""
    for w in product((29, 30), repeat=size):
        if sum(w) != total:
            continue
        if not ordinal or (w[ordinal-1] == length and sum(w[:ordinal-1]) == prefix):
            return w
    raise AssertionError((size, total, prefix, ordinal, length))


def witness(seq, i, record, n_groups):
    # Choose the same four arc totals for every ordering with this group count.
    # The first extra day, if present, goes on a later six in M-to-N.
    short = n_groups == 38
    extra = ((1, 0, 1, 3) if short else (0, 0, 1, 1))[i]
    indices = [j for j, size in enumerate(seq) if size == 6]
    chosen = set((indices[::-1] if i == 0 else indices)[:extra])
    p = ((118 if short else 117), 0, 148, 149)[i]
    d = 0
    for j, size in enumerate(seq):
        total = 148 if size == 5 else 177 + (j in chosen)
        args = (p, record[1], record[2]) if j == 0 else ()
        w = month_word(size, total, *args)
        d += sum(w)
    return d, p


def count_four(records, period, target):
    M, N, T, A = records
    marks = [round((d - M[0]) / 29.53059) + M[1] - c for d, c, _ in records]
    assert marks == [0, 65, 88, -313]
    cuts = [m % 223 for m in marks] + [223]
    intervals = [y - x for x, y in pairwise(cuts)]
    assert intervals == [65, 23, 45, 90]
    # From the dated fifth month at M to the first month at N.
    before = {size: {sum(w[:4]) for w in product((29, 30), repeat=size)
                     if w[4] == M[2] and sum(w) in ((148,) if size == 5 else (177, 178))}
              for size in (5, 6)}
    assert before == {5: {118}, 6: {117, 118, 119}}
    offset = N[0] - M[0]
    assert offset == 1801
    counts = Counter()
    possibilities = [range((n + 5) // 6, n // 5 + 1) for n in intervals]
    for sizes in product(*possibilities):
        k = sum(sizes)
        short = 6 * k - 223
        if short * 148 + (k - short) * 177 > period:
            continue
        lists = [list(words(n, g, r[1])) for n, g, r in zip(intervals, sizes, records)]
        if not all(lists):
            continue
        counts[k, "position"] += prod(map(len, lists))
        # By the separate A-N result and M's possible prefixes the only
        # reachable day at 39 is 1,918, requiring a six at M and 11 to N.
        if k == 39:
            assert set(t for t in (1918, 1921) if any(t - offset in p for p in before.values())) == {1918}
            if sizes[0] not in fits(65, 1918):
                continue
            lists[0] = [s for s in lists[0] if 1918 - offset in before[s[0]]]
        else:
            assert k == 38
        # Verify every separate arc. Equal (duration, prefix) in each list
        # permits concatenation in any combination without double counting.
        spans, prefixes = [], []
        for i, seqs in enumerate(lists):
            (pair,) = {witness(s, i, records[i], k) for s in seqs}
            spans.append(pair[0])
            prefixes.append(pair[1])
        assert sum(spans) == period and spans[0] == (target if k == 38 else 1918)
        for r, mark, start, p in zip(records, marks, accumulate(spans, initial=0), prefixes):
            assert mark // 223 * period + start + p - prefixes[0] == r[0] - M[0]
        counts[k, "dated"] += prod(map(len, lists))
        counts[k, "runs"] += prod(sum(runs(s, b) for s in seqs) for seqs, b in zip(lists, cuts))
    for k, expected in [(38, (1540, 1540, 0)), (39, (7818580, 7007000, 7920))]:
        got = tuple(counts[k, key] for key in ("position", "dated", "runs"))
        assert got == expected
        print(f"{k} groups: {got[0]:,} positional, {got[1]:,} dated, {got[2]:,} with both runs.")
    return counts


def check_age_zero(records, period, target):
    """Verify an explicit counterexample to an age-independent exclusion."""
    r, = (r for r in rows("results/correction/witnesses.csv")
          if r["case"] == "age_N0" and r["target"] == "65")
    sizes, totals, months = (list(map(int, r[key].split()))
                             for key in ("group_sizes", "group_days", "example_29_30"))
    starts = list(accumulate(sizes, initial=0))
    assert len(sizes) == 39 and starts[-1] == len(months) == 223
    assert set(months) == {29, 30} and sum(months) == period
    assert set(sizes) == {5, 6} and runs(sizes, 0)
    for size, total, (a, b) in zip(sizes, totals, pairwise(starts), strict=True):
        assert sum(months[a:b]) == total
        assert total in ((148,) if size == 5 else (177, 178))
    for j, (mark, (d, c, length)) in enumerate(zip((0, 65, 88, -313), records, strict=True)):
        q, a = divmod(mark, 223)
        assert a in starts and sizes[starts.index(a)] >= c
        m = a + c - 1
        assert months[m] == length
        # Holding N's Long Count fixed while reducing its trial age to zero
        # puts the start of its month one day later.
        assert q * period + sum(months[:m]) - sum(months[:4]) == d - records[0][0] + (j == 1)
    assert sum(months[:65]) == target
    print("N age zero: verified a 223-month witness reaching day 1,919 with both runs.")


def main():
    if not __debug__:
        raise SystemExit("Run with assertions enabled.")
    stelae = {r["id"]: r for r in rows("data/monuments/stelae.csv")}
    a = next(r for r in rows("data/monuments/neighbors.csv") if r["id"] == "A")
    A = (day(a["lc"]) - int(a["age_trial"]), int(a["c_trial"]), int(a["A_days"]))
    M, N, T = [(day(r["lc"]) - int(r["age_test"]), int(r["coefficient"]), int(r["length"]))
               for r in (stelae["M"], stelae["N"], stelae["T"])]
    stations = rows("data/stations.csv")
    period = int(stations[37]["days_fig1"])
    s = next(r for r in rows("data/roles/registers.csv") if r["column"] == "11")
    target = day(s["upper"])
    assert (stations[10]["lunation"], stations[37]["lunation"], period, target) == (
        "65", "223", 6586, 1919)
    assert int(stelae["N"]["age_test"]) == 1
    previous_diagram(stations)
    check_pair(A, N, period, target)
    counts = count_four((M, N, T, A), period, target)
    check_age_zero((M, N, T, A), period, target)
    # Cross-check against the pre-existing output files only after deriving the counts.
    for k in (38, 39):
        for which in ("none", "76_211"):
            r, = (r for r in rows("results/five/period_free.csv")
                  if (int(r["days"]), int(r["groups"]), r["require_fives"], r["require23"])
                  == (period, k, which, "0"))
            if which == "none":
                assert int(r["ordinals"]) == counts[k, "position"]
            assert int(r["dated"]) == counts[k, "dated" if which == "none" else "runs"]
    control = {r["target"]: int(r["fit"]) for r in rows("results/correction/orders_38.csv")
               if int(r["period_days"]) == period}
    assert control["65"] == counts[38, "dated"] and control["fig_to_100"] == 20
    age = {(r["case"], r["target"]): int(r["orders"])
           for r in rows("results/correction/sensitivity.csv")}
    assert age["base", "65"] == 0 and age["age_N0", "65"] == counts[39, "runs"]
    assert age["age_N0", "fig_to_100"] == 0
    assert all(int(r["dated"]) == 0 for r in rows("results/five/period_free.csv")
               if r["days"] == "6585" and r["groups"] == "39")
    print("Existing counts and counterexamples agree. Literature priority is a separate judgment.")


if __name__ == "__main__":
    main()

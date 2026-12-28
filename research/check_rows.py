"""Supplementary read-only tests for the four partial labels and the D54 exceptions.

Run after the numerical rebuild or on the bundled results. The printed-column
exceptions come from Guthe (1921), Table I and pp. 8–9. See CAPACITY.md.
"""
from collections import Counter
from csv import DictReader
from itertools import product

from check_d53 import DATA, NAMES, read

S = 100000
P = 260 * S
WIDTH = 2355000
G = {int(r['column']): r for r in read('evidence/guthe_1921.csv')}
T = {int(r['lunation']): r for r in read('stations.csv')}
COL = {m: int(r['column']) for m, r in T.items()}
EARLY = {17, 23, 111, 152, 158, 246, 287, 293, 381}
LATE = {65, 71, 200, 206, 335}


def compatible(c, day):
    row = G[c]
    a, b = row['coefficient_raw'], row['sign_raw'].replace('Enzab', 'Eznab')
    return ((not a.isdigit() or int(a) == day % 13 + 1)
            and (b not in NAMES or b == NAMES[day % 20]))


def single(seq):
    answer, = seq
    return answer


def pair(c, step):
    x = single(t for t in range(260) if compatible(c, t) and compatible(c + 1, t + step))
    return x, (x + step) % 260


def name(t):
    return f'{t % 13 + 1} {NAMES[t % 20]}'


def solve_names():
    # Fit all 69 first labels without any upper or lower numbers, epoch or eclipse.
    options = {c: [t for t in range(260) if compatible(c, t)] for c in G}
    known = {c: x[0] for c, x in options.items() if len(x) == 1}
    gaps = Counter((known[c + 1] - x) % 260 for c, x in known.items() if c + 1 in known)
    assert gaps == {177: 46, 148: 8, 178: 6, 47: 2}
    steps = {k for k, n in gaps.items() if n > 2}
    assert [i for i in known if i + 1 in known and (known[i+1] - known[i]) % 260 == 47] == [10, 11]

    def paths(edit=None, allowed=steps, keep_number=False):
        queue = [()]
        for c in range(1, 70):
            values = options[c]
            if c == edit:
                values = [t for t in range(260)
                          if not keep_number or t % 13 + 1 == int(G[c]['coefficient_raw'])]
            queue = [p + (t,) for p in queue for t in values
                     if not p or (t - p[-1]) % 260 in allowed]
        return queue

    assert not paths()
    solutions = [(c, path) for c in G for path in paths(c)]
    column, path = single(solutions)
    assert column == 11
    assert [name(path[c-1]) for c in (6, 7, 11, 18, 19)] == [
        '4 Ahau', '13 Eznab', '6 Cimi', '8 Caban', '13 Chicchan']
    assert paths(11, steps | {147}) == [path]
    wide = {k + off for k in steps for off in (-1, 0, 1)}
    assert {name(p[10]) for p in paths(11, wide)} == {'5 Chicchan', '6 Cimi', '7 Manik'}
    assert paths(11, wide, True) == [path]
    raw = single(paths(allowed=steps | {47}))
    assert name(raw[10]) == '6 Cib' and raw[:10] + raw[11:] == path[:10] + path[11:]
    print('62 unambiguous gaps:', sorted(gaps.items()))
    print('Single permissible edit across 69 columns: column 11,', name(path[10]))
    print('Admitting 47 as an extra gap permits the complete unedited sequence.')
    return {m: path[c - 1] for m, c in COL.items()}


def check_pairs():
    v = {}
    for m, c in COL.items():
        options = [t for t in range(260) if compatible(c, t)]
        if len(options) == 1:
            v[m] = options[0]
    assert T.keys() - v.keys() == {35, 41, 106, 111}
    for c, a, b, prev, after in [(18, 106, 111, 100, 117), (6, 35, 41, 29, 47)]:
        lo = int(G[c + 1]['lower_raw'])
        hi = int(G[c + 1]['upper_raw']) - int(G[c]['upper_raw'])
        outer = ((v[prev] + int(G[c]['lower_raw'])) % 260,
                 (v[after] - int(G[c + 2]['lower_raw'])) % 260)
        assert pair(c, hi) == outer
        if c == 18:
            assert lo == hi == 148
        else:
            assert (lo, hi) == (177, 178) and pair(c, lo) != outer
        v[a], v[b] = outer
        for step in sorted({lo, hi}):
            x, y = pair(c, step)
            print(f'{a} and {b} · {step} days · {name(x)} to {name(y)} · agrees with flanks: {(x,y)==outer}')
    return v


def rows(v, repair65, repair287):
    days = {m: [d, d + 1, d + 2] for m, d in v.items()}
    if repair65:
        x = (v[59] + int(G[11]['lower_raw'])) % 260
        assert x == (v[71] - int(G[12]['lower_raw'])) % 260
        days[65] = [x, x + 1, x + 2]
    if not repair287:
        days[287][2] = single(t for t in range(260) if name(t) == '11 Kan')
    assert list(map(name, days[65])) == (['6 Cimi', '7 Manik', '8 Lamat'] if repair65
                                        else ['6 Cib', '7 Caban', '8 Eznab'])
    return days


def check_triplets(v):
    assert all((x - y) % 260 == 130 for x, y in zip(rows(v, True, False)[65], rows(v, False, False)[65]))
    for repair65, repair287, step in product((False, True), (False, True), (17330906, 17331000)):
        days = rows(v, repair65, repair287)
        def span(a, b):
            d = (COL[b] - COL[a]) * step
            return min(abs(((y - x) * S - d + P // 2) % P - P // 2)
                       for x, y in product(days[a], days[b]))
        gaps = {(a, b): span(a, b) for a, b in product(EARLY, LATE)}
        assert len(gaps) == 45 and min(gaps.values()) > WIDTH
        if step == 17330906:
            assert gaps[23, 65] == (2483658 if repair65 else 10116342)
            assert min(gaps.values()) == (2394496 if repair65 else 2472820)
        print(f'Edit 65: {repair65}, edit 287: {repair287}, spacing {step/S:.5f} · '
              f'closest {min(gaps.values())/S:.5f} · 23 and 65 {gaps[23,65]/S:.5f}')


def largest(v, step):
    z = {m: (t * S - COL[m] * step) % P for m, t in v.items()}
    arcs = {frozenset(m for m, x in z.items() if (x - a) % P <= WIDTH) for a in z.values()}
    best = max(map(len, arcs))
    return {s for s in arcs if len(s) == best}


def check_forecasts(v):
    ref = {m for m in T if T[m]['class_fig1'] == 'I'}
    with (DATA.parent / 'results/roles/capacity_forecasts.csv').open() as f:
        table = {}
        for w in DictReader(f):
            if (w['reading'], w['spacing'], w['width']) != ('bridge', '173.30906', '23.55'):
                continue
            s = frozenset((ref - set(map(int, w['removed'].split()))) | set(map(int, w['added'].split())))
            table[s, w['anchor']] = tuple((int(w['hits' + k]), int(w['warnings' + k]))
                                            for k in ('223', '358', '405'))
    for repair65, step in product((False, True), (17330906, 17331000)):
        names = dict(v)
        names[65] = rows(v, repair65, True)[65][0]
        names[35], names[41] = pair(6, 178)
        high = largest(names, step)
        names[35], names[41] = pair(6, 177)
        low = largest(names, step)
        assert len(high) == len(low) == 3 and ref in high
        assert {len(s) for s in high} == {55} and {len(s) for s in low} == {53}
        assert low == {s - {35, 41} for s in high}
        for s in high:
            assert {258, 264, 393, 399} <= s
            for y in ('1083', '1116'):
                upper, lower = table[s, y], table[s - {35, 41}, y]
                assert upper[:2] == lower[:2]
                assert tuple(i - j for i, j in zip(upper[2], lower[2])) == (4, 22)
                for forecast in (upper, lower):
                    (h, n) = forecast[1]
                    assert all(h > a and h*b > a*n for a, b in (forecast[0], forecast[2]))
        if not repair65 and step == 17330906:
            for s in sorted(high, key=lambda s: len(s - ref)):
                for y in ('1083', '1116'):
                    print(y, sorted(s - ref), '55:', table[s, y], '53:', table[s - {35, 41}, y])
    for k, m in product((223, 358), (35, 41)):
        difference = int(T[k + m]['days_fig1']) - int(T[k]['days_fig1']) - int(T[m]['days_fig1'])
        assert difference == (0 if m == 35 else -1)
    print('Both 53- and 55-position maxima preserve the fixed 358 lead. See CAPACITY.md.')


if __name__ == '__main__':
    values = check_pairs()
    recovered = solve_names()
    assert recovered == {m: days[0] for m, days in rows(values, True, False).items()}
    check_triplets(values)
    check_forecasts(values)

"""Offline tests for STELA_N.md. Run with python3 -B check_stela_n.py."""
from collections import defaultdict
from itertools import pairwise

import independent_sky as sky
import orders
import pilot
from adjust_budget import (AGES, C, DATE, LENS, PRIMARY, as_months, matches,
                           ordinary_words, solve, times)
from adjust_data import FIG, RAW, SIZES, lc, load, lunations
from check_priority import fits, rows
from crescent_evidence import CRES, LongTrack, lunar_clocks
from prepare_copan import SITE
from prepare_restarts import jdn
from role_copan import julian


def calendar():
    # Differences between dates remove any common correlation or age origin.
    _, n, t, a = DATE
    assert (C[1:], LENS[1:], AGES[2:]) == ((1, 6, 6), (30, 30, 29), (11, 15))
    assert t - n == 837 and RAW[15] - RAW[10] == 857
    assert [t - n - AGES[2] + age + LENS[2] for age in (0, 1)] == [856, 857]
    print("N start to Temple 11 month end: 856 or 857 days. Dresden requires 857.")

    # No N or M reading in the following two tests.
    gap = (t - AGES[2] + LENS[2]) - (a - AGES[3] + LENS[3])
    assert (gap, lunations(gap)) == (11842, 401)
    middle = 2 * FIG[37] - gap
    assert (middle, 2 * 223 - lunations(gap)) == (1330, 45)
    arcs = [(94, RAW[15]), (45, middle), (84, FIG[37] - RAW[15] - middle)]
    assert [tuple(fits(m, d)) for m, d in arcs] == [(16,), (8,), (14,)]
    assert not list(fits(45, 2 * RAW[37] - gap))
    print("Stela A and Temple 11, 6,586 days: 16 + 8 + 14 = 38. At 6,585 no fit.")

    # Use only the three cumulative day totals, never the intervening columns.
    assert (RAW[10], RAW[15], RAW[35], RAW[37]) == (1919, 2776, 6230, 6585)
    assert (FIG[15], FIG[35], FIG[37]) == (2776, 6231, 6586)
    for source in (RAW, FIG):
        marks = [0, source[15], source[35], source[37]]
        assert [lunations(x) for x in marks] == [0, 94, 211, 223]
        counts = [tuple(fits(lunations(y - x), y - x)) for x, y in pairwise(marks)]
        assert counts == [(16,), (20,), (2,)]
        print(f"Dresden alone {marks}: 16 + 20 + 2 = 38.")
    assert 21 in fits(117, 6232 - 2776) and 2 in fits(12, 6586 - 6232)

    # Construct a positive control at 38 and inspect the two existing 39 examples.
    layout = next(w for w in ordinary_words() if sum(w, ())[:17] == tuple(SIZES[:17]))
    sol = next(s for s in solve(layout) if matches(times(layout, s[0]), PRIMARY | {211: 6231}))
    _, months = as_months(layout, sol)
    assert len(sol[0]) == 38 and sum(months) == 6586
    for label, target, expected in [('age_N0', '23_65', [1919, 2775, 6232, 6586]),
                                   ('two_ages_2_0_10_15', 'fig_to_100', [1919, 2776, 6232, 6586])]:
        w, = (w for w in rows('results/correction/witnesses.csv')
              if (w['case'], w['target']) == (label, target))
        assert len(w['group_sizes'].split()) == 39
        months = list(map(int, w['example_29_30'].split()))
        assert [sum(months[:i]) for i in (65, 94, 211, 223)] == expected
    print("Confirmed a 38-group fit and the limits of two 39-group alternatives.")


def crescents():
    sky.SITES.update(Copan=SITE, Quirigua=(15 + 16/60 + 14.124/3600, -89 - 2/60 - 24.9/3600))
    tracks = defaultdict(dict)
    for k, h, jd, *v in pilot.rows('monuments/stela_n_de441.csv'):
        assert float(jd) == sky.center(int(k)) + int(h)/24
        tracks[int(k)][int(h)] = tuple(map(float, v))
    phases = {int(k): (d, time) for k, d, time in pilot.rows('restarts/new_moons.csv')}
    q = lc('9.17.14.16.18')
    g = next(r for r in load('correction/teeple') if r['no'] == '106')
    assert (int(g['age']), lc(g['long_count']) - q) == (23, 22)
    # NASA annual phase-table delta T in minutes, then expected elapsed ages.
    m, n, t, a = DATE
    test = [('Copan', a, -15695, 59, (17, 17)), ('Copan', m, -15383, 55, (3, 3)),
            ('Copan', n, -15322, 55, (1, 1)), ('Copan', t, -15294, 54, (11, 12)),
            ('Quirigua', n, -15322, 55, (1, 1)), ('Quirigua', q, -15018, 51, (2, 2))]
    evenings = {}
    for site, date, k, minutes, expected in test:
        d, time = phases[k]
        hh, mm = map(int, time.split(':'))
        tt = jdn(d) - .5 + (hh*60 + mm + minutes)/1440
        tr = LongTrack(k, tracks[k])
        for shift in (0, -300, 300):
            obs = sky.Observer(tr, site, orders.delta(d) + shift)
            detail = []
            found = lunar_clocks(obs, (tt - tr.t0)*24, detail)
            assert tuple(date + 584285 - found[c] for c in CRES) == expected * 2
            if not shift:
                evenings[site, date] = (found[CRES[0]], found[CRES[1]])
                print(site, julian(date + 584285), "first A / A+B:",
                      julian(found[CRES[0]]), julian(found[CRES[1]]))
                if date == n:
                    for w in detail:
                        if w[0] == 'evening':
                            print(f"  {julian(w[1])}  Yallop {w[7]:.3f}  Odeh {w[8]:.2f}  lag {w[6]:.1f} min")
    assert q - n == 8978
    assert evenings['Quirigua', q][0] - evenings['Quirigua', n][0] == 8977
    assert [v - evenings['Copan', n][0] for v in evenings['Copan', t]] == [827, 826]


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit("Run with assertions enabled.")
    calendar()
    crescents()

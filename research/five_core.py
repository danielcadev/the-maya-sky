"""Shared definitions for the five-warning study. No network activity."""
import csv
from collections import defaultdict
from functools import lru_cache
from pathlib import Path

from role_evidence import (BOUND, COL, DAY, FIG, FULL, MONTH, NODE, SCALE, SELECT,
                           SLOTS, PRIMARY, r, sky, solar, text)
from role_bands import CYCLE, names, phases
from role_design import runs
from calendar_evidence import ordinal, sign_name
from phase_evidence import active, forecast, origins, GRACE

ROOT = Path(__file__).resolve().parent
OUT, DATA = ROOT / 'results/five', ROOT / 'data/five'
WIDTH = BOUND*2
BASE = ordinal(11, 'Manik')
TAGS = ('base55', 'band5', 'band6', 'upper3')
GROUPS = tuple(tuple(g) for g in runs(FULL))
YEARS = (1083, 1116)
FIXED = ('223', '358', '405')
RULES = FIXED + tuple(r.MIX)
TICKS = (NODE, 17331000)
COVER = (2355000, 2455000, 2555000)
ADD = {'base55': {18,205}, 'band5': {70,205}, 'band6': {70,205}, 'upper3': {70,205}}


def save(name, head, rows):
    OUT.mkdir(exist_ok=True, parents=True)
    fields = head.split() if isinstance(head, str) else head
    with (OUT/(name+'.csv')).open('w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(fields)
        for row in rows:
            assert len(row) == len(fields), (name, len(fields), len(row), row[:15])
            writer.writerow(row)


def rows(name, folder=OUT):
    with (folder/(name+'.csv')).open(encoding='utf-8') as f:
        return list(csv.DictReader(f))


def signature(s):
    return text(sorted(s))


def wraparound(n, period):
    return (n-1) % period+1


def centered(v, period):
    return (v + period//2) % period - period//2


def positions(mode='edited', step=NODE):
    return {m: centered(v-BASE*SCALE, CYCLE) for m, v in phases(mode,step).items()}


def forms():
    return {**{tag: set(SELECT[tag]) for tag in TAGS[:-1]},
            'upper3': (FIG-{106,241,376})|{23,158,293}}


def cycle_runs(selection, period, gap=6):
    """Report maximal runs on a circle. A run may cross a restart."""
    s = {wraparound(m, period) for m in selection}
    groups = []
    for m in sorted(s):
        if wraparound(m-gap,period) in s:
            continue
        g = []
        while wraparound(m,period) in s:
            g.append(m)
            m += gap
        groups.append(tuple(g))
    assert sum(map(len,groups)) == len(s)
    return groups


def actual_runs(s, lo, hi):
    """Interior runs only. Neither neighbor may be censored."""
    for k in sorted(s):
        if k-6 < lo or k-6 in s:
            continue
        j = k
        while j+6 in s:
            j += 6
        if j+6 <= hi:
            yield tuple(range(k,j+1,6))


def issued(s, rule, policy, anchor, lo, hi):
    """Distinct warned lunations in an already repeating schedule."""
    period = sum(r.RULES[rule])
    return {k for u in forecast(rule,s,policy)
            for k in range(lo+(u+anchor-lo)%period, hi+1,period)}


def issuers(k, a, rule, policy, s):
    return sorted(m for m,g in active(k,a,rule) if m<=g+GRACE[policy] and m in s)


@lru_cache(None)
def lunar():
    z = defaultdict(set)
    for w in rows('transfer_lunar_sky', ROOT/'results/roles'):
        k = int(w['k'])
        if max(float(w[q]) for q in ('start','early','greatest','late','end')) > 0:
            z[w['site']].add(k)
    z['north'] = set.union(*(z[s] for s in sky.NORTH))
    cat = rows('lunar', ROOT/'data/roles')
    z['world'] = {int(w['k']) for w in cat if w['type'][0] in 'PT'}
    z['all'] = {int(w['k']) for w in cat}
    return dict(z)


@lru_cache(None)
def measures():
    targets = {f'solar_{s}': solar()[s] for s in ('north','area25','area50','world',*sky.NORTH)}
    targets.update({f'lunar_{s}': u for s,u in lunar().items()})
    sweep = rows('sweep_events', ROOT/'results/roles')
    for label,cut in [('region', 0.), ('region25', .25)]:
        targets[label] = {int(w['k']) for w in sweep if float(w['threshold'])==cut and w['status']=='yes'}
    return targets


def scores(alerts, sample):
    hits = len(alerts & sample)
    n = len(alerts)
    return (len(sample), hits, n, len(sample)-hits, n-hits, round(100*hits/n,6) if n else '')


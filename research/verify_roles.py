"""Independent checks. The forecast audit counts unissued months by subset sums."""
from collections import Counter, defaultdict
from itertools import combinations, product
from pathlib import Path
from math import comb
import hashlib
from role_evidence import (C, COL, DATA, FIG, FULL, INDEX, LIMIT, OUT, PRIMARY, SELECT,
                           SLOTS, decode, p, r, sky, targets)
from role_models import MODELS, PRIORITY
from role_joint import TARGETS
from phase_evidence import K790, forecast


def digest():
    for name in ('role_protocol', 'role_inputs'):
        for line in (p.ROOT / (name + '.sha256')).read_text().splitlines():
            expected, path = line.split()
            assert hashlib.sha256((p.ROOT/path).read_bytes()).hexdigest()==expected, path


def support_histogram(year, model, goal):
    """Start with all 69. Partition months by every possible issuer, then count the misses."""
    lo, hi = r.window(r.MAIN)
    eligible = defaultdict(set)
    for k, _, _, column in r.issue(r.STARTS[year], model, 'all', 'retain', lo, hi):
        eligible[k].add(SLOTS[column-1])
    skipped, missed = [0]*LIMIT, [0]*LIMIT
    for k in range(lo, hi+1):
        ports = eligible[k]
        if ports & FIG:
            continue
        code = sum(INDEX[m] for m in ports)
        skipped[code] += 1
        missed[code] += int(k in goal)
    for bit in INDEX.values():
        for i in range(LIMIT):
            if i & bit:
                skipped[i] += skipped[i-bit]
                missed[i] += missed[i-bit]
    return [(len(goal)-missed[i], hi-lo+1-skipped[i]) for i in reversed(range(LIMIT))]


def forecast_checks():
    # Construct the four-site target from the raw rows, outside the scoring code.
    lo, hi = r.window(r.MAIN)
    goal = {int(v['k']) for v in sky.rows('sky') if v['site'] in sky.NORTH
            and v['curve']=='S5' and v['horizon']=='3' and v['overlap']=='1' and lo<=int(v['k'])<=hi}
    assert len(goal) == 127
    raw = sky.rows('all_masks', OUT)
    assert len(raw)==2*LIMIT
    for year in PRIORITY:
        subset = [q for q in raw if int(q['anchor'])==year]
        assert [int(w['mask']) for w in subset] == list(range(LIMIT))
        counts = {}
        for model in MODELS:
            counts[model] = support_histogram(year, model, goal)
            assert counts[model] == [(int(w['hits_'+model]), int(w['alerts_'+model])) for w in subset]
        for j in ('405','223'):
            assert all(a>c and a*d>c*b for (a,b),(c,d) in zip(counts['358'], counts[j]))
        assert counts['358'][0][0] > max(w[0] for w in counts['223'])
        assert max(w[0] for w in counts['405'])==97
    assert [int(row['mask']) for row in raw if int(row['added'])==0] == [0,0]
    print(2*LIMIT*len(MODELS),'forecast pairs of hit and warning counts verified by independent subset sums.')


def minimal(paths):
    seen = []
    for t in sorted(paths, key=lambda v:(v.bit_count(),v)):
        if not any(prev & t == prev for prev in seen):
            seen.append(t)
    return set(seen)


def flexible(anchor):
    """Forward dynamic program, even for fixed anchors. Keep just the live predecessor."""
    lo = TARGETS[0]-405
    end = max(TARGETS[-1], anchor or TARGETS[-1])
    states = defaultdict(set)
    for start in range(lo, TARGETS[0]):
        states[start, 0].add(0)
    result = set()
    for start in range(lo, end):
        for prior in (0,223,358):
            if (start,prior) not in states:
                continue
            for length in (223,358):
                nxt = start+length
                if anchor and start < anchor < nxt:
                    continue
                current = minimal(states[start,prior])
                for k in TARGETS:
                    if not start < k <= nxt:
                        continue
                    available = {k-start, k-start+prior} & FULL
                    current = minimal({mask | INDEX.get(m,0) for mask in current for m in available})
                if nxt >= end:
                    result.update(current)
                else:
                    states[nxt,length].update(current)
    return minimal(result)


def periodic(model, anchor):
    length = sum(r.RULES[model])
    options = defaultdict(set)
    for m in SLOTS:
        for residue in forecast(model, {m}, 'retain'):
            options[residue].add(INDEX.get(m,0))
    accepted = set()
    for a in ((anchor,) if anchor else range(length)):
        masks = {0}
        for k in TARGETS:
            masks = {n | bit for n in masks for bit in options[(k-a)%length]}
        accepted.update(masks)
    return minimal(accepted)


def joint_checks():
    data = defaultdict(set)
    for w in sky.rows('joint_witnesses', OUT):
        path = list(map(int,w['origins_k'].split()))
        required = FIG | decode(int(w['mask']))
        for k in TARGETS:
            assert any(k-x in required for x in path)
        data[w['origin'],w['model']].add(int(w['mask']))
    for w in sky.rows('joint', OUT):
        year, model = w['origin'], w['model']
        anchor = None if year=='free' else r.STARTS[int(year)]
        want = flexible(anchor) if model=='any_order' else periodic('M5' if model=='mixed' else model,anchor)
        assert data[year,model]==want,(year, model, want)
        assert len(want)==int(w['minimal_sets'])
    print('All 41 joint feasibility tests agree with independent residue or dynamic calculations.')


def sources_and_sky():
    data = sky.rows('register',OUT)
    assert len(data)==69 and sum(x['fig1_class']=='C' for x in data)==14
    assert data[3]['from_following']==data[3]['from_previous']=='679'
    assert data[3]['guthe_raw_upper']=='674' and data[3]['fig1_first']=='1 Cimi'
    assert {int(w['month']) for w in data if w['fig1_class']=='C' and w['linear88']}=={23,111,158,246,293,381}
    assert Counter(int(w['difference']) for w in sky.rows('parallel_tables',OUT))=={2598:17,2599:27,2600:1}
    assert len({int(w['k']) for w in sky.rows('lunar',DATA)})==3880
    seq = [w for w in sky.rows('successor_sky', OUT) if int(w['month']) in C]
    assert len(seq)==168
    distinct = {int(w['k']) for w in seq}
    assert len(distinct)==103 and len(distinct & r.ECLIPSES.keys())==83
    cases = {w['eclipse_tt'] for w in sky.rows('regional',OUT)
             if 'initial_three' in w['groups'].split() and w['rectangle']=='yes'}
    assert cases=={'1048-09-10','1194-04-22'}
    assert len({int(w['k']) for w in seq if w['month']=='23'})==8
    assert {w['eclipse_tt'] for w in seq if w['any_setting']=='1'} == cases
    direct = sky.rows('check_grid',OUT)
    bessel = sky.rows('sweep_events',OUT)
    assert len(direct)==822 and len(bessel)==4*len(direct)
    assert all(w['status'] in ('yes','no') for w in bessel)
    for threshold,n in ((0,161),(.21,109),(.25,101),(.5,78)):
        events = {int(w['k']) for w in bessel if float(w['threshold'])==threshold and w['status']=='yes'}
        matches = {int(w['k']) for w in direct if float(w['largest_area'])>threshold}
        assert len(events)==n and events==matches
        if threshold==.25:
            for model in ('358',*r.MIX):
                allowed = forecast(model, FIG,'retain')
                for origin in PRIORITY:
                    assert all((k-r.STARTS[origin])%sum(r.RULES[model]) in allowed for k in events)
    failure = [w['eclipse_tt'] for w in sky.rows('check_witnesses',OUT) if w['over_threshold']=='0']
    assert failure==['1170-08-13','1292-07-15']
    print('Calendar, solar opportunities, independent JPL grid and negative cases checked.')


def check_calendar():
    from prepare_restarts import jdn
    from calendar_evidence import NAMES
    profiles = {int(w['month']):w for w in sky.rows('station_index',OUT)}
    assert set(profiles)==set(C)
    assert sum(int(w['initial_distinct']) for w in profiles.values())==112
    assert {m:w['initial_north_tt'] for m,w in profiles.items() if w['initial_north_tt']}=={
        65:'1048-09-10',158:'1194-04-22'}
    base = jdn(r.ECLIPSES[K790])
    assert base==2009802
    dates=sky.rows('day_signs',OUT)
    zeros=defaultdict(set)
    for w in dates:
        d=int(w['local_jdn'])-base
        c=(5-1+d)%13+1
        name=NAMES[(NAMES.index('Cib')+d)%20]
        assert w['projected_790']==str(c)+' '+name
        for field, label, correction in (('raw_error','raw_first',0),('edited_error','edited_first',0),
                ('edited_error_584285','edited_first',1),('edited_error_584283','edited_first',3)):
            if not w[label]:
                assert w[field]==''
                continue
            n,s=w[label].split()
            ok=any((c+correction-j-int(n))%13==0 and
                   (NAMES.index(name)+correction-j-NAMES.index(s))%20==0 for j in range(3))
            assert (w[field]=='0')==ok
            if ok:
                zeros[int(w['month']),field].add(w['k'])
    assert [len(zeros[23,k]) for k in ('raw_error','edited_error_584285','edited_error_584283')]==[0,4,6]
    assert len(zeros[65,'raw_error'])==0 and len(zeros[65,'edited_error'])==1
    print('Independent modulo-13 and modulo-20 day checks passed.')


def check_bands():
    from role_bands import phases, NODE, CYCLE, BOUND
    import role_pairs
    # Generate all distinct feasible 55-sets by intersecting pair constraints.
    # An arc shorter than one third of the circumference is equivalent here
    # to all pairs being within its length. Unknown labels impose no edge.
    values = phases('bridge',NODE)
    edges = {x:{y for y in FULL if x not in values or y not in values or
                abs((values[x]-values[y]+CYCLE//2)%CYCLE-CYCLE//2)<=2*BOUND} for x in FULL}
    solutions = set()
    def extend(remaining, chosen):
        if len(chosen)==55:
            solutions.add(frozenset(chosen))
            return
        while len(remaining)>=55-len(chosen):
            v=min(remaining)
            remaining.remove(v)
            extend(remaining & edges[v],chosen|{v})
    extend(set(FULL),set())
    assert solutions=={frozenset(SELECT[t]) for t in ('base55','band5','band6')}
    # Build bitsets of reachable lags by shifting issuer offsets, then include
    # the opposite direction when an older table overlaps a later one.
    n=role_pairs.HI-role_pairs.LO
    start_bits=0
    for a in range(1+(n+399)//358):
        for b in range(1+(n+399-358*a)//223):
            start_bits|=1<<(358*a+223*b)
    accepted=0
    for d in {y-x for x in FULL for y in edges[x]}:
        accepted|=start_bits<<(399+d)
    def allowed(gap):
        return bool((accepted>>(399+gap))&1 or (gap<=399 and (accepted>>(399-gap))&1))
    events=sorted(k for k in role_pairs.solar()[PRIMARY] if role_pairs.LO<=k<=role_pairs.HI)
    denied={(a,b) for a,b in combinations(events,2) if not allowed(b-a)}
    assert len(denied)==29
    assert denied=={(int(w['k_a']),int(w['k_b'])) for w in sky.rows('band_exclusions',OUT)
                    if w['bridge']=='0'}
    assert all(not {a,b}<=role_pairs.solar()['area25'] for a,b in denied)
    assert {a for a,b in denied if b==TARGETS[-1]}=={TARGETS[1]}
    summary = sky.rows('band_relaxation',OUT)
    assert [(w['all55'],w['with23'],w['regular'],w['regular23']) for w in summary if
            w['reading']=='raw']==[('1708','1540','4','0')]
    assert all(w['sets']==w['both_better'] for w in sky.rows('band_comparison',OUT))
    print('Three 55-sets and all 80,601 lag tests agree with a graph and bitset check.')


if __name__=='__main__':
    digest()
    check_calendar()
    check_bands()
    sources_and_sky()
    forecast_checks()
    joint_checks()

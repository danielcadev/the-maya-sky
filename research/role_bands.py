"""Exploratory test using first day labels alone, with a free common phase.

The screen neither requires a Long Count placement nor uses the day totals
or any eclipses. The assignment of columns to lunations enters group and
forecast tests only. Treat a label with a missing component as unconstrained.
"""
from itertools import combinations
from math import comb

from role_design import choices, runs, split, pairs_at_17, DAY
from role_evidence import (C, COL, FIG, FULL, G, NAMES, NODE, SCALE, SLOTS, BOUND, SELECT,
                           ordinal, read_raw, save, sign_name, text)
from role_models import FIXED, PRIORITY, PRIMARY, alerts, columns, packed_targets, r

CYCLE = 260 * SCALE
MODES = ('raw', 'open65', 'repair65', 'infer111', 'bridge', 'edited')
WIDTHS = (2*BOUND, 2*BOUND+SCALE, 2*BOUND+2*SCALE, 30*SCALE)


def names(mode):
    """Use the day series as transcribed by Guthe. Do not fill its gaps from Figure 1."""
    vals = {}
    for m, row in zip(SLOTS, G):
        c, a = read_raw(row)
        if c and a is not None:
            vals[m] = ordinal(c, NAMES[a])
        if mode == 'edited':
            vals[m] = ordinal(row['coefficient_edited'], row['sign_edited'])
    if mode == 'open65':
        del vals[65]
    if mode == 'repair65':
        left, right = G[10], G[11]
        x, y = vals[59]+int(left['lower_raw']), vals[71]-int(right['lower_raw'])
        assert x % 260 == y % 260 == ordinal(6, 'Cimi')
        vals[65] = x % 260
    if mode in ('infer111', 'bridge'):
        d = (vals[117]-int(G[19]['lower_raw'])) % 260
        assert (int(G[17]['coefficient_raw'])+int(G[18]['lower_raw'])-1) % 13 == d % 13
        assert NAMES[d % 20] == G[18]['sign_raw']
        vals[111] = d
    if mode == 'bridge':
        d = (vals[100]+int(G[17]['lower_raw'])) % 260
        assert d % 13 + 1 == int(G[17]['coefficient_raw'])
        assert (d+int(G[18]['lower_raw'])) % 260 == vals[111]
        vals[106] = d
    return vals


def phases(mode, spacing):
    return {m: (v*SCALE-COL[m]*spacing) % CYCLE for m,v in names(mode).items()}


def windows(values, width):
    """A feasible set has a first known point after a unique gap > half a cycle."""
    assert len(set(values.values())) == len(values) and width < CYCLE//2
    free = FULL-values.keys()
    for m, start in sorted(values.items()):
        group = {x for x, v in values.items() if (v-start) % CYCLE <= width}
        yield m, group | free


def compatible(pool, candidates):
    return [s for s in pool if any(s <= v for v in candidates)]


def band_size(s, values):
    """Independent minimum enclosing arc by deleting the largest circular gap."""
    p = sorted(values[m] for m in s if m in values)
    if not p:
        return 0
    return CYCLE-max(y-x for x, y in zip(p, p[1:]+[p[0]+CYCLE]))


def lookup():
    raw = names('raw')
    assert len(raw)==65 and raw[23]==ordinal(1,'Cimi') and raw[241]==ordinal(4,'Kan')
    assert FULL-raw.keys()=={35,41,106,111}
    assert sign_name(names('infer111')[111])=='13 Chicchan'
    pool = list(choices())
    core = set.intersection(*pool)
    assert len(core)==39 and {117, 241}<=core
    pairs, limits, positions, survivors, followup, summary = [], [], [], [], [], []
    weaker, replacements = [], []
    groups = list(runs(FULL))
    for spacing in (NODE, 17331000):
        for mode in MODES:
            values = phases(mode, spacing)
            widths = [(band_size(s, values),s) for s in pool]
            first23 = min(size for size,s in widths if 23 in s)
            for m in C:
                for w in (117,241):
                    if m not in values:
                        continue
                    diff = ((values[w]-values[m]+CYCLE//2)%CYCLE)-CYCLE//2
                    gap = (COL[w]-COL[m])*spacing
                    assert (gap+diff)%SCALE==0
                    pairs.append((mode,spacing/SCALE,m,COL[m],sign_name(names(mode)[m]),w,COL[w],
                                  sign_name(raw[w]),COL[w]-COL[m],(gap+diff)//SCALE,gap/SCALE,
                                  diff/SCALE,(abs(diff)-2*BOUND)/SCALE))
            for width in WIDTHS:
                bins = list(windows(values, width))
                enough = [(start,v) for start,v in bins if len(v)>=55]
                count = sum(comb(len(v)-1,54) for _,v in enough)
                valid = [v for _,v in enough]
                viable = compatible(pool, valid)
                assert viable == [s for n,s in widths if n<=width]
                with23 = [v for v in valid if 23 in v]
                impossible = FIG - set.union(*with23) if with23 else set()
                key = (mode,spacing/SCALE,width/SCALE)
                n23 = sum(comb(len(v)-1,54) if x==23 else comb(len(v)-2,53)
                          for x,v in enough if 23 in v)
                limits.append((*key,len(values),max(len(v) for _,v in bins),count,n23,
                               text(sorted(impossible)),len(viable),sum(23 in s for s in viable),
                               first23/SCALE,text(sorted(set.union(*viable)-FIG)) if viable else ''))
                for m in C:
                    n = sum(comb(len(v)-1,54) if x==m else comb(len(v)-2,53)
                            for x,v in enough if m in v)
                    positions.append((*key,m,int(m in values),max(len(v) for _,v in bins if m in v),
                                      n,sum(m in s for s in viable)))
                if spacing!=NODE or width!=2*BOUND:
                    continue
                for s in viable:
                    survivors.append((mode,text(sorted(s-FIG)),text(sorted(FIG-s)),
                                      band_size(s,values)/SCALE, text(sorted(s))))
                if mode not in ('raw','infer111','bridge','edited'):
                    continue
                assert count < 10000
                all55 = {frozenset({m,*sub}) for m,v in enough for sub in combinations(sorted(v-{m}),54)}
                assert len(all55)==count and sum(23 in s for s in all55)==n23
                assert all(band_size(s,values) <= width for s in all55)
                key_order = lambda s: tuple(sorted(s))
                flexible = []
                for s in sorted(all55,key=key_order):
                    sizes = [len(s.intersection(t)) for t in groups]
                    if len(list(runs(s)))==9 and min(sizes)>=5 and max(sizes)<=7:
                        flexible.append(s)
                    if mode=='edited':
                        tag = next(key for key in ('base55','band5','band6') if s==SELECT[key])
                        stats = pairs_at_17(DAY | {0:0}, s)
                        replacements.append((tag,text(sorted(s-FIG)),text(sorted(FIG-s)),
                                             band_size(s,values)/SCALE,text(sizes),len(split(s)),
                                             stats[502],stats[503]))
                weaker.append((mode,len(all55),n23,len(viable),sum(23 in s for s in viable),
                               len(flexible),sum(23 in s for s in flexible)))
                for label, group in (('all',all55),('contains23',[s for s in all55 if 23 in s]),
                                     ('group_shape',viable)):
                    group = sorted(group,key=key_order)
                    for year in PRIORITY:
                        goal = packed_targets(r.MAIN)[PRIMARY]
                        forecasts = {}
                        for rule in FIXED:
                            cs = columns(r.MAIN,year,'retain',rule)
                            bits = [alerts(cs,s) for s in group]
                            forecasts[rule]=[((v&goal).bit_count(),v.bit_count()) for v in bits]
                            if group and label in ('all','group_shape'):
                                h=[x[0] for x in forecasts[rule]]
                                w=[x[1] for x in forecasts[rule]]
                                followup.append((mode,label,year,rule,len(group),min(h),max(h),min(w),max(w)))
                        for b in ('223','405'):
                            stats = [(i-j,i*y-j*x) for (i,x),(j,y) in zip(forecasts['358'],forecasts[b])]
                            if stats:
                                summary.append((mode,label,year,'358',b,len(stats),min(i for i,_ in stats),
                                                sum(i>0 for i,_ in stats),sum(j>0 for _,j in stats),
                                                sum(i>0 and j>0 for i,j in stats)))
    assert {w[0] for w in replacements}=={'base55','band5','band6'}
    save('band_relaxation','reading all55 with23 regular regular23 relaxed relaxed23',weaker)
    save('band_alternatives','reading added removed width group_sizes split_triples pairs502 pairs503',replacements)
    save('band_pairs','reading spacing month column first core core_column core_first delta_columns '
         'nearest_days model_days residual excess_over_23_55',pairs)
    save('band_limits','reading spacing width labels capacity sets55 with23 excluded_I_if23 '
         'shaped55 shaped23 min_shaped23_width possible_C_shaped',limits)
    save('band_stations','reading spacing width month has_label capacity_with_month '
         'sets55_with_month shaped55_with_month',positions)
    save('band_shapes','reading added removed width selected',survivors)
    save('band_scores','reading class anchor rule sets min_hits max_hits min_alerts max_alerts',followup)
    save('band_comparison','reading class anchor a b sets min_gain more_hits higher_rate both_better',summary)
    print('Unknown center tested on the 260-day circle. Shared shape controls include',117, 'and',241)


if __name__=='__main__':
    lookup()

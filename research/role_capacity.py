"""Independent of the number 55. Capacity, exact minimum widths and moving centers."""
from itertools import combinations
from functools import lru_cache

from role_bands import (BOUND, CYCLE, NODE, SCALE, WIDTHS, band_size, choices, ordinal,
                        phases, windows)
from role_models import (C, FIXED, FULL, FIG, PAIRS, PRIORITY, PRIMARY, alerts, columns,
                         packed_targets, r, save, text)

MODES=('raw','bridge','edited')
STEPS=(NODE,17331000)
ZERO=ordinal(11,'Manik')*SCALE


def signature(s):
    return text(sorted(s))


def distances(values):
    return {m:sorted(((y-x)%CYCLE,n) for n,y in values.items()) for m,x in values.items()}


def minimum(arcs,free,want,required=None):
    # In an optimal arc one known point is the first. All free positions may be used.
    needed=want-len(free)
    assert needed>1
    best=None
    for data in arcs.values():
        chosen=list(data[:needed])
        if required in arcs and required not in {m for _,m in chosen}:
            chosen[-1]=next(p for p in data if p[1]==required)
        width=chosen[-1][0]
        s=free.union(m for _,m in chosen)
        row=width,tuple(sorted(s))
        if best is None or row<best:
            best=row
    return best


def limits():
    regular=list(choices())
    rows,threshold=[],[]
    for mode in MODES:
        for spacing in STEPS:
            v=phases(mode,spacing)
            free=FULL-v.keys()
            arcs=distances(v)
            pool=[s for _,s in windows(v,2*BOUND)]
            widths=[(band_size(s,v),tuple(sorted(s))) for s in regular]
            for n in range(46,70):
                minimum_width,witness=minimum(arcs,free,n)
                assert len(witness)==n and minimum_width==band_size(witness,v)
                threshold.append((mode,spacing/SCALE,n,minimum_width/SCALE,int(minimum_width<=2*BOUND),text(witness)))
            for m in C:
                capacity=max(len(s) for s in pool if m in s)
                small,witness=minimum(arcs,free,55,m)
                required,regular_example=min(q for q in widths if m in q[1])
                assert m in witness and small==band_size(witness,v) and small<=required
                assert (small<=2*BOUND)==(capacity>=55)
                rows.append((mode,spacing/SCALE,m,capacity,small/SCALE,required/SCALE,
                             (small-2*BOUND)/SCALE,(required-2*BOUND)/SCALE,text(witness),text(regular_example)))
    save('capacity_count','reading spacing positions min_width at_2355 example',threshold)
    save('capacity_positions','reading spacing month capacity_at_2355 min_width_55 min_width_regular '
         'excess_55 excess_regular example55 example_regular',rows)


def complete_sets(values,width,anchored):
    # Units of 0.000005 day. An active position enters at 2x-w and leaves at 2x+w.
    pts={m:(x-ZERO+CYCLE//2)%CYCLE-CYCLE//2 for m,x in values.items()}
    free=sorted(FULL-pts.keys())
    subsets=[frozenset(c) for n in range(len(free)+1) for c in combinations(free,n)]
    a,b=(-width,width) if anchored else (-CYCLE,CYCLE)
    cuts={a,b}
    for d in pts.values():
        for z in (2*d-width,2*d+width):
            q=(z+CYCLE)%(2*CYCLE)-CYCLE
            if a<=q<=b:
                cuts.add(q)
    ordered=sorted(cuts)
    # Keep boundary states and one representative in each open interval.
    samples=cuts|{(x+y)//2 for x,y in zip(ordered,ordered[1:])}
    found={}
    for c in sorted(samples,key=lambda u:(abs(u),u)):
        inside=frozenset(m for m,d in pts.items() if abs((2*d-c+CYCLE)%(2*CYCLE)-CYCLE)<=width)
        for extra in subsets:
            s=inside|extra
            if s not in found:
                found[s]=c
    return found


@lru_cache(maxsize=None)
def fixed(year,selection):
    goal=packed_targets(r.MAIN)[PRIMARY]
    def pair(model):
        b=alerts(columns(r.MAIN,year,'retain',model),selection)
        return (b&goal).bit_count(),b.bit_count()
    return {m:pair(m) for m in FIXED}


def pair_limits():
    rows=[]
    for mode in MODES:
        for step in STEPS:
            v=phases(mode,step)
            for a,b in combinations(C,2):
                if a not in v or b not in v:
                    rows.append((mode,step/SCALE,a,b,0,*(['']*8)))
                    continue
                delta=lambda m:(v[m]-ZERO+CYCLE//2)%CYCLE-CYCLE//2
                gap=band_size({a,b},v)
                rows.append((mode,step/SCALE,a,b,1,delta(a)/SCALE,delta(b)/SCALE,gap/SCALE,
                             (gap-2*BOUND)/SCALE,*(int(gap<=w) for w in WIDTHS)))
    save('capacity_pairs','reading spacing a b complete delta_a delta_b span excess pass2355 pass2455 pass2555 pass3000',rows)


def bounds(values,width,selected):
    # All admissible centers lie within half a window of the base. For a fixed
    # selection each omitted, legible position can restrict just one side.
    low,high=-width,width
    for m,t in values.items():
        d=(t-ZERO+CYCLE//2)%CYCLE-CYCLE//2
        left,right=2*d-width,2*d+width
        if m in selected:
            low,high=max(low,left),min(high,right)
        elif d<0:
            low=max(low,right)
        else:
            high=min(high,left)
    assert low<high
    return low/(2*SCALE),high/(2*SCALE)


def score_summary(key,year,candidates):
    rows=[]
    for minimum_size in [0,46,50,51,52,53,54,55]:
        cases=[t for t in candidates if len(t[1])>=minimum_size]
        if not cases:
            continue
        def differs(scores,rule):
            h,n=scores['358']
            y,d=scores[rule]
            return h-y,h*d-y*n
        ok=[i for i,s,v in cases if all(min(differs(v,r))>0 for r in ('223','405'))]
        better={r:[(i,len(s)) for i,s,v in cases if max(differs(v,r))<0] for r in ('223','405')}
        report=[]
        for rule in ('223','405'):
            report.extend((len(better[rule]),max((q[1] for q in better[rule]),default='')))
        rows.append((*key,year,minimum_size,len(cases),len(ok),*report))
    return rows


def compare():
    tables,readings,totals,short=[],[],[],[]
    for mode in MODES:
        for step in STEPS:
            values=phases(mode,step)
            for width in WIDTHS:
                key=mode,step/SCALE,width/SCALE
                valid=complete_sets(values,width,True)
                anywhere=complete_sets(values,width,False)
                assert set(valid)<=set(anywhere) and frozenset() not in valid
                for domain,opts in [('free',anywhere),('base',valid)]:
                    sizes=list(map(len,opts))
                    largest=max(sizes)
                    tables.append((*key,domain,len(opts),min(sizes),largest,
                                   sizes.count(largest),sizes.count(55),sum(23 in s for s in opts),
                                   sum(65 in s for s in opts),sum(23 in s and 241 in s for s in opts)))
                for year in PRIORITY:
                    candidates=[]
                    for i,(s,center) in enumerate(valid.items(),1):
                        scores=fixed(year,s)
                        readings.append((*key,year,i,center/(2*SCALE),*bounds(values,width,s),len(s),signature(s-set(FIG)),
                                         signature(FIG-s),*(v for model in FIXED for v in scores[model])))
                        candidates.append((i,s,scores))
                    short.extend(score_summary(key,year,candidates))
                    for needed in (0,*C):
                        rows=[q for q in candidates if needed==0 or needed in q[1]]
                        for a,b in PAIRS:
                            stats=[]
                            for j,s,scores in rows:
                                h,n=scores[a]
                                y,d=scores[b]
                                stats.append((h-y,h*d-y*n,j))
                            if not stats:
                                totals.append((*key,year,needed,a,b,0,*(['']*10)))
                                continue
                            gain,_,worst=min(stats)
                            lowest=min(stats,key=lambda t:t[1])
                            totals.append((*key,year,needed,a,b,len(stats),
                                           sum(q>0 for q,u,j in stats),sum(q==0 for q,u,j in stats),
                                           sum(q<0 for q,u,j in stats),sum(u>0 for q,u,j in stats),
                                           sum(u==0 for q,u,j in stats),sum(u<0 for q,u,j in stats),
                                           sum(q>0 and u>0 for q,u,j in stats),gain,worst,lowest[2]))
    save('capacity_short','reading spacing width anchor at_least lists lead358_both wins223_both '
         'largest223 wins405_both largest405',short)
    save('capacity_windows','reading spacing width domain lists fewest most at_max at55 with23 with65 with23and241',tables)
    save('capacity_forecasts','reading spacing width anchor id center_example lower_center upper_center positions added removed '
         'hits223 warnings223 hits358 warnings358 hits405 warnings405',readings)
    save('capacity_compare','reading spacing width anchor require_month a b lists more tied fewer higher_rate '
         'tied_rate lower_rate both minimum_gain worst_hits_id worst_cross_product_id',totals)
    print(len(readings),'variable-size station lists with fixed-rule scores over two anchors.')


if __name__=='__main__':
    limits()
    pair_limits()
    compare()

"""Post-protocol checks of a common nodal window on the station day labels.

All pair counts allow a fresh choice of phase and history for each pair.
A four-date path must instead use one window and one common history.
"""
from collections import defaultdict
from itertools import combinations, product
from math import comb

from phase_evidence import active, sources
from role_bands import BOUND, COL, FIG, FULL, NODE, SCALE, SLOTS, WIDTHS, band_size, phases, text
from role_evidence import PRIMARY, r, save, sky, solar
from role_joint import (TARGETS, K1048, fixed_start_paths, free_paths, periodic)
from role_models import FIXED, MODELS, PRIORITY

READINGS = ('raw', 'bridge', 'edited')
MODES = ((358, 223), (223,), (358,), (405,))
LO, HI = r.window('0356-1500')


def steps(mode, maxd):
    reachable = {0}
    for i in range(maxd+400):
        if i in reachable:
            reachable.update(i+h for h in mode if i+h <= maxd+399)
    return reachable


def best(mode, maxd, values, slots):
    """For each possible separation find the minimum arc needed by its endpoints."""
    delta = {}
    for x, y in product(slots, repeat=2):
        cost = band_size((x,y), values)
        delta[y-x] = min(cost, delta.get(y-x, 10**9))
    ans = [10**9]*(maxd+1)
    for n in steps(mode,maxd):
        for d,width in delta.items():
            gap=abs(n+d)
            if gap<=maxd and width<ans[gap]:
                ans[gap]=width
    return ans


def census():
    targets = {t:sorted(k for k in solar()[t] if LO<=k<=HI) for t in
               (PRIMARY,'area25','area50','north_all18','north_any18')}
    targets.update({k:sorted(v) for k,v in sources().items()})
    assert len(targets[PRIMARY])==402
    counts, detail = [], []
    for mode in MODES:
        label = 'any_order' if len(mode)>1 else str(mode[0])
        methods = {'figure1':best(mode,HI-LO,{},FIG),'full':best(mode,HI-LO,{},FULL)}
        for key in READINGS:
            methods[key] = best(mode,HI-LO,phases(key,NODE),FULL)
        for name, pool in targets.items():
            gaps = [y-x for x,y in combinations(pool,2)]
            for key, width_min in methods.items():
                for width in (WIDTHS if key in READINGS else (None,)):
                    limit = width if width else 0
                    fail = {d for d in set(gaps) if width_min[d]>limit}
                    counts.append((label,name,key,width/SCALE if width else '',len(pool),len(gaps),
                                   sum(d in fail for d in gaps),len(fail),
                                   sum(abs(k-K1048) in fail for k in pool if K1048 in pool and k!=K1048)))
            assert len(gaps)==comb(len(pool),2)
        if len(mode)==1:
            continue
        for a,b in combinations(targets[PRIMARY],2):
            d=b-a
            flags=[int(methods[k][d]<=2*BOUND) for k in methods]
            if all(flags):
                continue
            def f(key):
                n=methods[key][d]
                return n/SCALE if n<10**9 else ''
            detail.append((a,b,r.ECLIPSES[a],r.ECLIPSES[b],d,*flags,*(f(k) for k in READINGS),
                           int(a in targets['area25'] and b in targets['area25']),
                           int(a in targets['north_all18'] and b in targets['north_all18'])))
    save('band_census','steps sample template width events pairs excluded excluded_gaps excluded_with1048',counts)
    save('band_exclusions','k_a k_b date_a_tt date_b_tt gap figure1 full raw bridge edited raw_min '
         'bridge_min edited_min both25 both_all18',detail)


def anchor_free():
    data, summary = [], []
    for a in TARGETS[:-1]:
        d=K1048-a
        assert d>399
        solutions = [(l,s,x,y) for l in range(1+(d+399)//358) for s in range(1+(d+399-358*l)//223)
                     for x in SLOTS if (y:=d+x-358*l-223*s) in FULL]
        for h in (NODE,17331000):
            for mode in READINGS:
                v=phases(mode,h)
                costs=[]
                for l,s,x,y in solutions:
                    known={x,y}<=v.keys()
                    w=band_size((x,y),v)
                    costs.append(w)
                    data.append((r.ECLIPSES[a],d,h/SCALE,mode,l,s,x,y,COL[x],COL[y],int(known),
                                 w/SCALE if known else '',*(int(w<=t) for t in WIDTHS)))
                summary.append((r.ECLIPSES[a],d,h/SCALE,mode,len(solutions),
                                sum({x,y}<=v.keys() for _,_,x,y in solutions),
                                min(costs)/SCALE,*(sum(w<=t for w in costs) for t in WIDTHS)))
    thresholds=' pass_2355 pass_2455 pass_2555 pass_3000'
    save('band_1048','earlier_tt gap spacing reading long short earlier later c_earlier c_later '
         'both_readable span'+thresholds,data)
    save('band_1048_summary','earlier_tt gap spacing reading assignments readable min_bound'+thresholds,summary)


def four_dates():
    detail, records = [], []
    for year in ('free', *PRIORITY):
        anchor = None if year=='free' else r.STARTS[year]
        for rule in ('any_order',*FIXED, *(('mixed',) if not anchor else tuple(r.MIX))):
            if rule=='any_order':
                paths=free_paths() if not anchor else fixed_start_paths(anchor)
            else:
                model='M5' if rule=='mixed' else rule
                starts=range(sum(r.RULES[model])) if not anchor else [anchor]
                paths=(periodic(model,b) for b in starts)
            assignments={}
            for path in paths:
                choices=[tuple(k-b for b in path if k-b in FULL) for k in TARGETS]
                for chosen in product(*choices):
                    assignments.setdefault(chosen,path)
            for reading in READINGS:
                values=phases(reading,NODE)
                ordered=sorted((band_size(s,values),s) for s in assignments)
                records.append((year,rule,reading,len(ordered),ordered[0][0]/SCALE if ordered else '',
                                *(sum(n<=w for n,_ in ordered) for w in WIDTHS)))
                if ordered:
                    n,s=ordered[0]
                    path=assignments[s]
                    assert all(k-m in path for k,m in zip(TARGETS,s))
                    detail.append((year,rule,reading,n/SCALE,*s,text(path),
                                   text(b-a for a,b in zip(path,path[1:]))))
    save('band_joint','anchor rule reading station_tuples min_bound pass_2355 pass_2455 pass_2555 pass_3000',records)
    save('band_joint_witness','anchor rule reading min_bound m919 m973 m976 m1048 origins_k steps',detail)


def mapping():
    """Keep column labels fixed and perturb only the mapping to elapsed lunations."""
    lower=tuple(int(w['optimal_months']) for w in sky.rows('admissible_columns') if w['evidence']=='lower')
    cases={'figure1':SLOTS,'lower_only':lower}
    for mask in range(1,8):
        moves={m for j,m in enumerate((17,152,287)) if mask & (1<<j)}
        cases['delay_'+'_'.join(map(str,sorted(moves)))]=tuple(x+int(x in moves) for x in SLOTS)
    out=[]
    d=K1048-TARGETS[1]
    assert d==934
    for name,months in cases.items():
        assert len(months)==len(set(months))==69
        to_month=dict(zip(SLOTS,months))
        by_month={m:x for x,m in to_month.items()}
        for mode in ('bridge','edited'):
            v=phases(mode,NODE)
            table=[]
            for l in range(1+(d+399)//358):
                for s in range(1+(d+399-358*l)//223):
                    for i in SLOTS:
                        t=d+to_month[i]-358*l-223*s
                        if t not in by_month:
                            continue
                        j=by_month[t]
                        table.append((band_size((i,j),v),l,s,i,j))
            for listed in (0,1):
                paths=[z for z in table if not listed or
                       ((not z[1] or 358 in months) and (not z[2] or 223 in months))]
                ok=[z for z in paths if z[0]<=2*BOUND]
                known=[z for z in ok if {z[3],z[4]}<=v.keys()]
                examples=['']*6
                if known:
                    n,l,s,i,j=min(known)
                    examples=[l,s,COL[i],COL[j],to_month[i],to_month[j]]
                out.append((name,mode,listed,months[3],months[40],len(paths),len(ok),len(known),
                            sum(z[0]<=2*BOUND+SCALE for z in paths),*examples))
    save('band_mapping','mapping reading require_listed_steps c4 c41 assignments pass_2355 '
         'pass_2355_readable pass_2455 long short earlier_column later_column earlier_month later_month',out)


def alternative():
    pairs=[]
    k2=r.LOOKUP['1494-03-07']
    for y in PRIORITY:
        for model in MODELS:
            choices=[sorted(m for m,_ in active(k,r.STARTS[y],model) if m in FULL)
                     for k in (K1048,k2)]
            for reading in READINGS:
                v=phases(reading,NODE)
                costs=[band_size(s,v) for s in product(*choices)]
                pairs.append((y,model,reading,*(text(w) for w in choices),
                              min(costs)/SCALE if costs else '',
                              *(sum(x<=q for x in costs) for q in WIDTHS)))
    save('band_1494','anchor model reading issuers1048 issuers1494 min_bound pass_2355 pass_2455 '
         'pass_2555 pass_3000',pairs)


if __name__=='__main__':
    census()
    anchor_free()
    mapping()
    alternative()
    four_dates()
    print('Common-window controls for a pair, four dates, and all northern pairs passed.')

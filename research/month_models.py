"""Cyclic 29/30-day calendars, the 931 route and the published 147 labels."""
from collections import Counter,defaultdict
from itertools import accumulate,combinations,product
from math import floor,remainder

import restarts as r
from bessel_bounds import can_reach
from calendar_corrections import datasets,READINGS
from day_witnesses import SAMPLES,K
from independent_sky import (DATA,NORTH,clocks,save,rows,center,cross,
                             poly,evaluate,time_text)
from phase_evidence import FIG,MIX,text
from prepare_route import ROUTE

# The first two values specify the period. The third is the count of 15-month groups.
RATIOS=((1447,49,1),(2392,81,2),(4400,149,2))
N=8275
A=r.STARTS[1116]
ZERO=r.jdn(r.ECLIPSES[A])


def alternating(groups):
    return tuple(30-i%2 for group in groups for i in range(group))


def rotate(w,i):
    j=i%len(w)
    return w[j:]+w[:j]


def day_function(word):
    prefix=tuple(accumulate(word,initial=0))
    def read(m):
        q,j=divmod(m,len(word))
        return q*prefix[-1]+prefix[j]
    return read


def table_labels():
    names=((17,17,15),(17,15,17),(15,17,17))
    listed={(w,t) for w in names for t in (15,25,35)}
    listed.update((w,5) for w in names[:2])
    listed.update((w,45) for w in names[1:])
    listed.add((names[0],44))
    assert len(listed)==14
    base=alternating(names[0])
    index={rotate(base,i):i for i in range(49)}
    assert len(index)==49
    dates={}
    out=[]
    for name in names:
        word=alternating(name)
        for t in range(1,50):
            first=405*(t-1)
            w=rotate(word,first)
            f=day_function(w)
            values=tuple(f(m) for m in r.STATIONS)
            # Independently reconstruct from the literal 405 x 49 day string.
            if t==1:
                absolute=tuple(accumulate(word*405,initial=0))
                assert absolute[-1]==586035
            assert values==tuple(absolute[first+m]-absolute[first] for m in r.STATIONS)
            dates.setdefault(values,len(dates)+1)
            residuals=[d-v[1] for d,v in zip(values,r.STATIONS.values())]
            exact=residuals.count(0)
            out.append(('-'.join(map(str,name)),t,index[w],dates[values],int((name,t) in listed),
                        values[-1],exact,exact-int(residuals[-1]==0),max(map(abs,residuals)),
                        f(223),f(358),f(376),text(values)))
    save('month_147','run_order table word_phase station_signature listed_short day405 exact_69 exact_68 '
         'max_abs_error day223 day358 day376 cumulative_days',out)
    print('Distinct station lists',len(dates),'day 405',Counter(z[5] for z in out))
    print('Printed short list, 68 matches',sum(z[7] for z in out if z[4]),'max error',max(z[8] for z in out))
    return {z[2] for z in out if z[5]==11959}


def route_check():
    """Use local mean dates at geocentric conjunction, with a midnight change."""
    raw=defaultdict(dict)
    for w in rows('route_longitudes',DATA):
        k=int(w['k'])
        h=int(w['offset_hours'])
        assert abs(float(w['jd_tt'])-center(k)-h/24)<1e-8
        raw[k][h]=remainder(float(w['moon_lon'])-float(w['sun_lon']),360)
    assert set(raw)==set(ROUTE)
    views=defaultdict(dict)
    for w in rows('sky'):
        k=int(w['k'])
        if k in raw and w['site'] in NORTH:
            views[k][w['site'],w['curve'],int(w['horizon'])]=int(w['local_jdn'])
    summary,dates=[],[]
    for k in ROUTE:
        diff=[raw[k][h] for h in range(-30,31,6)]
        assert all(d1<d2 for d1,d2 in zip(diff,diff[1:]))
        coeff=poly(diff)
        t=cross(lambda h:evaluate(coeff,h/6+5),-30,30)
        tt=center(k)+t/24
        if k==ROUTE[0]:
            other=next(w for w in rows('conjunction_times') if int(w['k'])==k)
            assert abs(float(other['jd_tt'])-tt)<1e-8
        bound=can_reach(k,'rectangle',0.)
        assert bound[0]!='unresolved'
        j=r.jdn(r.ECLIPSES[k])
        for c,dt in clocks(k).items():
            for site,(_,lon) in NORTH.items():
                instant=tt-dt/86400+lon/360
                local=floor(instant+.5)
                dates.append((k,r.ECLIPSES[k],c,site,round(tt,9),time_text(instant),local,
                              local-j,views[k].get((site,c,3),'')))
        row=[v for v in dates if v[0]==k]
        overlaps=views[k]
        assert all(j==day for day in overlaps.values())
        summary.append((k,r.ECLIPSES[k],k-ROUTE[0],j-r.jdn(r.ECLIPSES[ROUTE[0]]),
                        len(overlaps),bound[0],bound[1],sum(v[7]==-1 for v in row),sum(v[7]==0 for v in row)))
    save('route_days','k global_date_tt curve site conjunction_tt_jd local_mean_time local_jdn '
         'local_minus_global peak_local_jdn_3deg',dates)
    save('route_summary','k global_date_tt month elapsed_global_days overlap_cases rectangle boxes '
         'conjunction_day_before conjunction_same_day',summary)
    print('931 route',[(w[1],*w[4:]) for w in summary])


def words(days,months,fifteen):
    """Collapse duplicate sequences across run orders. Compare floor dates separately."""
    count=(months-15*fifteen)//17+fifteen
    sequences={}
    for where in reversed(list(combinations(range(count),fifteen))):
        groups=tuple(15 if i in where else 17 for i in range(count))
        word=alternating(groups)
        assert len(word)==months and sum(word)==days
        for i in range(months):
            sequences.setdefault(rotate(word,i),('-'.join(map(str,groups)),i))
    floorword=tuple((i+1)*days//months-i*days//months for i in range(months))
    floorphases={rotate(floorword,i) for i in range(months)}
    assert len(floorphases)==months
    for i in range(months):
        sequences.setdefault(rotate(floorword,i),('floor',i))
    for w,(pattern,start) in sequences.items():
        yield w,pattern,start,int(w in floorphases)


def assignments():
    """For each k, record every origin whose intended station supplies its warning."""
    sets=datasets()
    for name in ('repeat','high'):
        sets[name]={K[y]:sets['six'][K[y]] for y in SAMPLES[name]}
    targets=sets['union']
    table={}
    for phase in MIX:
        steps=r.RULES[phase]*5
        links=defaultdict(list)
        for b,g in zip(accumulate(steps,initial=-N),steps):
            for k in sorted(targets):
                m=k-A-b
                if m in FIG:
                    links[k].append((b,m,m==g))
        table[phase]=links
    return sets,targets,table


def evaluate_dates(f,phase,reading,targets,links):
    if phase=='direct':
        return {k:(ZERO+f(k-A)-j,) for k,j in targets.items()}
    station=READINGS[reading]
    errs={}
    for k,j in targets.items():
        values=set()
        for b,m,reset in links[phase][k]:
            v=f(b+m) if reset else f(b)+station[m]
            values.add(ZERO+v-j)
        errs[k]=tuple(sorted(values))
    return errs


def test():
    short=table_labels()
    sets,targets,links=assignments()
    names=('repeat','high','six','strict','linear','six_strict','union','without_713')
    patterns=[]
    scores=[]
    summary=defaultdict(Counter)
    route_dates=[r.jdn(r.ECLIPSES[k])-r.jdn(r.ECLIPSES[ROUTE[0]]) for k in ROUTE]
    for days,months,fifteen in RATIOS:
        for i,(word,pattern,start,isfloor) in enumerate(words(days,months,fifteen)):
            f=day_function(word)
            assert f(-months)==-days and f(months)==days
            if months==49:
                assert (i in short)==(f(405)==11959)
            groups=['runs'] if pattern!='floor' else []
            if isfloor:
                groups.append('floor')
            # Here the phase starts at 931. In the next test, at the 1116 endpoint.
            route=[f(k-ROUTE[0])-dt for k,dt in zip(ROUTE,route_dates)]
            patterns.append((days,months,i,pattern,start,isfloor,f(405),f(223),f(358),f(376),
                             *(route[1:]),int(not any(route[-2:])),int(not any(route)),
                             int(max(map(abs,route))<=1),''.join('L' if d==30 else 'S' for d in word)))
            for phase,reading in [('direct','all'),*product(MIX,READINGS)]:
                errors=evaluate_dates(f,phase,reading,targets,links)
                # Integer shifts are unconstrained here. Report the near-anchor subset separately.
                shifts_by_k={k:{-v+z for v in vv for z in (-1,0,1)} for k,vv in errors.items()}
                results=[]
                for name in names:
                    allowed=set.intersection(*(shifts_by_k[k] for k in sets[name]))
                    valid=allowed&{-1,0,1}
                    results.append(text(sorted(allowed)))
                    for group in groups:
                        tally=summary[days,months,group,phase,reading,name]
                        tally['total']+=1
                        tally['any']+=bool(allowed)
                        tally['near']+=bool(valid)
                        tally['zero']+=0 in allowed
                        tally['early']+=-1 in valid
                        tally['late']+=1 in valid
                        tally['dresden']+=f(405)==11959
                        tally['near_short']+=bool(valid and f(405)==11959)
                scores.append((months,i,phase,reading,*results))
    save('month_patterns','days months sequence representative rotation same_as_floor d405 d223 d358 d376 '
         'e960 e989 e1018 e1048 exact_local_three exact_global_five within_one_global_five word',patterns)
    save('month_shifts','months sequence phase reading '+text(names),scores)
    cols='total any near zero early late dresden near_short'
    save('month_totals','days months group phase reading sample '+cols,
         [(*key,*(c[h] for h in cols.split())) for key,c in sorted(summary.items())])
    print('Unique lunar words',len(patterns),'day-shift records',len(scores))


if __name__=='__main__':
    from check_49 import verify_replay
    route_check()
    test()
    verify_replay()

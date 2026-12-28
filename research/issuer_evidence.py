"""Which table can issue a warning? A launch is an extra positive requirement."""
from collections import defaultdict, Counter
from itertools import product, accumulate, combinations
from math import comb

from bessel_bounds import can_reach
from calendar_corrections import READINGS
from calendar_evidence import G
from independent_sky import rows, save, NORTH, ELEMENTS, clocks
from origin_evidence import FOCUS, K931, CRITERIA
from phase_evidence import (FIG, GRACE, MIX, POLICIES, K1048, active_label,
                            forecast, residue_map, text, sources)
import restarts as r
import pilot


def splits(n):
    for l in range(n//358+1):
        s,left=divmod(n-358*l,223)
        if not left:
            yield l,s


def formulas():
    """Forward from selected earlier launches. Backward from proposed endpoints."""
    table=[]
    routes=defaultdict(dict)
    for k in sorted(set(FOCUS)|set(r.STARTS.values())):
        forward=k<=K1048
        for m,(col,days,kind) in sorted(r.STATIONS.items()):
            base=K1048-m
            gap=(base-k) if forward else (k-base)
            for l,s in splits(gap):
                table.append((r.ECLIPSES[k],'earlier' if forward else 'later',K1048-k,m,col,kind,
                              base,r.MONTHS[base],r.ECLIPSES.get(base,''),l,s,comb(l+s,s)))
                if not forward and kind=='I':
                    routes[k][m]=(l,s)
    save('issuer_equations','given_event side distance_to_1048 station column station_class origin_k '
         'new_moon_ut solar_event_tt long_steps short_steps unrestricted_segment_orders',table)
    for a in routes:
        assert all(row[5]=='I' for row in table if row[0]==r.ECLIPSES[a])
    assert {row[3] for row in table if row[0]==r.ECLIPSES[K931] and row[5]=='I'}=={376}
    return routes


def periodic():
    detail=[]
    for k in sorted(set(FOCUS)|set(r.STARTS.values())):
        for policy,m in product(POLICIES,MIX):
            opts=active_label(K1048,k,m,policy)
            issuers=[K1048-int(s[:-1]) for s in opts.split() if s.endswith('I')]
            offsets={j%1655 for j in accumulate(r.RULES[m],initial=0)}
            bases=[y for y,a in r.STARTS.items() if (a-k)%1655 in offsets]
            assert bool(issuers)==((K1048-k)%1655 in forecast(m,FIG,policy))
            detail.append((r.ECLIPSES[k],policy,m,K1048-k,(K1048-k)%1655,opts,
                           int(bool(issuers)),text(r.MONTHS[t] for t in issuers),text(bases)))
    save('issuer_phases','origin policy phase distance_to_1048 offset active warnings '
         'issuing_new_moons_ut compatible_base_months',detail)
    control=[]
    sensitive=residue_map(FIG,'retain')
    for w in rows('origin_baseline'):
        if w['lag']!='405':
            continue
        starts=[r.LOOKUP[d] for d in w['start_dates'].split() if r.LOOKUP[d]<K1048]
        candidates=[k for k in starts if (K1048-k)%1655 in sensitive]
        distinct=sorted({(K1048-k)%1655 for k in candidates})
        complete=[k for k in starts if k+405<K1048]
        control.append((w['curve'],w['horizon'],w['criterion'],len(starts),len(complete),
                        len(candidates),len(set(complete)&set(candidates)),len(distinct),
                        text(distinct),text(r.ECLIPSES[k] for k in candidates)))
    save('issuer_selection','curve horizon criterion pairs_before_1048 fully_before_1048 '
         'sensitive_start_count sensitive_fully_before distinct_count offsets sensitive_starts',control)


def calendar(routes):
    all_dates=set.union(*(set(q) for q in routes.values()))
    selected={K1048-m for m in all_dates}|{K1048}
    outputs=[]
    sky=defaultdict(list)
    for w in rows('sky'):
        if int(w['k']) in selected and w['site'] in NORTH:
            sky[int(w['k'])].append(w)
    bounds=[]
    flags={}
    lists=sources()
    for m in sorted(all_dates):
        k=K1048-m
        col,days,kind=r.STATIONS[m]
        geom=sky[k]
        e=ELEMENTS[k]
        nasa={}
        for curve,dt in clocks(k).items():
            for site in NORTH:
                for h,(_,area,_,_,_) in pilot.peaks(e,site,dt-e[5],60):
                    nasa[site,curve,h]=area
        assert set(nasa)=={(w['site'],w['curve'],int(w['horizon'])) for w in geom}
        peak_error=max((abs(nasa[w['site'],w['curve'],int(w['horizon'])]-float(w['area'])) for w in geom),default='')
        areas=[float(w['area']) for w in geom]
        assert all(int(w['local_jdn'])==r.jdn(r.ECLIPSES[int(w['k'])]) for w in geom+sky[K1048])
        elapsed=r.jdn(r.ECLIPSES[K1048])-r.jdn(r.ECLIPSES[k]) if geom else None
        targets={q:sum(int(w[q]) for w in geom) for q in CRITERIA}
        for t in (0.,.25,.5,'linear'):
            res=can_reach(k,'rectangle',t)
            assert res[0]!='unresolved'
            if t==0.:
                assert bool(geom)==(res[0]=='yes')
            bounds.append((m,r.ECLIPSES[k],t,*res))
        flags[m]={q for q,count in targets.items() if count}
        outputs.append((m,col,k,r.ECLIPSES[k],r.MONTHS[k],text(y for y,a in r.STARTS.items() if m in routes.get(a,{})),
                        sum(k+i in r.ECLIPSES for i in FIG),int(k in lists['fig2']),int(k in lists['fig9']),
                        *targets.values(),min(areas,default=''),max(areas,default=''),
                        round(peak_error,8) if geom else '',elapsed if geom else '',days,READINGS['Guthe'][m],
                        G[col-1]['upper_raw']))
    save('issuer_bounds','month event criterion status boxes tt_from_t0 delta_T_equivalent latitude area altitude',bounds)
    save('issuer_sky','station column k event new_moon_ut endpoints global_hits fig2 fig9 '
         +text(CRITERIA)+' min_area max_area max_nasa_gap local_days fig1_days guthe_edited raw_upper',outputs)
    return flags


def count(routes,flags):
    """Group all histories by their exact set of 1048 issuers. Never sum over duplicate hits."""
    detail,subtotals=[],[]
    for y,a in r.STARTS.items():
        if a<K1048:
            continue
        frequency=defaultdict(Counter)
        for pos in combinations(range(25),5):
            k=a
            sources_by_duration=[]
            for i in range(24,18,-1):
                g=223 if i in pos else 358
                k-=g
                m=K1048-k
                if m>405:
                    break
                if m in FIG:
                    assert m in routes[a]
                    sources_by_duration.append((m,g))
            assert K1048-k>405
            for policy in POLICIES:
                issuers=tuple(m for m,g in sources_by_duration if m<=g+GRACE[policy])
                frequency[policy][issuers]+=1
        for policy,freq in frequency.items():
            assert sum(freq.values())==53130
            for stations,n in sorted(freq.items()):
                detail.append((y,policy,text(stations),n,text(r.ECLIPSES[K1048-m] for m in stations)))
            month_hits=53130-freq[()]
            if policy=='retain':
                for m,(l,s) in routes[a].items():
                    assert sum(n for z,n in freq.items() if m in z)==comb(l+s,s)*comb(25-l-s,5-s)
            for q in ('any',*CRITERIA):
                eligible={m for m in routes[a] if q=='any' or q in flags[m]}
                count=sum(n for z,n in freq.items() if eligible.intersection(z))
                surviving=[]
                for phase in MIX:
                    opts=active_label(K1048,a,phase,policy)
                    if any(v.endswith('I') and int(v[:-1]) in eligible for v in opts.split()):
                        surviving.append(phase)
                subtotals.append((y,policy,q,month_hits,count,text(sorted(eligible)),text(surviving)))
    save('issuer_orders','anchor policy issuing_stations distinct_orders start_solar_events_tt',detail)
    save('issuer_filter','anchor policy criterion covers_1048 with_qualifying_issuer eligible_stations cyclic_phases',subtotals)


if __name__=='__main__':
    paths=formulas()
    periodic()
    count(paths,calendar(paths))
    print('Checked issuing stations and origin visibility for every 1048 history')


"""Day-interval falsifiers with an unrestricted common shift and a one-step control."""
from collections import defaultdict
from itertools import product,accumulate
from functools import lru_cache

import restarts as r
from calendar_evidence import G,FIG
from independent_sky import NORTH,rows,save
from phase_evidence import K790,K1048,MIX, text,sources
from order_evidence import N

K={int(d[:4]):r.LOOKUP[d] for d in ('0580-04-29','0981-09-30','1010-03-18','1025-05-29')}
K.update({790:K790,1048:K1048})
SAMPLES={'repeat':(580,981,1010),'high':(580,1010,1025),'pair':(790,1048),
         'repeat_plus':(580,790,981,1010,1048),'high_plus':(580,790,1010,1025,1048),
         'all':tuple(sorted(K))}
DAYS={gap:sorted(int(w['days']) for w in rows('lunar_intervals',r.OUT)
                if w['series']=='S2' and int(w['months'])==gap) for gap in (223,358)}


def real_dates():
    north=defaultdict(list)
    listed=sources()
    assert all(set(K.values())<=x for x in listed.values())
    records=[]
    for w in rows('sky'):
        if w['site'] in NORTH:
            north[int(w['k'])].append(w)
    for y,k in sorted(K.items()):
        site_rows=north[k]
        jd=r.jdn(r.ECLIPSES[k])
        assert all(int(w['local_jdn'])==jd for w in site_rows)
        a=[float(w['area']) for w in site_rows]
        if y in SAMPLES['high']:
            assert len(a)==72 and min(a)>.50
        records.append((y,r.ECLIPSES[k],k,jd,(k-r.STARTS[1116])%1655,
                        len(a),min(a),max(a),sum(x>=.5 for x in a)))
    save('witness_sky','year date_tt k local_jdn offset_1116 settings min_area max_area over_half',records)


@lru_cache(maxsize=None)
def placements(anchor,phase):
    steps=r.RULES[phase]*5
    origins=tuple(accumulate(steps,initial=anchor-N))
    assert origins[-1]==anchor
    events={}
    for year,k in K.items():
        events[year]=tuple((i,k-b) for i,b in enumerate(origins[:-1]) if k-b in FIG)
    return events


def errors(anchor,phase,reading,durations):
    steps=r.RULES[phase]*5
    stop=r.jdn(r.ECLIPSES[anchor])
    out={}
    for y,possibilities in placements(anchor,phase).items():
        values=set()
        for i,m in possibilities:
            col,d,_=r.STATIONS[m]
            if reading=='Guthe':
                d=int(G[col-1]['upper_edited'])
            if m==steps[i]:
                d=durations[i]
            values.add(stop-sum(durations[i:])+d-r.jdn(r.ECLIPSES[K[y]]))
        out[y]=tuple(sorted(values))
    return out


def shifts(err,years,tol):
    return sorted(set.intersection(*({-d+i for d in err[y] for i in range(-tol,tol+1)} for y in years)))


def span(err,years):
    """Smallest spread of signed errors. Choosing among overlaps is allowed."""
    return min((max(v)-min(v) for v in product(*(err[y] for y in years))),default=None)


def timing():
    result,controls,details=[],[],[]
    for y,phase,reading in product((1083,1116),MIX,('figure','Guthe')):
        a=r.STARTS[y]
        steps=r.RULES[phase]*5
        for s,l in product(DAYS[223],DAYS[358]):
            times=tuple(s if m==223 else l for m in steps)
            err=errors(a,phase,reading,times)
            details.append((y,phase,reading,s,l,*(text(err[q]) for q in sorted(K))))
            for name,years in SAMPLES.items():
                width=span(err,years)
                limits=[shifts(err,years,i) for i in range(3)]
                assert all(bool(v)==(width is not None and width<=2*i) for i,v in enumerate(limits))
                result.append((y,phase,reading,s,l,4*l+s,name,width,*map(text,limits)))
        # Relax a single duration of the rounded clock by one supported day.
        times=tuple(6585 if m==223 else 10572 for m in steps)
        for ii,m in enumerate(steps):
            for v in DAYS[m]:
                if abs(v-times[ii])!=1:
                    continue
                corrected=times[:ii]+(v,)+times[ii+1:]
                err=errors(a,phase,reading,corrected)
                for name,years in SAMPLES.items():
                    success=shifts(err,years,1)
                    if success:
                        controls.append((y,phase,reading,name,ii+1,m,times[ii],v,text(success),
                                         *(text(err[q]) for q in sorted(K))))
    columns=text(sorted(K))
    save('witness_errors','anchor phase reading short long '+columns,details)
    save('witness_tests','anchor phase reading short long cycle sample spread shifts_exact shifts_one shifts_two',result)
    save('witness_relaxation','anchor phase reading sample step length from_days to_days shifts_one '+columns,controls)
    for name in SAMPLES:
        good=[w for w in result if w[0]==1116 and w[6]==name and w[9]]
        print('Any shift within one',name,len(good),sorted(set(w[1] for w in good)))
    print('One-step alternatives',len(controls))


if __name__=='__main__':
    real_dates()
    timing()


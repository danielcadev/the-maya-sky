"""Temporal and geographic transfer of the Copán test on the same lunar geometry."""
from bisect import bisect_right
from collections import Counter, defaultdict
from itertools import combinations
from math import floor

from calendar_evidence import ordinal
from copan_503 import A, HEADS, TAILS
from copan_endpoints import FORMS
from copan_transfer import FIRST, LAST, FIXED, LO
from role_bands import names
from role_copan import SRC, SITE, altitude
from role_evidence import DATA, OUT, SELECT, DAY, sky, r, save, text

SITES={'Copan':SITE,**sky.NORTH}
SAMPLES=('any0','any3','greatest0')
PERIODS={'0301-0802':(FIRST,LAST),**{p:r.window(p) for p in ('0803-1150','1151-1500','1501-1900')}}
# The full moon after the 22 December 1900 new moon is beyond the catalog.
PERIODS['1501-1900']=(PERIODS['1501-1900'][0],max(r.MONTHS)-1)
MONTHS={int(w['k']):w for w in sky.rows('lunar',DATA) if w['type'][0] in 'PT'}
EDITED=names('edited')


def estimate():
    raw=sky.rows('moon',SRC)+sky.rows('late_moon',SRC)
    assert len(raw)==len(MONTHS)*5==12400
    groups=defaultdict(list)
    for w in raw:
        groups[int(w['k'])].append(w)
    assert MONTHS.keys()==groups.keys()
    obs,dates,report=defaultdict(set),defaultdict(dict),[]
    for k,points in sorted(groups.items()):
        assert [int(q['point']) for q in points]==[-2,-1,0,1,2]
        error=max(abs(float(q['altitude'])-altitude(q,0)) for q in points)
        assert error<.001
        event=MONTHS[k]
        rotation=float(event['delta_t'])
        for place,site in SITES.items():
            alts=[altitude(q,rotation-float(q['tdb_minus_ut']),site) for q in points]
            day=floor(float(points[2]['jd_tt'])-rotation/86400+site[1]/360+.5)
            dates[place][k]=day
            for tag,ok in zip(SAMPLES,(max(alts)>0,max(alts)>3,alts[2]>0)):
                if ok:
                    obs[place,tag].add(k)
            report.append((k,event['date_tt'],place,day,*(round(t,6) for t in alts),
                           round(error,9) if place=='Copan' else ''))
    save('transfer_lunar_sky','k tt site local_jdn start early greatest late end copan_direct_max_error',report)
    return obs,dates


def screen(obs,dates):
    summary,cases=[],[]
    for site in SITES:
        days=dates[site]
        for sample in SAMPLES:
            # Extra continuous spans check sensitivity to censoring at period boundaries.
            domains={**PERIODS, '0803-1900':(PERIODS['0803-1150'][0],PERIODS['1501-1900'][1]),
                     '0301-1900':(FIRST,PERIODS['1501-1900'][1])}
            for label,(lo,hi) in domains.items():
                pool=sorted(k for k in obs[site,sample] if lo<=k<=hi)
                origins={k:{a-k for a in pool[i+1:bisect_right(pool,k+405)]}
                         for i,k in enumerate(pool) if k+405<=hi}
                for name in FORMS:
                    w=SELECT[name]
                    covered={k for k,v in origins.items() if v<=w}
                    for side,positions in [('first',HEADS[name]),('last',TAILS[name])]:
                        occupied={k for k,v in origins.items() if positions<=v}
                        joined=covered&occupied
                        fit=0
                        for k in sorted(joined):
                            hits=origins[k]
                            residuals=[days[k+m]-days[k]-DAY[m] for m in hits]
                            fit+=max(residuals)-min(residuals)<=2
                            names_ok=[sum((days[k+m]-g+ordinal(4,'Ahau')-EDITED[m])%260<3 for m in hits)
                                      for g in (584286,584285,584283)]
                            cases.append((label,site,sample,name,side,k,MONTHS[k]['date_tt'],days[k],len(hits),
                                          min(residuals),max(residuals),int(23 in hits),
                                          days[k+23]-days[k] if 23 in hits else '',*names_ok,text(sorted(hits))))
                        summary.append((label,site,sample,name,side,len(pool),len(origins),len(covered),
                                        len(occupied),len(joined),fit,text(sorted(joined))))
    save('transfer_lunar_shapes','period site sample selection end events origins all_covered nine_present '
         'both span_at_most_two origins_k',summary)
    save('transfer_lunar_cases','period site sample selection end origin_k origin_tt local_jdn hits min_error '
         'max_error at23 days23 names584286 names584285 names584283 lags',cases)


def rules(obs):
    early=sorted(k for k in obs['Copan','any0'] if k+405<LO)
    assert len(early)==250 and FIRST in early and A in early
    special=[FIRST,A,r.STARTS[1083],r.STARTS[1116]]
    results,comparisons=[],[]
    for period,(lo,hi) in PERIODS.items():
        if lo<=LAST:
            continue
        anchors=[k for k in special if k+405<lo]
        for sample in SAMPLES:
            target={k for k in obs['Copan',sample] if lo<=k<=hi}
            for name in FORMS:
                forecasts={}
                for model in FIXED:
                    step=int(model)
                    good=Counter(k%step for k in target)
                    months=Counter(k%step for k in range(lo,hi+1))
                    # Retention makes the long-run warning set periodic.
                    for a in sorted(set(early+anchors)):
                        allowed={(a+m)%step for m in SELECT[name]}
                        hits=sum(good[z] for z in allowed)
                        n=sum(months[z] for z in allowed)
                        forecasts[a,model]=(hits,n)
                        if a in anchors:
                            results.append((period,sample,name,a,model,len(target),hits,n,
                                            len(target)-hits,n-hits,round(100*hits/n,6)))
                for i,j in combinations(FIXED,2):
                    z=[]
                    for a in early:
                        x,n=forecasts[a,i]
                        y,b=forecasts[a,j]
                        z.append((x-y,x*b-y*n))
                    comparisons.append((period,sample,name,i,j,len(z),sum(d>0 for d,g in z),
                                        sum(d==0 for d,g in z),sum(d<0 for d,g in z),
                                        sum(d>0 and g>0 for d,g in z),sum(d<0 and g<0 for d,g in z)))
    save('transfer_lunar_scores','period sample selection origin_k rule events hits warnings missed unmatched '
         'hits_per100',results)
    save('transfer_lunar_comparison','period sample selection a b origins more tied fewer a_both b_both',comparisons)


def run():
    obs,dates=estimate()
    screen(obs,dates)
    rules(obs)
    print('Lunar transfer checked at five locations across 2,480 umbral events.')


if __name__=='__main__':
    run()

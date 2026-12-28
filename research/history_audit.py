"""Audit two published figures as distinct derived lists, never as observations."""
from collections import Counter, defaultdict
from prepare_restarts import jdn
import pilot as p


def audit(r):
    lo,hi=r.window(r.EARLY)
    source=p.rows('restarts/figure2_columns.csv')
    printed=[(i,j,d) for i,row in enumerate(source,1) for j,d in enumerate(row,1) if d]
    repeat=Counter(d for i,j,d in printed)
    a2, f2, exact=[],set(),set()
    solar={jdn(date):k for k,date in r.ECLIPSES.items()}
    for row,col,date in printed:
        t=jdn(date)
        near=min(solar,key=lambda d:abs(d-t))
        k=solar[near]
        ok=abs(near-t)<=1
        if ok:
            f2.add(k)
        if t==near:
            exact.add(k)
        a2.append((row,col,date,repeat[date],k,r.ECLIPSES[k],near-t,int(ok)))
    r.save('figure2_audit','row column printed multiplicity nearest_k nearest_TD TD_minus_printed accepted',a2)

    columns,items,panels=[],[],defaultdict(set)
    rows=p.rows('restarts/figure9_histories.csv')
    for year,anchor in r.STARTS.items():
        records=[row for row in rows if int(row[0])==year]
        gaps=[int(s) for _,_,s,_ in records[1:]]
        phases=[m for m,g in r.MIX.items()
                if all(n==g[(-1-i)%len(g)] for i,n in enumerate(reversed(gaps)))]
        assert len(phases)==1,(year,phases)
        base=anchor-sum(gaps)
        for pos,(_,label,gap,events) in enumerate(records,1):
            base+=int(gap or 0)
            drift=jdn(label)-jdn(r.MONTHS[base])
            months=list(map(int,events.split()))
            columns.append((year,pos,phases[0],gap,label,base,r.MONTHS[base],drift,len(months)))
            for m in months:
                k=base+m
                kind='base' if m==0 else r.STATIONS.get(m,('','','gap'))[2]
                items.append((year,pos,base,m,kind,k,r.ECLIPSES.get(k,''),int(k in f2)))
                if k in r.ECLIPSES:
                    panels[year].add(k)
        assert base==anchor
    r.save('figure9_columns','panel column phase gap printed_base derived_k new_moon_UT printed_minus_UT listed',columns)
    r.save('figure9_evidence','panel column origin_k month station_kind k eclipse_TD in_fig2',items)
    f9=set.union(*panels.values())
    r.save('source_delta','k date fig2 fig9 '+' '.join(map(str,panels))+' common_period',[
        (k,r.ECLIPSES[k],int(k in f2),int(k in f9),*(int(k in v) for v in panels.values()),int(lo<=k<=hi))
        for k in sorted(f2|f9)])
    pairs=[]
    variants={'fig2':f2,'fig9':f9,'fig2_exact':exact,'intersection':f2&f9,'union':f2|f9}
    for name,ks in {**variants,**panels}.items():
        for sep in (88,176,223,358,405,493,669,1162,1655):
            groups=Counter(k%sep for k in ks)
            pairs.append((name,len(ks),sep,sum(k+sep in ks for k in ks),
                          sum(n*(n-1)//2 for n in groups.values()),sum(n for n in groups.values() if n>1),
                          sum(n==1 for n in groups.values())))
    r.save('source_pairs','list size months exact_pairs multiple_pairs events_with_partner singletons',pairs)
    return {(r.EARLY,name):{k for k in ks if lo<=k<=hi} for name,ks in variants.items()}

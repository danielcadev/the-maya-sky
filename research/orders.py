"""Exact equal-duration order control. No sampling and no fitted parameters."""
from collections import Counter, defaultdict
from itertools import combinations
from math import comb
from hashlib import sha256
import csv
import pilot as p
import restarts as r

N = 5*1655
INSIDE = (1<<N)-2                         # exclude both endpoints
INTENDED = sum(1<<m for m,(_,_,c) in r.STATIONS.items() if c=='I')
MISSING = ((1<<406)-2) ^ INTENDED         # base at month 0 is allowed
PREFIX = {g:INTENDED & ((1<<(g+1))-1) for g in (223,358)}
FAMILIES = ('periodic','blocks','free')
POLICIES = ('retain','replace','agree')


def delta(date):
    if date[:4]>='1000':
        return p.spline(date)
    year,month,day=map(int,date.split('-'))
    leap=int(year%4==0)
    y=year+(sum([31,28+leap,31,30,31,30,31,31,30,31,30,31][:month-1])+day-.5)/(365+leap)
    # Morrison et al., supplementary Table S5, rows 2 and 3, Julian civil calendar.
    if y<400:
        x=(y+100)/500
        return 11557.668+x*(-5822.270+x*(1303.151-503.433*x))
    x=(y-400)/600
    return 6535.116+x*(-5671.519+x*(-298.291+1085.087*x))


def geometry(step=120):
    for k,date,e in sorted(r.catalog_elements()):
        if not '0356'<=date[:4]<='1148':
            continue
        dt=delta(date)
        for site in p.SITES:
            for h,(mag,area,alt,local,flags) in p.peaks(e,site,dt-e[5],step):
                if h==3:
                    yield k,date,site,round(dt,3),round(mag,7),round(area,7),round(alt,5),local,*map(int,flags[1:])


def targets(sky):
    with (r.OUT/'source_delta.csv').open() as f:
        sources=list(csv.DictReader(f))
    lists={name:{int(w['k']) for w in sources if w[name]=='1'} for name in ('fig2','fig9')}
    lists['intersection']=lists['fig2']&lists['fig9']
    lists['union']=lists['fig2']|lists['fig9']
    lists['S5']={w[0] for w in sky}
    lists['linear_area']={w[0] for w in sky if w[-2]}
    lists['linear_magnitude']={w[0] for w in sky if w[-1]}
    return lists


def path(positions):
    """One-based positions of 223 in chronological order, followed by endpoint."""
    base=retain=replace=bad=0
    for step in range(1,26):
        gap=223 if step in positions else 358
        retain |= INTENDED<<base
        replace |= PREFIX[gap]<<base
        bad |= MISSING<<base
        base+=gap
    assert base==N
    return gap,(retain&INSIDE,replace&INSIDE,INSIDE&~bad)


def bits(ks,origin):
    return sum(1<<(k-origin) for k in ks if 0<k-origin<N)


def format_pos(v):
    return ' '.join(map(str,v))


def enumerate_orders(lists):
    # Reuse one forecast mask across all anchors. Preserve exact event identities.
    targets={(y,name):bits(ks,anchor-N) for y,anchor in r.STARTS.items() for name,ks in lists.items()}
    unions={y:bits(set.union(*lists.values()),anchor-N) for y,anchor in r.STARTS.items()}
    grouped=defaultdict(Counter)
    sample={}
    totals=Counter()
    cost={}
    for pos in combinations(range(1,26),5):
        is_block=all((a-1)//5==i for i,a in enumerate(pos))
        periodic=all(b-a==5 for a,b in zip(pos,pos[1:]))
        families=FAMILIES if periodic else FAMILIES[1:] if is_block else FAMILIES[2:]
        totals.update(families)
        final,schedules=path(pos)
        for policy,forecast in zip(POLICIES,schedules):
            n=forecast.bit_count()
            assert n==cost.setdefault((policy,final),n)
            for year,union in unions.items():
                seen=forecast & union
                if not is_block:
                    sample.setdefault((policy,year,final,seen),pos)
                for family in families:
                    grouped[year,policy,family][final,seen]+=1
    assert totals=={'free':comb(25,5),'blocks':5**5,'periodic':5}
    frequencies=[]
    for (year,policy,family),observations in sorted(grouped.items()):
        origin=r.STARTS[year]-N
        for k in sorted(set.union(*lists.values())):
            if origin<k<origin+N:
                bit=1<<(k-origin)
                count=sum(n for (_,seen),n in observations.items() if seen&bit)
                frequencies.append((year,policy,family,k,r.ECLIPSES[k],totals[family],count,
                                    int(0<count<totals[family]),*(int(k in ks) for ks in lists.values())))
    r.save('order_events','end policy family k date orders captures variable '+' '.join(lists),frequencies)
    summaries,histograms,equivalence,witness,missed=[],[],[],[],[]
    for (year,name),events in targets.items():
        start=r.STARTS[year]-N
        head=year,r.MONTHS[start],name
        for j,policy in enumerate(POLICIES):
            for family in FAMILIES:
                observations=grouped[year,policy,family]
                signatures=Counter()
                for (gap,seen),n in observations.items():
                    signatures[gap,seen&events]+=n
                scores=Counter()
                for (gap,hits),n in signatures.items():
                    scores[gap,hits.bit_count()]+=n
                best=max(h for _,h in scores)
                summaries.append((*head,policy,family,events.bit_count(),totals[family],
                    len({h for _,h in signatures}),min(h for _,h in scores),best,
                    sum(n for (_,h),n in scores.items() if h==best),
                    sum(n for (_,h),n in scores.items() if h==events.bit_count())))
                for (gap,h),n in sorted(scores.items()):
                    histograms.append((*head,policy,family,gap,cost[policy,gap],events.bit_count(),h,n))
                for i,m in enumerate(r.MIX,1):
                    pos=tuple(range(i,26,5))
                    gap,masks=path(pos)
                    reference=masks[j]&events
                    size=cost[policy,gap]
                    same=signatures[gap,reference]
                    eligible=sum(n for (g,v),n in signatures.items() if g==gap)
                    equivalence.append((*head,policy,family,m,gap,size,events.bit_count(),reference.bit_count(),
                                        eligible,same))
                    if family!='free':
                        continue
                    for k in sorted(lists[name]):
                        if start<k<start+N and not ((reference>>(k-start))&1):
                            missed.append((*head,policy,m,k,r.ECLIPSES[k]))
                    if name not in ('fig2','fig9','union'):
                        continue
                    alt=next((sample[policy,year,gap,seen] for g,seen in observations
                              if g==gap and seen&events==reference and (policy,year,gap,seen) in sample),None)
                    if alt:
                        other=path(alt)[1][j]
                        assert other&events==reference and other.bit_count()==size
                        witness.append((*head,policy,m,format_pos(pos),format_pos(alt),size,
                                         reference.bit_count(),(other ^ masks[j]).bit_count()))
    base='end first_new_moon target policy '
    r.save('order_summary',base+'family events orders distinct_capture_sets worst_hits best_hits at_best perfect',summaries)
    r.save('order_histogram',base+'family last_gap warnings events hits orders',histograms)
    r.save('order_equivalence',base+'family phase last_gap warnings events hits eligible same_capture_and_last_gap',equivalence)
    r.save('order_examples',base+'phase periodic_short_steps alternative_short_steps warnings hits changed_warning_months',witness)
    r.save('order_misses',base+'phase k eclipse_TD',missed)
    print('Nested order families:',dict(totals),'interior month counts:',cost)


def run():
    r.digest_check()
    digest,file=(p.ROOT/'order_protocol.sha256').read_text().split()
    assert sha256((p.ROOT/file).read_bytes()).hexdigest()==digest
    sky=list(geometry())
    r.save('early_sky','k date site delta_T magnitude area altitude local_jdn half_area linear_area linear_magnitude',sky)
    enumerate_orders(targets(sky))


if __name__=='__main__':
    run()

"""Distinguish a table origin from an intended warning at the same eclipse.

All launch tests use absolute lunation indices. Historical origin claims are
only hypotheses. Astronomical pairing uses the already computed DE441 sky.
"""
from collections import Counter, defaultdict
from itertools import combinations, product, accumulate
from math import comb

import restarts as r
from calendar_corrections import READINGS, datasets
from calendar_evidence import FIG, ordinal, sign_name
from independent_sky import ELEMENTS, HORIZONS, NORTH, SCENARIOS, clocks, rows, save
import pilot
from order_evidence import N, NL, NS, TOTAL
from phase_evidence import K1048, K790, MIX, POLICIES, GRACE, sources, text

START,STOP=r.window('0356-1500')
CHECK=tuple(sorted(k for k,d in r.ECLIPSES.items() if d[:4] in ('0790','0797')))
K797=r.LOOKUP['0797-08-26']
K851=r.LOOKUP['0851-09-28']
K931=r.LOOKUP['0931-06-18']
FOCUS=(K790,K797,K851,K931)
LAUNCHES=FOCUS+(K1048-376,K1048-329)
EXAMINED=CHECK+LAUNCHES[2:]
CRITERIA=('overlap','area25','area50','linear_area','linear_magnitude')
SHIFTS=(-1,0,1)
assert len(CHECK)==4 and K797-K790==88


def launches(a,phase):
    """Enumerate backward, including all candidate earlier starts since 356."""
    k=a
    steps=r.RULES[phase][::-1]
    while k>START:
        for g in steps:
            k-=g
            if k>=START:
                yield k


def multiplicity(distance):
    solutions=[(l,s) for l,s in product(range(NL+1),range(NS+1)) if 358*l+223*s==distance]
    if not solutions:
        return '','',0
    (l,s),=solutions
    return l,s,comb(l+s,s)*comb(NL+NS-l-s,NS-s)


def endpoints():
    """Use the actual columns, separate from what the prose may imply."""
    lists=sources()
    cols=rows('figure9_columns',r.OUT)
    entries=rows('figure9_evidence',r.OUT)
    printed=defaultdict(dict)
    in_panel=defaultdict(set)
    listed=defaultdict(set)
    layout={}
    for w in cols:
        y=int(w['panel'])
        k=int(w['derived_k'])
        layout[y]=w['phase']
        printed[y][k]=int(w['column'])
    for w in entries:
        y=int(w['panel'])
        listed[y,int(w['origin_k'])].add(int(w['month']))
        in_panel[y].add(int(w['k']))
    result,labels=[],[]
    for y,a in r.STARTS.items():
        history={m:set(launches(a,m)) for m in MIX}
        assert all(k==a or k in history[layout[y]] for k in printed[y])
        for k in EXAMINED:
            l,s,t=multiplicity(a-k)
            phases=[m for m in MIX if k in history[m]]
            assert set(phases)=={m for m in MIX if any((k-a-b)%1655==0
                for b in list(accumulate(r.RULES[m],initial=0))[:-1])}
            labels.append((y,r.ECLIPSES[k],r.ECLIPSES[k+405],a-k,l,s,t,text(phases),layout[y],
                           printed[y].get(k,''),int({0,405}<=listed[y,k]),int({k,k+405}<=in_panel[y]),
                           int({k,k+405}<=lists['fig2']),int({k,k+405}<=lists['fig9'])))
        for m in MIX:
            for k in sorted(history[m]):
                result.append((y,m,k,r.MONTHS[k],r.ECLIPSES.get(k,''),r.ECLIPSES.get(k+405,''),
                               int({k,k+405}<=lists['fig2']),int({k,k+405}<=lists['fig9']),
                               int({k,k+405}<=in_panel[y]),printed[y].get(k,''),int({0,405}<=listed[y,k])))
    save('origin_candidates','anchor event end_event distance long_after short_after orders phases displayed_phase '
         'displayed_column both_in_column both_in_panel both_fig2 both_fig9_union',labels)
    save('origin_history','anchor phase k new_moon_ut event end_event both_fig2 both_fig9_union both_in_panel '
         'displayed_column both_in_column',result)


def sky_pairs():
    """An opportunity at two dates can be scored with or without a common site."""
    sky=defaultdict(lambda:defaultdict(set))
    minmax=defaultdict(list)
    details=[]
    samples={}
    assert {k for k in r.ECLIPSES if START<=k<=STOP}<={int(w['k']) for w in rows('tracks')}
    for w in rows('sky'):
        site,k=w['site'],int(w['k'])
        if not START<=k<=STOP or site not in NORTH:
            continue
        c,h=w['curve'],int(w['horizon'])
        for q in CRITERIA:
            if w[q]=='1':
                sky[c,h,q][k].add(site)
        if k in EXAMINED or k-405 in EXAMINED:
            minmax[k].append(float(w['area']))
            samples[k,site,c,h]=float(w['area'])
            assert int(w['local_jdn'])==r.jdn(r.ECLIPSES[k])
    for k in EXAMINED:
        for e in (k,k+405):
            j=r.jdn(r.ECLIPSES[e])
            adj=j-r.jdn(r.ECLIPSES[K790])
            areas=minmax[e]
            details.append((r.ECLIPSES[k],e,r.ECLIPSES[e],e-k,j,j-r.jdn(r.ECLIPSES[k]),
                            sign_name(ordinal(5,'Cib')+adj),len(areas),
                            min(areas,default=''),max(areas,default='')))
    save('origin_dates','first_event k event lunations jdn elapsed_days day_from_790 settings min_area max_area',details)
    compare=[]
    for k in FOCUS:
        for e in (k,k+405):
            values=[]
            elements=ELEMENTS[e]
            for c,dt in clocks(e).items():
                for site in NORTH:
                    for h,(_,area,_,_,_) in pilot.peaks(elements,site,dt-elements[5],60):
                        values.append((area,samples[e,site,c,h]))
            assert len(values)==72 and all((n>=.5)==(j>=.5) for n,j in values)
            compare.append((r.ECLIPSES[k],r.ECLIPSES[e],len(values),sum(n>=.5 for n,j in values),
                            round(min(n for n,j in values),7),round(max(n for n,j in values),7),
                            round(max(abs(n-j) for n,j in values),7)))
    save('origin_sky_check','start_event event settings both_50 min_nasa_area max_nasa_area max_area_difference',compare)
    totals,prior=[],[]
    for c,h,q in product(SCENARIOS,HORIZONS,CRITERIA):
        flags=sky[c,h,q]
        first={k for k in flags if START<=k<=STOP-405}
        for g in (223,358,405):
            pairs={k for k in first if k+g in flags}
            same={k for k in pairs if flags[k]&flags[k+g]}
            totals.append((c,h,q,g,STOP-405-START+1,len(first),len(pairs),len(same),
                           text(r.ECLIPSES[k] for k in sorted(pairs))))
        for y,a in r.STARTS.items():
            for m in MIX:
                seq=list(launches(a,m))
                both=sorted(k for k in seq if k in flags and k+405 in flags)
                same=[k for k in both if flags[k]&flags[k+405]]
                prior.append((c,h,q,y,m,len(seq),len(both),len(same),text(r.ECLIPSES[k] for k in both),
                              text(r.ECLIPSES[k] for k in same)))
    save('origin_baseline','curve horizon criterion lag eligible_months first_hits region_pairs same_site_pairs start_dates',totals)
    save('origin_pairs','curve horizon criterion anchor phase earlier_starts region_pairs same_site_pairs '
         'start_dates same_site_dates',prior)


def edge_codes(y):
    """Forward day masks from the earliest epoch, in a single integer per edge."""
    terminal=r.STARTS[y]
    a=terminal-N
    j0=r.jdn(r.ECLIPSES[terminal])-NL*10572-NS*6585
    required=datasets()['union'] if y in (1083,1116) else {}
    index={k:i for i,k in enumerate(sorted(required))}
    width=len(index)
    blocks={}
    for l,s,g in product(range(NL+1),range(NS+1),(223,358)):
        origin=a+358*l+223*s
        day=j0+10572*l+6585*s
        duration=r.CLOCKS['rounded'][g]
        flags=0
        for m in FIG:
            k=origin+m
            if k not in index:
                continue
            bit=1<<index[k]
            flags|=bit
            for i,(name,reading) in enumerate(READINGS.items()):
                center=day+(duration if m==g else reading[m])
                for t,shift in enumerate(SHIFTS):
                    if abs(center+shift-required[k])<=1:
                        flags|=bit<<((3*i+t+1)*width)
        conditions=tuple(int((K1048-origin in FIG) and (K1048-origin<=g+GRACE[p])) for p in POLICIES)
        blocks[l,s,g]=(origin,flags,sum(n<<i for i,n in enumerate(conditions)))
    return blocks,width


def launch_counts():
    out=[]
    joint=[]
    for y,a in r.STARTS.items():
        blocks,width=edge_codes(y)
        mask=(1<<width)-1
        counts=defaultdict(Counter)
        subsets=defaultdict(Counter)
        for short in combinations(range(1,26),NS):
            l=s=flags=hits=0
            marked=[]
            for i in range(1,26):
                gap=223 if i in short else 358
                origin,dates,cover=blocks[l,s,gap]
                if origin in EXAMINED:
                    marked.append(origin)
                flags|=dates
                hits|=cover
                s+=gap==223
                l+=gap==358
            assert len(set(marked)&set(CHECK))<=1
            # One short in each aligned block, versus the same position in all five.
            aligned=all((x-1)//5==j for j,x in enumerate(short))
            cyclic=all(x==short[0]+j*5 for j,x in enumerate(short))
            passed=[]
            if width:
                passed=[(flags>>(i*width))&mask==mask for i in range(7)]
            freq=['orders']
            if aligned:
                freq.append('aligned')
            if cyclic:
                freq.append('cyclic')
            if K1048<a:
                freq.extend(p for i,p in enumerate(POLICIES) if hits&(1<<i))
            if width:
                if passed[0]:
                    freq.append('all_month')
                for i,name in enumerate(READINGS):
                    if any(passed[1+3*i:4+3*i]):
                        freq.append(name)
                    if passed[2+3*i]:
                        freq.append(name+'_zero')
            tag=sum(1<<i for i,k in enumerate(LAUNCHES) if k in marked)
            subsets[tag].update(freq)
            for k in [None]+marked:
                counts[k].update(freq)
        full=counts[None]
        assert (full['orders'],full['cyclic'],full['aligned'])==(TOTAL,5,3125)
        if width:
            for w in rows('fixed_distinct'):
                if w['sample']=='union' and int(w['anchor'])==y:
                    assert int(w['monthly_orders'])==full['all_month']
                    assert int(w['distinct_orders'])==full[w['reading']]
                    assert int(w['zero'])==full[w['reading']+'_zero']
        for tag in range(1<<len(LAUNCHES)):
            c=sum((v for key,v in subsets.items() if key&tag==tag),Counter())
            wanted=[int(r.ECLIPSES[k][:4]) for i,k in enumerate(LAUNCHES) if tag&(1<<i)]
            joint.append((y,text(wanted),c['orders'],c['cyclic'],c['aligned'],
                         *(c[p] if K1048<a else '' for p in POLICIES),
                         *(c[q] if width else '' for q in ['all_month','figure','figure_zero','Guthe','Guthe_zero'])))
        for k in [None]+list(EXAMINED):
            c=counts[k]
            if k is not None:
                assert c['orders']==multiplicity(a-k)[-1]
                assert c['cyclic']==sum(k in launches(a,m) for m in MIX)
            out.append((y,r.ECLIPSES[k] if k else 'unrestricted',c['orders'],c['cyclic'],c['aligned'],
                     *(c[p] if K1048<a else '' for p in POLICIES),
                     *(c[q] if width else '' for q in ['all_month','figure','figure_zero','Guthe','Guthe_zero'])))
    cols=' orders cyclic aligned retain_1048 replace_1048 through18_1048 months_90 figure_90 figure_90_zero Guthe_90 Guthe_90_zero'
    save('origin_counts','anchor required_launch'+cols,out)
    save('origin_joint','anchor required_years'+cols,joint)


if __name__=='__main__':
    endpoints()
    sky_pairs()
    launch_counts()
    print('Checked the 790 and 797 predecessors, the 405-month endpoints and the 1048 intersections')


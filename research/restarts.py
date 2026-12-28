"""Repeated eclipse-table schedules. All absolute time joins use NASA lunation k."""
from collections import defaultdict, Counter
from itertools import combinations
import csv
import sys
import hashlib

import pilot as p
from prepare_restarts import jdn

DATA = p.DATA / 'restarts'
OUT = p.OUT / 'restarts'
RULES = {'405': (405,), '358': (358,), '223': (223,)}
MIX = {f'M{i+1}': (358,)*i + (223,) + (358,)*(4-i) for i in range(5)}
RULES.update(MIX)
MASKS = ('intended', 'all')
POLICIES = ('retain', 'replace')
STATIONS, _ = p.load()
MONTHS = {int(k): d for k,d,_ in p.rows('restarts/new_moons.csv')}
ECLIPSES = {int(k): d for k,d,*_ in p.rows('restarts/eclipses.csv')}
LOOKUP = {d:k for k,d in ECLIPSES.items()}
STARTS = {int(date[:4]): LOOKUP[date] for date in p.BASES}
MAIN, LATE, EARLY = '1151-1500','1501-1900','0356-1042'
CLOCKS = {
    'literal': {m:STATIONS[m][1] for m in (223,358,405)},
    'rounded': {223:6585, 358:10572, 405:11960},
    'mean': None,
}


def window(label):
    a,b = label.split('-')
    months = [k for k,d in MONTHS.items() if a<=d[:4]<=b]
    return min(months),max(months)


def save(name,header,records):
    OUT.mkdir(parents=True,exist_ok=True)
    with (OUT/(name+'.csv')).open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(header.split())
        w.writerows(records)


def digest_check():
    for index in ('restart_protocol.sha256','restart_inputs.sha256'):
        for line in (p.ROOT/index).read_text().splitlines():
            digest,name=line.split()
            if hashlib.sha256((p.ROOT/name).read_bytes()).hexdigest()!=digest:
                raise ValueError('Input changed: '+name)


def issue(anchor,rule,mask,policy,lo,hi,clock='literal'):
    """Yield (target k, proposed JDN, origin k, column) for each publication of an alert.

    Negative cycles extend the same periodic sequence backwards from the anchor.
    An earlier table may still have active alerts at the left evaluation boundary.
    """
    gaps=RULES[rule]
    cycle=sum(gaps)
    lengths=CLOCKS[clock] or CLOCKS['literal']
    day_cycle=sum(lengths[g] for g in gaps)
    j0=jdn(ECLIPSES[anchor])
    for block in range((lo-anchor-405)//cycle,(hi-anchor)//cycle+1):
        base=anchor+block*cycle
        day=j0+block*day_cycle
        for gap in gaps:
            for month,(col,days,kind) in STATIONS.items():
                if mask=='intended' and kind!='I':
                    continue
                if policy=='replace' and month>gap:
                    break
                k=base+month
                if lo<=k<=hi:
                    predicted=day+(lengths[gap] if month==gap else days)
                    if clock=='mean':
                        predicted=j0+round((k-anchor)*29.53059)
                    yield k,predicted,base,col
            base+=gap
            day+=lengths[gap]


def counts(anchor,mask,policy,lo,hi):
    return {r:Counter(x[0] for x in issue(anchor,r,mask,policy,lo,hi)) for r in RULES}


def catalog_elements():
    for name in ['restarts/extra_elements.csv','nasa.csv','transfer.csv']:
        for date,k,*values in p.rows(name):
            if name=='transfer.csv':
                values=values[1:]
            assert ECLIPSES[int(k)]==date
            yield int(k),date,tuple(map(float,values))


def local_sky(step=120):
    """Compute independently of the schedules. A site must qualify at its own peak."""
    rows=[]
    for k,date,e in catalog_elements():
        year=int(date[:4])
        if year<1151:
            continue
        for curve in (('S5','NASA') if year<=1500 else ('NASA',)):
            shift=p.spline(date)-e[5] if curve=='S5' else 0
            for site in p.SITES:
                for h,(mag,area,alt,local,flags) in p.peaks(e,site,shift,step):
                    if curve=='NASA' and h!=3:
                        continue
                    rows.append((k,date,curve,h,site,round(mag,7),round(area,7),round(alt,5),
                                 local,int(flags[1])))
    return sorted(rows)


def targets(sky):
    result=defaultdict(set)
    days=defaultdict(set)
    for k,date,curve,h,site,mag,area,alt,local,half in sky:
        if date[:4]>'1500':
            result[LATE,'NASA'].add(k)
        elif curve=='NASA':
            result[MAIN,'NASA'].add(k)
        elif h!=3:
            result[MAIN,f'horizon{h}'].add(k)
        else:
            result[MAIN,'primary'].add(k)
            result[MAIN,site].add(k)
            days[k].add(local)
            if half:
                result[MAIN,'area50'].add(k)
    for period in (MAIN,LATE):
        lo,hi=window(period)
        result[period,'world']={k for k in ECLIPSES if lo<=k<=hi}
    return result,days


def structure():
    offsets=[]
    seams=[]
    for mask in MASKS:
        S={m for m,(_,_,c) in STATIONS.items() if mask=='all' or c=='I'}
        for gap in (223,358,405):
            tail={m-gap for m in S if m>gap}
            new={m for m in S if m<=405-gap}
            for m in sorted(tail|new):
                def day(length):
                    return STATIONS[m+gap][1]-length-STATIONS[m][1] if m in tail&new else ''
                seams.append((mask,gap,m,int(m in tail),int(m in new),
                              day(CLOCKS['literal'][gap]),day(CLOCKS['rounded'][gap])))
        for policy in POLICIES:
            anchor=STARTS[1083]
            sets=counts(anchor,mask,policy,anchor+1,anchor+1655)
            for m in range(1,1656):
                flags=[int(anchor+m in sets[r]) for r in MIX]
                if any(flags):
                    offsets.append((mask,policy,m,*flags,sum(flags),int(sum(flags)<5)))
    save('seams','mask gap month_after_reset old_alert new_alert old_minus_new_literal_days old_minus_new_rounded_days',seams)
    save('phase_offsets','mask policy offset M1 M2 M3 M4 M5 phase_count informative',offsets)


def score(scenarios):
    totals,contrasts,details,eras,phase_stats=[],[],[],[],[]
    for period in (MAIN,LATE,EARLY):
        lo,hi=window(period)
        cases={s:t for (q,s),t in scenarios.items() if q==period}
        if not cases:
            continue
        for start,anchor in STARTS.items():
            for mask in MASKS:
                for policy in POLICIES:
                    panel=counts(anchor,mask,policy,lo,hi)
                    alerts={r:set(c) for r,c in panel.items()}
                    budget=min(map(len,alerts.values()))
                    for scenario,t in sorted(cases.items()):
                        assert t and min(t)>=lo and max(t)<=hi
                        head=(period,scenario,start,mask,policy)
                        flags={r:t & a for r,a in alerts.items()}
                        signatures=Counter(tuple(int(k in flags[r]) for r in MIX) for k in t)
                        informative=sum(n for key,n in signatures.items() if 0<sum(key)<5)
                        groups=len({frozenset(flags[r]) for r in MIX})
                        phase_stats.append((*head,len(t),informative,groups,
                                            len(set.union(*(alerts[r] for r in MIX))-
                                                set.intersection(*(alerts[r] for r in MIX)))))
                        for r,c in panel.items():
                            n=len(c)
                            hits=len(flags[r])
                            totals.append((*head,r,len(t),sum(c.values()),sum(c.values())-n,n,
                                           hits,len(t)-hits,n-hits,round(100*hits/n,5),
                                           round(100*hits/len(t),5),budget,round(budget*hits/n,6)))
                        for a,b in combinations(RULES,2):
                            x,y=flags[a],flags[b]
                            contrasts.append((*head,a,b,len(x-y),len(y-x),len(x&y),len(t-x-y),
                                              len(alerts[b])-len(alerts[a]),len(y)-len(x),
                                              round(budget*(len(y)/len(alerts[b])-len(x)/len(alerts[a])),6)))
                        if scenario in ['primary','NASA','fig2','fig9'] and mask=='intended':
                            for k in sorted(t):
                                bits=[int(k in flags[r]) for r in RULES]
                                details.append((*head,k,ECLIPSES[k],*bits,int(0<sum(bits[3:])<5)))
                            if period!=EARLY:
                                for year in range(int(period[:4]),int(period[-4:])+1,50):
                                    block={k for k in t if year<=int(MONTHS[k][:4])<year+50}
                                    eras.append((*head,year,year+49,len(block),*(len(block & flags[r]) for r in RULES)))
    prefix='period target start mask policy '
    save('scores',prefix+'rule events issued duplicates warnings hits missed unmatched hits_per_100 recall_pct budget expected_at_budget',totals)
    save('pairs',prefix+'A B only_A only_B both neither warning_change_B_minus_A hit_change_B_minus_A expected_change_B_minus_A',contrasts)
    save('phase_test',prefix+'events informative_events distinct_capture_sets variable_warning_months',phase_stats)
    save('events',prefix+'k date '+' '.join(RULES)+' phase_sensitive',details)
    save('by_era',prefix+'first_year last_year events '+' '.join(RULES),eras)


def calendar(days):
    lo,hi=window(MAIN)
    totals,details=[],[]
    for start,anchor in STARTS.items():
        for policy in POLICIES:
            for clock in CLOCKS:
                for rule in RULES:
                    centers=defaultdict(set)
                    for k,j,base,col in issue(anchor,rule,'intended',policy,lo,hi,clock):
                        centers[k].add(j)
                    for shift in (0,-1,1):
                        errors={k:min(abs(d-(j+shift)) for d in days[k] for j in centers[k])
                                for k in days.keys() & centers.keys()}
                        for tolerance in (0,1,2):
                            cost=sum(len({d+shift+a for d in v for a in range(-tolerance,tolerance+1)})
                                     for v in centers.values())
                            hits=sum(dist<=tolerance for dist in errors.values())
                            totals.append((start,policy,clock,rule,shift,tolerance,len(days),len(centers),
                                           len(errors),hits,len(errors)-hits,cost,round(100*hits/cost,6)))
                    if start in (1083,1116) and policy=='retain':
                        for k in sorted(days):
                            errors=sorted({j-d for j in centers.get(k,()) for d in days[k]})
                            details.append((start,clock,rule,k,ECLIPSES[k],' '.join(map(str,errors)),
                                            int(any(abs(v)<=1 for v in errors))))
    save('daily','start policy clock rule anchor_offset tolerance events warnings month_hits day_hits lost_to_date unique_warning_days hits_per_100_days',totals)
    save('daily_events','start clock rule k date forecast_minus_local_days within_one_day',details)


def comper():
    # A table snapshot uses the last start in force on 1 July 1500, including month 0.
    stop=max(k for k,d in MONTHS.items() if d<='1500-07-01')
    expected={1083:[25,56,39,56],1116:[25,56,45,56]}
    out=[]
    for start in expected:
        for i,r in enumerate(('405','358','223','M5')):
            k=STARTS[start]
            j=0
            while k+RULES[r][j%len(RULES[r])]<=stop:
                k+=RULES[r][j%len(RULES[r])]
                j+=1
            alerts={k}|{k+m for m,(_,_,c) in STATIONS.items() if c=='I'}
            hits=len(alerts & ECLIPSES.keys())
            out.append((start,r,k,MONTHS[k],len(alerts),expected[start][i],hits,hits-expected[start][i]))
    save('world_snapshot','start rule active_k active_new_moon alerts published calculated difference',out)


def run():
    from history_audit import audit
    digest_check()
    structure()
    comper()
    sky=local_sky()
    save('local_sky','k date curve horizon site magnitude area altitude local_jdn half_area',sky)
    scenarios,days=targets(sky)
    scenarios.update(audit(sys.modules[__name__]))
    score(scenarios)
    calendar(days)
    print('Distinct events by scenario:',{k:len(v) for k,v in scenarios.items()})


if __name__=='__main__':
    run()

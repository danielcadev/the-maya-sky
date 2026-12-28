"""An exhaustive control over floor calendars, independent of the station mask."""
from collections import defaultdict
from fractions import Fraction
from itertools import combinations
from math import ceil,floor,gcd

from independent_sky import rows,save,NORTH
import restarts as r

REF=r.LOOKUP['0931-06-18']
BASE=r.jdn(r.ECLIPSES[REF])


def families():
    # The reference day stays fixed, including in the ±1 controls.
    targets=rows('route_targets')
    table=[]
    exact=[]
    for label in ('four','eleven','all'):
        data=sorted((int(w['month']),int(w['days']),w['event_tt']) for w in targets
                    if w['fit']=='1' or (label!='four' and w['extra']=='1') or label=='all')
        for tol in (0,1):
            low,high=(Fraction(29),'',''),(Fraction(30),'','')
            for (a,t,e),(b,u,f) in combinations(data,2):
                margin=1+tol*((a!=0)+(b!=0))
                low=max(low,(Fraction(u-t-margin,b-a),e,f))
                high=min(high,(Fraction(u-t+margin,b-a),e,f))
            periods=[]
            positions=0
            for q in range(1,406):
                for p in range(floor(low[0]*q)+1,ceil(high[0]*q)):
                    if gcd(p,q)!=1:
                        continue
                    left=max((t-tol*(n!=0))*q-n*p for n,t,_ in data)
                    right=min((t+1+tol*(n!=0))*q-n*p for n,t,_ in data)-1
                    assert 0<=left<=right<q
                    positions+=right-left+1
                    periods.append(f'{p}/{q}')
                    if label=='eleven' and tol==0:
                        for b in range(left,right+1):
                            assert all((p*n+b)//q==t for n,t,_ in data)
                            exact.append((p,q,b))
            table.append((label,len(data),tol,*low,*high,len(periods),positions,' '.join(periods)))
    save('clock_limits','sample dates tolerance strict_lower low_first low_last strict_upper high_first high_last '
         'reduced_periods distinct_clocks ratios',table)
    print('Clock counts',[(w[0],w[2],w[9],w[10]) for w in table])
    return exact


def score(clocks):
    primary=defaultdict(list)
    any_horizon=defaultdict(list)
    for w in rows('sky'):
        if w['site'] in NORTH:
            k=int(w['k'])
            any_horizon[k].append(w)
            if w['curve']=='S5' and w['horizon']=='3':
                primary[k].append(w)
    for w in any_horizon.values():
        if len({v['local_jdn'] for v in w})>1:
            raise ValueError('Check disagreement in northern peak dates')
    tests=[('early',356,789),('late',1151,1500)]
    errors_by_k={}
    results=[]
    text=lambda x:' '.join(map(str,x))
    for era,start,end in tests:
        for k,values in primary.items():
            if start<=int(r.MONTHS[k][:4])<=end:
                peak=int(values[0]['local_jdn'])
                errors=[BASE+(p*(k-REF)+b)//q-peak for p,q,b in clocks]
                errors_by_k[k]=(era,k,r.ECLIPSES[k],peak,len(values),max(float(v['area']) for v in values),
                                *(int(any(v[cut]=='1' for v in values)) for cut in ('area25','area50')),
                                text(errors))
        for rule in ('overlap','area25','area50'):
            selection=[k for k,w in errors_by_k.items()
                       if w[0]==era and any(v[rule]=='1' for v in primary[k])]
            for i,(p,q,b) in enumerate(clocks):
                errs=[int(errors_by_k[k][-1].split()[i]) for k in selection]
                results.append((i,p,q,b,era,rule,len(errs),errs.count(0),sum(abs(x)<=1 for x in errs),
                                min(errs),max(errs),sum(errs)))
    save('clock_transfer','clock days months b era rule targets exact within_one low high signed_sum',results)
    save('clock_dates','era k global_tt local_jdn sites max_area area25 area50 errors_by_clock',
         [errors_by_k[k] for k in sorted(errors_by_k)])
    positive={int(w['k']) for w in rows('bessel_phase')
              if w['criterion']=='0.0' and w['status']=='yes' and w['site'] in NORTH}
    work=[]
    for w in rows('phase_catalog'):
        if w['anchor'] not in ('1083','1116') or w['policy']!='retain':
            continue
        k=int(w['k'])
        dates=[BASE+(p*(k-REF)+b)//q for p,q,b in clocks]
        vals=any_horizon[k]
        peak=int(vals[0]['local_jdn']) if vals else None
        assert bool(vals)==(k in positive)
        work.append((w['anchor'],w['offset'],w['phases'],k,w['eclipse_tt'],int(k in positive),
                     len(vals),peak or '',int(dates[0]!=dates[1]),max(dates)-min(dates),text(dates),
                     text(z-peak for z in dates) if peak else ''))
    save('clock_eight','anchor offset phases k global_tt north settings local_jdn differ_49 spread dates_by_clock '
         'errors_by_clock',work)
    print('Exact eleven clocks',len(clocks),'eight offsets',len(work),
          'different',sum(w[8] for w in work),'north',sum(w[5] for w in work))
    for row in work:
        if row[5]:
            print('North',row[:2],row[4],row[8:10],set(row[-1].split()))


if __name__=='__main__':
    fits=families()
    assert fits[:2]==[(1447,49,6),(1447,49,7)]
    score(fits)

"""Project a real affine clock through integer day labels and count forced dates."""

from collections import Counter
from itertools import combinations,product
from math import gcd
from fractions import Fraction
from independent_sky import rows,save,NORTH
import restarts as r

K=-11766
LAGS=(1450,376,329)
FLAGS=('inconsistent','ambiguous','correct','wrong')


def limits(points):
    # Open bounds on the slope. Inputs increase in month order.
    lp,lq,hp,hq=29,1,30,1
    for (i,d),(j,e) in combinations(points,2):
        t=e-d
        n=j-i
        if (t-1)*lq>lp*n:
            lp,lq=t-1,n
        if (t+1)*hq<hp*n:
            hp,hq=t+1,n
    if lp*hq<hp*lq:
        return lp,lq,hp,hq


def project(triple,k):
    rng=limits(triple)
    if not rng:
        return None
    lp,lq,hp,hq=rng
    low=max(d+(k-i)*lp//lq for i,d in triple)
    # Largest attainable integer is ceil(supremum) - 1.
    high=min(d+1+((k-i)*hp-1)//hq for i,d in triple)
    assert low<=high
    return low,high


def classify(interval,j):
    if interval is None:
        return 'inconsistent'
    a,b=interval
    if a!=b:
        return 'ambiguous'
    return 'correct' if a==j else 'wrong'


def case(north):
    t=north[K]
    earlier=[(K-n,north[K-n]) for n in LAGS]
    result=[]
    for size in (2,3):
        for subset in combinations(earlier,size):
            for shifts in product(range(-1,2),repeat=size):
                triple=[(i,d+s) for (i,d),s in zip(subset,shifts)]
                projected=project(triple,K)
                a,b=('', '') if not projected else (projected[0]-t,projected[1]-t)
                result.append((' '.join(r.ECLIPSES[i] for i,d in subset),' '.join(map(str,shifts)),
                               a,b,classify(projected,t)))
                if projected:
                    for z in (projected[0]-1,projected[0],projected[1],projected[1]+1):
                        assert bool(limits(triple+[(K,z)]))==(projected[0]<=z<=projected[1])
    save('date_1048','dates changes first_error last_error outcome',result)
    print('Exact inputs',[(s,a,b) for s,e,a,b,c in result if set(e.split())=={'0'}])


def dropped():
    out=[]
    for label in ('four','eleven'):
        points=sorted((int(w['month']),int(w['days'])) for w in rows('route_targets')
                      if w['fit']=='1' or (label=='eleven' and w['extra']=='1'))
        for drop in [None]+[x for x in points if x[0]!=0]:
            used=[w for w in points if w!=drop]
            lp,lq,hp,hq=limits(used)
            ratios=clocks=small=0
            for q in range(1,406):
                for p in range(q*lp//lq+1,(q*hp-1)//hq+1):
                    if gcd(p,q)!=1:
                        continue
                    count=min((d+1)*q-i*p for i,d in used)-max(d*q-i*p for i,d in used)
                    assert count>0
                    ratios+=1
                    clocks+=count
                    if q==49:
                        small+=count
            date=r.ECLIPSES[drop[0]+K-1450] if drop else 'none'
            out.append((label,date,Fraction(lp,lq),Fraction(hp,hq),ratios,clocks,small))
    save('date_ablation','sample omitted lower upper ratios clocks period_49',out)


def enumerate_days(pool,target):
    # Independent tolerances are evaluated literally. Use every combination of
    # three day edits instead of widening the slope bounds as in the browser.
    outputs=[]
    save('date_earlier','index k global_tt local_jdn months_before days_before',
         [(j,k,r.ECLIPSES[k],t,K-k,target-t) for j,(k,t) in enumerate(pool)])
    for ids in combinations(range(len(pool)),3):
        pts=[pool[i] for i in ids]
        e=project(pts,K)
        d0,d1=(e[0]-target,e[1]-target) if e else ('','')
        intervals=[]
        for errors in product((-1,0,1),repeat=3):
            z=project([(k,t+v) for (k,t),v in zip(pts,errors)],K)
            if z:
                intervals.append(z)
        ordered=sorted(intervals)
        lo,hi=ordered[0]
        for a,b in ordered[1:]:
            assert a<=hi+1
            hi=max(hi,b)
        outputs.append((*ids,d0,d1,classify(e,target),lo-target,hi-target,len(intervals)))
    save('date_triples','first second third low high outcome relaxed_low relaxed_high possible_edits',outputs)
    assert len(outputs)==5984


def run():
    lower,upper=r.window('0356-1500')
    global_days={k:r.jdn(d) for k,d in r.ECLIPSES.items() if lower<=k<=upper}
    north={}
    for w in rows('sky'):
        k=int(w['k'])
        if (w['site'] in NORTH and w['curve']=='S5' and w['horizon']=='3'
                and lower<=k<=upper):
            assert north.setdefault(k,int(w['local_jdn']))==int(w['local_jdn'])
    assert len(north)==402  # The earlier phase scores each excluded their own anchor.
    case(north)
    dropped()
    raw=[]
    for key,obs in (('global',global_days),('north',north)):
        eligible=0
        totals=Counter()
        for k,t in sorted(obs.items()):
            if k<lower+1450:
                continue
            eligible+=1
            if all(k-x in obs for x in LAGS):
                z=project([(k-x,obs[k-x]) for x in LAGS],k)
                outcome=classify(z,t)
                totals[outcome]+=1
            else:
                z=None
                outcome='unavailable'
            a,b=(z[0]-t,z[1]-t) if z else ('','')
            raw.append((key,k,r.ECLIPSES[k],t,a,b,outcome))
        print('Fixed lags',key,eligible,totals)
    save('date_lags','scope k event_tt jdn first_error last_error outcome',raw)
    report=[]
    for k,t in sorted(north.items()):
        if k!=K and int(r.MONTHS[k][:4])<1151:
            continue
        pool=sorted((i,d) for i,d in north.items() if 329<=k-i<=1450)
        if k==K:
            enumerate_days(pool,t)
        fixed=(pool[0],pool[(len(pool)-1)//2],pool[-1])
        c=Counter()
        errors=Counter()
        for triple in combinations(pool,3):
            x=project(triple,k)
            flag=classify(x,t)
            c[flag]+=1
            if flag=='wrong':
                errors[x[0]-t]+=1
        report.append((k,r.ECLIPSES[k],len(pool),sum(c.values()),*(c[h] for h in FLAGS),
                       ' '.join(r.ECLIPSES[i] for i,d in fixed),classify(project(fixed,k),t),
                       ' '.join(map(str,sorted(errors)))))
    save('date_selection','k event_tt candidates triples '+ ' '.join(FLAGS)+
         ' fixed_dates fixed_outcome wrong_day_offsets',report)
    print('Triple selection',report[0])
    print('Later events',len(report)-1,'correct',sum(w[6]>0 for w in report[1:]),
          'wrong',sum(w[7]>0 for w in report[1:]),Counter(w[9] for w in report[1:]))


if __name__=='__main__':
    run()

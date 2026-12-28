"""Exact minimum number of nonstandard steps with variable integer day lengths."""
from collections import defaultdict
from functools import lru_cache
from itertools import accumulate,product

import restarts as r
from calendar_evidence import FIG,G
from day_witnesses import DAYS,K,SAMPLES
from order_evidence import evaluate,NL,NS,N
from phase_evidence import MIX, text
from independent_sky import rows,save

BASE=r.CLOCKS['rounded']
PARTS={223:(0,1),358:(1,0)}
READINGS={
    'figure':{m:r.STATIONS[m][1] for m in FIG},
    'Guthe':{m:int(G[r.STATIONS[m][0]-1]['upper_edited']) for m in FIG}
}


def datasets():
    targets={'linear':{},'strict':{}}
    for w in rows('calendar_targets'):
        targets[w['sample']][int(w['k'])]=int(w['local_jdn'])
    cases={k:r.jdn(r.ECLIPSES[k]) for k in K.values()}
    high={K[y]:cases[K[y]] for y in SAMPLES['high']}
    union=cases|targets['strict']|targets['linear']
    # Sensitivity added after the union test. Remove its one M5 month miss at 1116.
    no713={k:j for k,j in union.items() if k!=r.LOOKUP['0713-03-01']}
    return {'six':cases,**targets,'high_strict':high|targets['strict'],
            'six_strict':cases|targets['strict'],'six_linear':cases|targets['linear'],
            'union':union,'without_713':no713}


def compatible(y,phase,dates):
    a=r.STARTS[y]-N
    assert all(a<k<a+N for k in dates)
    if phase=='free':
        _,misses,_,_,count=evaluate('retain',a,dates)
        return 0 if misses else count
    forward=set()
    for k in list(accumulate(r.RULES[phase]*5,initial=a))[:-1]:
        forward.update(k+m for m in FIG)
    return int(dates.keys()<=forward)


def solve(y,reading,dates,phase):
    start=r.STARTS[y]-N
    step=r.RULES[phase]*5 if phase!='free' else None
    # At any candidate month only the current and the previous table can contribute.
    values=READINGS[reading]
    @lru_cache(None)
    def active(i,j,g):
        base=start+i*358+j*223
        return tuple((k-base,d) for k,d in dates.items() if base<k<=base+g)

    @lru_cache(None)
    def possible(i,j,prev,elapsed,g,t):
        allowed=None
        for m,day in active(i,j,g):
            centers=set()
            if m in FIG:
                centers.add(t if m==g else values[m])
            if prev and m+prev in FIG:
                centers.add(values[m+prev]-elapsed)
            ok={day-v+w for v in centers for w in (-1,0,1)}
            allowed=ok if allowed is None else allowed&ok
            if not allowed:
                return ()
        return tuple(sorted(allowed)) if allowed is not None else None

    # A None origin day remains free until the first observed target fixes a finite set.
    # For each state keep the lowest penalty and an example. A complete path has
    # only one representation per final day because the warning choices are unions.
    data=defaultdict(dict)
    data[0,0][0,0,None]=(0,1,())
    for i,j in product(range(NL+1),range(NS+1)):
        if (i,j)==(NL,NS):
            break
        states=data.pop((i,j),{})
        for g,(di,dj) in PARTS.items():
            if (step and g!=step[i+j]) or i+di>NL or j+dj>NS:
                continue
            dest=data[i+di,j+dj]
            for (prev,elapsed,now),(penalty,ways,history) in states.items():
                for t in DAYS[g]:
                    allowed=possible(i,j,prev,elapsed,g,t)
                    if now is not None and allowed is not None and now not in allowed:
                        continue
                    options=allowed if now is None and allowed is not None else (now,)
                    for d in options:
                        state=g,t,d+t if d is not None else None
                        cost=penalty+(t!=BASE[g])
                        past=dest.get(state)
                        if past is None or cost<past[0]:
                            dest[state]=cost,ways,history+((g,t),)
                        elif cost==past[0]:
                            dest[state]=cost,ways+past[1],past[2]
    endpoint=r.jdn(r.ECLIPSES[r.STARTS[y]])
    final=data[NL,NS]
    for constraint in ('near','free'):
        ok=[(cost,abs(day-endpoint),day-endpoint,hist,n)
            for (_,_,day),(cost,n,hist) in final.items() if constraint=='free' or abs(day-endpoint)<=1]
        if not ok:
            yield (constraint,'',0,'','','','','')
            continue
        best,_,shift,hist,_=min(ok)
        ways=sum(n for c,_,_,_,n in ok if c==best)
        gaps,durations=zip(*hist)
        changed=[i for i,(g,t) in enumerate(hist,1) if t!=BASE[g]]
        short=[i for i,g in enumerate(gaps,1) if g==223]
        assert len(changed)==best and len(short)==5 and len(hist)==25 and sum(gaps)==N
        if step:
            assert gaps==step
        # Verification goes directly backward over whole tables, without DP states.
        residuals=defaultdict(set)
        when=endpoint+shift
        k=r.STARTS[y]
        for m,t in reversed(hist):
            when-=t
            k-=m
            for u in FIG:
                if k+u in dates:
                    day=when+(t if u==m else values[u])
                    residuals[k+u].add(day-dates[k+u])
        assert k==start and dates.keys()==residuals.keys()
        assert all(any(abs(u)<=1 for u in rset) for rset in residuals.values())
        yield (constraint,best,ways,shift,text(short),text(changed),text(durations),when)


def run():
    output=[]
    for (name,pool),y in product(datasets().items(),(1083,1116)):
        for phase in (*MIX,'free'):
            n=compatible(y,phase,pool)
            for reading in READINGS:
                outcomes=solve(y,reading,pool,phase) if n else [(c,'',0,'','','','','') for c in ('near','free')]
                for result in outcomes:
                    output.append((name,len(pool),y,phase,reading,n,*result))
        print('Calendar correction test',name,y,flush=True)
    save('corrections','sample target_count anchor phase reading month_compatible_orders endpoint min_changes optimal_history_shift_pairs example_shift example_short_steps example_changed_steps example_lengths first_jdn',output)


if __name__=='__main__':
    run()


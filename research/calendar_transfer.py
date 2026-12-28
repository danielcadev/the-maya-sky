"""Evaluate calendar readings beyond the six events used to find the day conflict."""
from collections import defaultdict,Counter
from itertools import accumulate
from functools import lru_cache
import restarts as r
from calendar_evidence import G,FIG
from independent_sky import NORTH,rows,save
from phase_evidence import sources,text,MIX
from day_witnesses import K,N,SAMPLES,shifts,errors

LEFT=r.STARTS[1116]-N+405
RIGHT=r.STARTS[1083]


def samples():
    sky=defaultdict(list)
    studied=set.intersection(*sources().values())
    primary,strict={},{}
    for w in rows('sky'):
        k=int(w['k'])
        if w['site'] in NORTH and LEFT<k<RIGHT and k not in K.values():
            sky[k].append(w)
    for k,scenes in sorted(sky.items()):
        good={int(w['local_jdn']) for w in scenes if w['curve']=='S5' and
              w['horizon']=='3' and w['linear_area']=='1'}
        if good:
            assert len(good)==1
            primary[k]=next(iter(good))
        if k in studied and len(scenes)==72 and min(float(w['area']) for w in scenes)>=.5:
            day={int(w['local_jdn']) for w in scenes}
            assert len(day)==1
            strict[k]=next(iter(day))
    print('Additional targets',r.MONTHS[LEFT],r.MONTHS[RIGHT],len(primary),len(strict))
    return {'linear':primary,'strict':strict}


def cases():
    for w in rows('lunar_intervals'):
        y=int(w['anchor'])
        yield y,w['phase'],w['site'],w['curve'],w['rule'],tuple(map(int,w['durations'].split()))
    for y in (1083,1116):
        for phase in MIX:
            for clock in ('literal','rounded'):
                yield y,phase,'all','fixed',clock,tuple(r.CLOCKS[clock][m] for m in r.RULES[phase]*5)


@lru_cache(maxsize=10)
def station_times(y,phase,reading,durations):
    steps=r.RULES[phase]*5
    a=r.STARTS[y]
    origins=accumulate(steps,initial=a-N)
    initial=r.jdn(r.ECLIPSES[a])-sum(durations)
    dates=accumulate(durations,initial=initial)
    alerts=defaultdict(set)
    for base,date,m,elapsed in zip(origins,dates,steps,durations):
        for u in FIG:
            n,d,_=r.STATIONS[u]
            if reading=='Guthe':
                d=int(G[n-1]['upper_edited'])
            alerts[base+u].add(date+(elapsed if u==m else d))
    return alerts


def run():
    pools=samples()
    output,misses=[],[]
    for y,phase,site,clock,rule,durations in cases():
        for reading in ('figure','Guthe'):
            alerts=station_times(y,phase,reading,durations)
            err=errors(r.STARTS[y],phase,reading,durations)
            valid=shifts(err,SAMPLES['all'],1)
            for k in K.values():
                reported={d-r.jdn(r.ECLIPSES[k]) for d in alerts.get(k,())}
                assert reported==set(err[int(r.ECLIPSES[k][:4])])
            for name,dates in pools.items():
                allowed={k:{j-d+t for d in alerts.get(k,()) for t in (-1,0,1)} for k,j in dates.items()}
                votes=Counter(s for v in allowed.values() for s in v)
                month=sum(bool(v) for v in allowed.values())
                best=max(votes.values())
                opt=sorted(s for s,n in votes.items() if n==best)
                trained=[votes[s] for s in valid]
                status=(min(trained),max(trained)) if trained else ('','')
                output.append((y,phase,site,clock,rule,reading,name,len(dates),month,best,
                               text(opt),text(valid),*status))
                if (site,clock) in [('all','fixed'),('Chichen','S5'),('all','NASA')]:
                    for s in sorted(set(opt+valid)):
                        missed=[r.ECLIPSES[k] for k,v in allowed.items() if s not in v]
                        misses.append((y,phase,site,clock,rule,reading,name,s,int(s in valid),len(missed),text(missed)))
    save('calendar_transfer','anchor phase site curve rule reading sample targets month_hits best_hits best_shifts six_shifts six_min_hits six_max_hits',output)
    save('calendar_misses','anchor phase site curve rule reading sample shift admits_six missed dates',misses)
    save('calendar_targets','sample k event_tt local_jdn',
         [(name,k,r.ECLIPSES[k],j) for name,pool in pools.items() for k,j in pool.items()])


if __name__=='__main__':
    run()


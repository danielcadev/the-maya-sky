"""Check the 49-month claim. Only data/stations.csv and the standard library are needed.

Use 'python3 -B check_49.py' for the self-contained audit. The full study also
calls verify_replay() to compare the count with a separate day implementation.
"""
from pathlib import Path
from itertools import accumulate
from collections import Counter
import csv


def audit():
    with (Path(__file__).resolve().parent/'data/stations.csv').open() as f:
        stations={int(w['lunation']):int(w['days_fig1']) for w in csv.DictReader(f)}
    assert len(stations)==69 and stations[405]==11959
    offsets=[0,17,34]
    # Starting at month 17 gives the second group order, 34 the third.
    cycle=tuple(30-i%2 for n in (17,17,15) for i in range(n))
    assert sum(cycle)==1447
    cyclic={cycle[i:]+cycle[:i] for i in range(49)}
    rational={tuple(((j+1)*1447+b)//49-(j*1447+b)//49 for j in range(49)) for b in range(49)}
    assert len(cyclic)==49 and cyclic==rational
    all_signatures,all_launches=set(),Counter()
    short,listed=[],[]
    for run,offset in zip(('17-17-15','17-15-17','15-17-17'),offsets):
        # The repeated base word has intercept 23. Each extra month adds 26 mod 49.
        b0=(23+26*offset)%49
        total=0
        for t in range(1,50):
            b=(b0+405*(t-1)*26)%49
            all_launches[b]+=1
            values=tuple((m*1447+b)//49 for m in stations)
            all_signatures.add(values)
            total+=values[-1]
            if values[-1]==11959:
                exact=sum(x==y for x,y in zip(values,stations.values()))
                short.append((run,t,b,exact))
                if not (run=='15-17-17' and t==6):
                    listed.append(exact-1)
        assert total==405*1447==586035
    assert len(all_launches)==49 and set(all_launches.values())=={3}
    assert len(all_signatures)==len({m%49 for m in stations}|{0})==38
    assert len(short)==15 and sum(z[3] for z in short)==660
    assert min(listed)==41 and max(listed)==45 and sum(listed)==604
    print('147 labels, 49 month sequences, 38 station-date vectors')
    print('15 short tables. Exact count over 69 entries averages 44.')
    print('Excluding the 405th month for the 14 listed cases gives 604/14.')
    for name in ('17-17-15','17-15-17','15-17-17'):
        print(name,[w[1] for w in short if w[0]==name])
    return short


def verify_replay():
    """Cross-check all 49 offsets by forward propagation, including every overlap."""
    from calendar_corrections import datasets
    from calendar_transfer import station_times
    from day_witnesses import SAMPLES,K
    from independent_sky import rows,save
    import restarts as r
    short=audit()
    recorded=rows('month_147')
    assert [(w['run_order'],int(w['table']),int(w['exact_69'])) for w in recorded
            if w['day405']=='11959']==[(run,t,v) for run,t,b,v in short]
    assert sum(int(w['listed_short']) for w in recorded)==14
    assert [(w['run_order'],w['table']) for w in recorded if w['listed_short']=='0'
            and w['day405']=='11959']==[('15-17-17','6')]
    sets=datasets()
    for key in ('repeat','high'):
        sets[key]={K[y]:sets['six'][K[y]] for y in SAMPLES[key]}
    words={w['word']:int(w['sequence']) for w in rows('month_patterns') if w['months']=='49'}
    expected={(w['reading'],w['phase'],int(w['sequence'])):w for w in rows('month_shifts')
              if w['months']=='49'}
    output=[]
    for b in range(49):
        def f(n):
            return (n*1447+b)//49
        word=''.join('L' if f(m+1)-f(m)==30 else 'S' for m in range(49))
        i=words[word]
        assert (f(405)==11959)==(b<5)
        assert (f(-1655)-f(-1878)==6586)==(8<=b<24)
        for phase,gaps in r.MIX.items():
            nodes=list(accumulate(gaps*5,initial=-8275))
            lengths=tuple(f(t)-f(u) for u,t in zip(nodes,nodes[1:]))
            for reading in ('figure','Guthe'):
                alerts=station_times(1116,phase,reading,lengths)
                row=expected[reading,phase,i]
                for sample in ('repeat','six','six_strict','union'):
                    valid=set.intersection(*({j-x+d for x in alerts.get(k,()) for d in (-1,0,1)}
                                             for k,j in sets[sample].items()))
                    assert valid==set(map(int,row[sample].split()))
                if phase=='M5':
                    assert lengths[19]==f(-1655)-f(-1878)
                    assert bool(row['six'])==bool(row['repeat'])==(8<=b<24)
                output.append((b,i,phase,reading,f(405),lengths[19],row['six'],row['six_strict'],
                               row['union'],row['without_713'],' '.join(map(str,lengths))))
    save('month_intercepts','b sequence phase reading day405 step20 shifts_six shifts_57 shifts_90 shifts_89 durations',output)
    print('Cross-checked 490 schedules with both station readings')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Use Python without -O.')
    audit()

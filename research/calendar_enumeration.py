"""Direct independent count of distinct histories with the rounded fixed clock."""
from collections import defaultdict,Counter
from itertools import combinations,product
from calendar_corrections import datasets,READINGS
from independent_sky import rows,save
import restarts as r

SHIFTS=(-1,0,1)


def sweep(y,reading):
    groups=datasets()
    all_days=groups['union']
    keys={k:i for i,k in enumerate(sorted(all_days))}
    tests={n:sum(1<<keys[k] for k in sub) for n,sub in groups.items()}
    width=len(keys)
    full=(1<<width)-1
    final=r.STARTS[y]
    e=r.jdn(r.ECLIPSES[final])
    labels=READINGS[reading]
    # Work backward from the endpoint. A block contains all month matches, then
    # three independent day masks for the chosen constant endpoint shifts.
    pieces={}
    for l,s,g in product(range(21),range(6),(223,358)):
        k=final-358*l-223*s-g
        j=e-10572*l-6585*s-(6585 if g==223 else 10572)
        bitset=0
        for m,d in labels.items():
            if k+m not in keys:
                continue
            center=j+(r.CLOCKS['rounded'][g] if m==g else d)
            target=all_days[k+m]
            bit=1<<keys[k+m]
            bitset|=bit
            for i,dt in enumerate(SHIFTS,1):
                if abs(target-center-dt)<=1:
                    bitset|=bit<<(i*width)
        pieces[l,s,g]=bitset
    counts=defaultdict(Counter)
    for short in combinations(range(1,26),5):
        bits=0
        s=0
        for pos in range(25,0,-1):
            g=223 if pos in short else 358
            bits|=pieces[25-pos-s,s,g]
            s+=g==223
        chunks=tuple((bits>>(i*width))&full for i in range(4))
        for name,t in tests.items():
            if chunks[0]&t==t:
                choices=sum(1<<i for i,q in enumerate(chunks[1:]) if q&t==t)
                counts[name][choices]+=1
    expected={w['sample']:w for w in rows('corrections') if w['endpoint']=='near' and
              w['phase']=='free' and w['reading']==reading and int(w['anchor'])==y}
    for name in tests:
        votes=counts[name]
        row=expected[name]
        by_shift=[sum(n for b,n in votes.items() if b&(1<<i)) for i in range(3)]
        unique=sum(n for b,n in votes.items() if b)
        assert sum(votes.values())==int(row['month_compatible_orders'])
        assert sum(by_shift)==(int(row['optimal_history_shift_pairs']) if row['min_changes']=='0' else 0)
        yield (name,y,reading,len(groups[name]),sum(votes.values()),unique,*by_shift,sum(by_shift))


if __name__=='__main__':
    results=[w for y,reading in product((1083,1116),READINGS) for w in sweep(y,reading)]
    save('fixed_distinct','sample anchor reading targets monthly_orders distinct_orders minus_one zero plus_one order_shift_pairs',results)
    print('Checked fixed calendar with all 53,130 orders per endpoint and reading')


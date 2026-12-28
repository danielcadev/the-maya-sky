"""Independent checks for the Copán / Naranjo, 520-day and 755 trials. Standard library only."""
import csv
from collections import Counter
from itertools import accumulate, pairwise, product
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = 'results/five'
SRC = 'data/monuments'


def load(name, path=OUT):
    with (ROOT / path / (name + '.csv')).open(encoding='utf8') as f:
        yield from csv.DictReader(f)


def elapsed(w):
    return sum(x*y for x,y in zip(map(int,w['lc'].split('.')),(144000,7200,360,20,1),strict=True))


records = {w['id']:w for w in load('stelae', SRC)}
cols = {int(w['lunation']):w for w in load('stations','data')}
gaps = [y-x for x,y in pairwise([0,*cols])]
ref = {m for m,w in cols.items() if w['class_fig1']=='I'}
variants = {'base55':ref, 'band5':ref-{106,194,241,329,376}|{23,158,246,293,381},
            'upper3':ref-{106,241,376}|{23,158,293}, 'all69':set(cols)}
variants['band6'] = variants['band5']-{59}|{111}


def reconstruct(keys, coeff):
    group = [records[k] for k in keys]
    days = [elapsed(w)-int(w['age_test']) for w in group]
    dif = [y-x for x,y in pairwise(days)]
    lun = [round(d/29.53059) for d in dif]
    # Generate the C ordinal at each of the three moments from scratch.
    fits = 0
    for p in range(len(gaps)):
        word = [i for group_size in gaps[p:]+gaps[:p] for i in range(1,group_size+1)]
        if [word[(coeff[0]-1+m)%405] for m in accumulate(lun,initial=0)]==coeff:
            fits+=1
    return dif,lun,[t+a-b for t,(a,b) in zip(lun,pairwise(coeff))],fits


def calendars():
    assert reconstruct('MNT',[5,1,6])==([1801,827],[61,28],[65,23],31)
    keys=('S13','S14','S8')
    assert reconstruct(keys,[4,2,2])==([1183,6023],[40,204],[42,204],0)
    assert reconstruct(keys,[4,3,2])[-1]==31
    anchor = elapsed(next(load('derived',SRC)))
    assert elapsed(records['M'])-anchor==152
    blocks = [tuple(int(w['d'+str(i)]) for i in range(1,7)) for w in load('groups',SRC)]
    blocks[-1]=blocks[-1][:5]
    winners=[]
    for g in range(9):
        start = sum(map(len,blocks[:g]))+4
        length = sum(blocks,())*3
        count = [i for b in blocks for i in range(1,len(b)+1)]*3
        ix = [start,start+61,start+89]
        if [count[i] for i in ix]!=[5,1,6]:continue
        if [sum(length[a:b]) for a,b in pairwise(ix)]!=[1801,827]:continue
        if [length[i] for i in ix]!=[30]*3:continue
        zero = start-4
        assert sum(length[zero:zero+23])==679 and count[zero+23]==1
        assert elapsed(records['M'])-anchor-2-sum(length[zero:start])==32
        winners.append((g+1,[i for i in range(65,89) if count[zero+i]==1]))
    assert winners==[(6,[65,71,76,82,88]),(7,[65,70,76,82,88])]
    # Independent feasibility search using attainable partial day totals, ignoring A.
    # Dropping A makes the null easier to satisfy.
    for age,c,phase,delta in product([2,5],[4,5],range(9),[-1,0,1]):
        sizes = [len(q) for q in blocks[phase:]+blocks[:phase]]
        if any(x not in list(accumulate(sizes*2,initial=0)) for x in [65,88]): continue
        limits = {c:152-age-delta, (c+61)%53:152-1+1800-delta-1565,
                  (c+89)%53:152-11+2637-delta-1565}
        states = {0}
        for a,b in pairwise(accumulate(sizes,initial=0)):
            ends = set()
            for start in states:
                sums = {start}
                for j in range(a+1,b+1):
                    sums = {n+t for n in sums for t in [29,30]}
                    if j in limits: sums &= {limits[j]}
                steps = [148] if b-a==5 else [177,178]
                ends |= sums & {start+d for d in steps}
            states=ends
        assert 1565 not in states
    assert all(int(w['grouped'])==0 for w in load('stelae_counts') if abs(int(w['origin_shift']))<=1)


def check_sky():
    active={int(w['k'])+15388 for w in load('transfer_lunar_sky','results/roles')
            if w['site']=='Copan' and 1<=int(w['k'])+15388<=405
            and max(map(float,[w[q] for q in ('start','early','greatest','late','end')]))>0}
    assert len(active)==29 and active<=ref
    assert active-variants['band5']=={106,194} and active-variants['upper3']=={106}
    assert active-variants['band6']=={59,106,194}
    assert [m for m in range(7,376) if [m+i in active for i in range(-6,31,6)]==
            [False]+[True]*5+[False]]==[211,299]
    assert not {23,65}&active
    grid=[w for w in load('epoch_sensitivity') if w['site']=='Copan']
    assert Counter(w['list'] for w in grid if w['misses']=='0')=={'base55':45,'all69':45,'upper3':39}
    peer=list(load('epoch_solar_check'))
    assert len(peer)==180 and all(w['jpl']==w['nasa'] for w in peer)
    assert all(abs(float(w['bessel_minus_jpl_area']))<.0008 for w in peer if w['jpl']=='1')


def solar_replay():
    window={int(w['k']) for w in load('new_moons','data/restarts') if '1151'<=w['date'][:4]<='1500'}
    targets={int(w['k']) for w in load('sky','results/evidence') if w['site'] in
             ('Chichen','Tulum','Uxmal','Cozumel') and w['curve']=='S5' and w['horizon']=='3'
             and w['overlap']=='1'} & window
    assert len(targets)==127
    checks=0
    for w in load('epoch_scores'):
        if w['target']!='solar_north':continue
        step=int(w['rule'])
        cap={'replace':step,'through18':step+18,'retain':405}[w['retention']]
        alerts={b+m for b in range(-15388,max(window)+1,step) for m in variants[w['list']] if m<=cap}&window
        assert (len(alerts),len(alerts&targets))==(int(w['warnings']),int(w['hits']))
        checks+=1
    assert checks==45
    # Rebuild the 520-day alternative without using the generated tables.
    passes=lambda d:any(abs((168+d-center+260)%520-260)<=18 for center in [167,340,514])
    assert all(passes(int(w['days_fig1'])) for w in cols.values())
    all_m={m for m in range(1,406) if passes(round(m*29.53059))}
    assert len(all_m)==86 and set(cols)<=all_m
    for year in ['1083-04-19','1116-01-16']:
        origin=next(int(w['k']) for w in load('eclipses','data/restarts') if year in w.values())
        alerts={b+m for b in range(origin,max(window)+1,358) for m in all_m}&window
        assert len(alerts)==919 and targets<=alerts
    for i,w in enumerate(load('teeple8',SRC)):
        day=int(w['tzolkin_day'])
        assert (day-168-int(w['printed_total']))%520==int(i>=23)
        assert (day-168)%520==(0 if not i else int(list(cols.values())[i-1]['days_fig1'])%520)


if __name__=='__main__':
    if not __debug__: raise RuntimeError('Run without -O.')
    calendars()
    check_sky()
    solar_replay()
    print('Verified two relative phases, the absolute exclusion, 29 lunar events, 180 geometry checks, '
          '45 solar replays and two 520-day screens.')

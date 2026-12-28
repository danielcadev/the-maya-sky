"""Independent audit. Uses the old inputs and sky file, with no project imports."""
import csv
from collections import Counter
from itertools import product
from math import comb, prod
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT/'data'
SIGNS = 'Imix Ik Akbal Kan Chicchan Cimi Manik Lamat Muluc Oc Chuen Eb Ben Ix Men Cib Caban Eznab Cauac Ahau'.split()
NODE, WIDTH = 17330906, 2355000


def read(path):
    with (ROOT/path).open(newline='',encoding='utf-8') as f:
        yield from csv.DictReader(f)


def jdn(day):
    year, month, d = map(int,day.split('-'))
    if month<3:
        year-=1
        month+=12
    adjustment = 2-year//100+year//400 if day>='1582-10-15' else 0
    return 1721117+365*year+year//4+(153*(month-3)+2)//5+d+adjustment


def name(number,sign):
    return next(n for n in range(260) if n%13+1==int(number) and
                SIGNS[n%20]==sign.replace('Enzab','Eznab'))


table = list(read('data/stations.csv'))
months = [int(w['lunation']) for w in table]
ref = {m for m,w in zip(months,table) if w['class_fig1']=='I'}
V = dict(zip(months,read('data/evidence/guthe_1921.csv')))
choices = {'base55':ref,'band5':(ref-{106,194,241,329,376})|{23,158,246,293,381},
           'band6':(ref-{59,106,194,241,329,376})|{23,111,158,246,293,381},
           'upper3':(ref-{106,241,376})|{23,158,293}}


def readable():
    results = {}
    for m,v in V.items():
        if v['coefficient_raw'].isdigit() and v['sign_raw'].isalpha():
            results[m] = name(v['coefficient_raw'],v['sign_raw'])
    assert set(months)-results.keys()=={35,41,106,111}
    return results


def options():
    groups=[]
    for m in months:
        if (m-7)%405+1 in V:
            continue
        run=[]
        while m in V:
            run.append(m)
            m=(m+5)%405+1
        groups.append([tuple(run[i:i+n]) for i in range(len(run))
                       for n in range(5,8) if i+n<=len(run)])
    assert len(groups)==9 and prod(map(len,groups))==31492800
    return groups


def count(pool,need23,normal=False):
    # Without tracking the spread of selected dates, count every path in this pool.
    prepared=[[q for q in group if pool.issuperset(q)] for group in options()]
    hist=Counter()
    for head in prepared[0]:
        if need23 and 23 not in head:
            continue
        ways=Counter({(head[-1],len(head),int(len(head)==5)):1})
        for group in prepared[1:]:
            nexts=Counter()
            for q in group:
                for (last,n,f),t in ways.items():
                    if not normal or (q[0]-last)%405 in (11,17):
                        nexts[q[-1],n+len(q),f+int(len(q)==5)]+=t
            ways=nexts
        for (last,n,f),t in ways.items():
            if not normal or (head[0]-last)%405 in (11,17):
                hist[n,f]+=t
    return hist


def enclosed(values,need23=True,normal=False):
    # Count all paths whose first adjusted point is m, by subtraction.
    total=Counter()
    for m,p in values.items():
        pool = set(months)-{x for x,v in values.items() if (v-p)%26000000>WIDTH}
        if need23 and 23 not in pool:
            continue
        total.update(count(pool,need23,normal)-count(pool-{m},need23,normal))
    return total


def structure():
    zz=count(set(months),False)
    assert sum(n for (size,f),n in zz.items() if size==55)==1008270
    assert count(set(months),True,True)[55,0]==5
    raw=readable()
    def adjust(labels):
        return {m:((x-name(11,'Manik'))*100000-int(V[m]['column'])*NODE+13000000)%26000000-13000000
                for m,x in labels.items()}
    old=enclosed(adjust(raw))
    assert sum(old.values())==52488 and old[55,1]==18 and not old[55,0]
    raw[106]=(raw[100]+int(V[106]['lower_raw']))%260
    raw[111]=(raw[117]-int(V[117]['lower_raw']))%260
    assert (raw[111]-raw[106])%260==int(V[111]['lower_raw'])
    assert raw[106]==name(8,'Caban') and raw[111]==name(13,'Chicchan')
    v=adjust(raw)
    assert [v[x]-v[23] for x in (106,241,194,200,206)]==[2467316,2556478,2403726,2772820,3141914]
    hist=enclosed(v)
    assert sum(hist.values())==14580 and min(f for n,f in hist)==2 and hist[55,2]==2
    assert not enclosed(v,normal=True)
    cumulative={m:int(w['upper_edited'])*100000-int(w['column'])*NODE for m,w in V.items()}
    assert enclosed(cumulative,normal=True)[55,2]==1
    for clock in (v,cumulative):
        for m in (70,205):
            for u in (29,30):
                assert clock[23]<clock[m+1]-u*100000<clock[m+6]
    print('Shapes, two endpoints, two day registers, 14,580 conditional lists and two hidden months verified.')


def calendars():
    tail=list(read('data/five/xultun.csv'))[-3:]
    assert tuple(int(v['reported_min']) for v in tail)==(4427,4606,4784)
    assert int(tail[0]['reported_max'])==4429 and comb(26,4)==14950
    new=list(read('data/restarts/new_moons.csv'))
    times=[jdn(v['date'])*1440+60*int(v['ut'][:2])+int(v['ut'][3:]) for v in new]
    assert min(b-a for a,b in zip(times,times[99:]))>2923*1440
    assert 2923*100000>17*NODE-WIDTH
    s2=list(map(int,(DATA/'crescents.txt').read_text().split()))
    # Solve directly for the center rather than comparing pair durations.
    out=[]
    for i in range(len(s2)-218):
        # Offsets are measured from the month numbered 23.
        def v(m,col):
            return (s2[i+m-23]-s2[i])*100000-(col-4)*NODE
        p=[v(76+6*j,13+j) for j in range(5)]+[v(211+6*j,36+j) for j in range(5)]
        left=max(v(70,12),v(205,35))
        right=min(v(106,18),v(241,41))
        def possible(core):
            lo=max(max(core)-WIDTH//2,left+WIDTH//2)
            hi=min(min(core)+WIDTH//2,right-WIDTH//2)
            return lo<hi or (lo==hi and lo>left+WIDTH//2 and hi<right-WIDTH//2)
        if possible(p):
            out.append(i+1-23)
            assert not possible(p+[0])
    assert out==[6335,7004]
    ar=[int(x['first_offset']) for x in read('data/five/madrid_pages.csv')]
    assert ar==[52,0,8,17,27,37,47]
    union=set(range(37,65))|set(range(13))
    for z in range(65):
        for a,b,c in product(range(176,180),repeat=3):
            assert not all(any((z+offset+t)%65 in union for t in range(3))
                           for offset in (0,a,a+b,a+b+c))
    sample=list(read('data/five/madrid_five.csv'))
    dates=[jdn(w['gregorian_reported']) for w in sample]
    assert [b-a for a,b in zip(dates,dates[1:])]==[177,178,147,177]
    # Before the Gregorian reform our jdn function treats dates as Julian.
    # At these five dates the Gregorian calendar labels a day five days later.
    assert all(name(v['number'],SIGNS[int(v['sign_1_imix'])-1])==(d-5-584283+name(4,'Ahau'))%260
               for d,v in zip(dates,sample))
    print('Independent checks passed for Xultun, Madrid, the 99-month bound and both S2 exceptions.')


def restart():
    target=set()
    for w in read('results/evidence/sky.csv'):
        if (w['site'] in ('Uxmal','Tulum','Chichen','Cozumel') and w['horizon']=='3' and w['curve']=='S5'
                and w['overlap']=='1' and '1151'<=w['date'][:4]<='1500'):
            target.add(int(w['k']))
    window={int(w['k']) for w in read('data/restarts/new_moons.csv') if '1151'<=w['date'][:4]<='1500'}
    assert len(target)==127 and len(window)==4329
    source={(w['list'],int(w['anchor']),int(w['rule']),w['retention']):w
            for w in read('results/five/forecasts.csv') if w['rule'].isdigit() and
            w['period']=='1151-1500' and w['target']=='solar_north'}
    expected={'base55':[(95,123,80),(112,122,80)],'band5':[(74,119,89),(93,122,89)],
              'band6':[(74,118,92),(93,121,92)],'upper3':[(85,121,87),(103,123,87)]}
    for tag,s in choices.items():
        assert len(s)==55
        for year,anchor in [(1083,-11338),(1116,-10933)]:
            primary=[]
            for step in (223,358,405):
                for policy,limit in [('retain',405),('replace',step),('through18',step+18)]:
                    times={a+m for a in range(anchor,max(window)+1,step) for m in s if m<=limit}&window
                    n,h=len(times),len(target&times)
                    record=source[tag,year,step,policy]
                    assert (int(record['warnings']),int(record['hits']))==(n,h)
                    if policy=='retain':
                        primary.append(h)
            assert tuple(primary)==expected[tag][int(year==1116)]
    print('All 72 primary fixed comparisons reproduced with forward launches and deduplication.')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Run without -O to enable the checks.')
    structure()
    calendars()
    restart()

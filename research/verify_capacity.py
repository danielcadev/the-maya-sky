"""Check day-name capacities from raw residues and re-score by explicit expansions."""
from collections import defaultdict
import csv
from decimal import Decimal

from check_d53 import DATA, NAMES, read

OUT=DATA.parent/'results'/'roles'
COLS={int(w['lunation']):int(w['column']) for w in read('stations.csv')}
BASE={int(w['lunation']) for w in read('stations.csv') if w['class_fig1']=='I'}
ALL=set(COLS)
C=ALL-BASE
S=100000
P=260*S


def read_rows(label):
    with (OUT/('capacity_'+label+'.csv')).open() as f:
        return list(csv.DictReader(f))


def factor(x):
    return int(Decimal(x)*S)


def day(number,sign):
    return next(i for i in range(260) if i%13+1==int(number) and NAMES[i%20]==sign)


def digits(mode):
    source=read('evidence/guthe_1921.csv')
    values={}
    for m,c in COLS.items():
        w=source[c-1]
        kind='edited' if mode=='edited' else 'raw'
        a,b=w['coefficient_'+kind],w['sign_'+kind].replace('Enzab','Eznab')
        if a.isdigit() and b in NAMES:
            values[m]=day(a,b)
    if mode=='bridge':
        values[106]=(values[100]+177)%260
        values[111]=(values[106]+148)%260
    return values


def verify_separation():
    earlier={17,23,111,152,158,246,287,293,381}
    later={65,71,200,206,335}
    assert earlier|later==C and not earlier&later
    for w in read_rows('pairs'):
        x,y=int(w['a']),int(w['b'])
        v=digits(w['reading'])
        if w['complete']=='0':
            assert x not in v or y not in v
            continue
        step=factor(w['spacing'])
        delta=(v[y]-v[x])*S-(COLS[y]-COLS[x])*step
        smallest=min(abs(delta+t*P) for t in range(-48,49))
        assert factor(w['span'])==smallest
        if w['reading']=='edited':
            assert (smallest>2555000)==((x in later)!=(y in later))
            assert (smallest<=2355000)==((x in later)==(y in later))
    print('All 45 cross-group gaps exceed 25.55 days at both spacings after the edits.')


def verify_counts():
    for row in read_rows('count')+read_rows('positions'):
        v=digits(row['reading'])
        step=factor(row['spacing'])
        arc={m:(n*S-COLS[m]*step)%P for m,n in v.items()}
        free=len(ALL)-len(v)
        size=int(row.get('positions',55))
        required=int(row.get('month',0))
        possible=[]
        for lo in arc.values():
            z=sorted((q-lo)%P for q in arc.values())
            need=(arc.get(required,lo)-lo)%P
            # Test both sides of the quoted threshold directly.
            cutoff=factor(row.get('min_width_55',row.get('min_width')))
            possible.append((need<=cutoff and sum(x<=cutoff for x in z)+free>=size,
                             need<cutoff and sum(x<cutoff for x in z)+free>=size))
        assert any(q for q,_ in possible) and not any(q for _,q in possible)
        for key in ('example','example55','example_regular'):
            if key not in row:
                continue
            chosen=set(map(int,row[key].split()))
            assert len(chosen)==size and (not required or required in chosen)
            z=sorted(arc[i] for i in chosen & arc.keys())
            span=P-max((b-a)%P for a,b in zip(z,[*z[1:],z[0]]))
            if key=='example_regular':
                assert span==factor(row['min_width_regular'])
                heads={m for m in chosen if (m-7)%405+1 not in chosen}
                lengths=[]
                for m in heads:
                    n=1
                    while (m+6*n-1)%405+1 in chosen:
                        n+=1
                    lengths.append(n)
                assert sorted(lengths)==[6]*8+[7]
            else:
                assert span==cutoff


def verify_centers():
    domains=defaultdict(set)
    for row in read_rows('forecasts'):
        mode,width,step=row['reading'],factor(row['width']),factor(row['spacing'])
        chosen=frozenset((BASE-set(map(int,row['removed'].split())))|set(map(int,row['added'].split())))
        assert len(chosen)==int(row['positions'])
        key=(mode,width,step,int(row['anchor']))
        assert chosen not in domains[key]
        domains[key].add(chosen)
    for (mode,width,step,year),sets in domains.items():
        if year!=1083:
            assert year==1116 and domains[mode,width,step,1083]==sets
            continue
        shift=day(11,'Manik')
        v={m:((x-shift)*S-COLS[m]*step+P//2)%P-P//2 for m,x in digits(mode).items()}
        # Sweep successive entries and departures from the left edge of the window.
        enter=defaultdict(set)
        leave=defaultdict(set)
        for m,q in v.items():
            enter[q-width].add(m)
            leave[q].add(m)
        states=set()
        active=set()
        for pos in sorted(set(enter)|set(leave)|{-width,0}):
            active|=enter[pos]
            if -width<=pos<=0:
                states.add(frozenset(active))
            active-=leave[pos]
            if -width<=pos<0:
                states.add(frozenset(active))
        assert {frozenset(s.intersection(v)) for s in sets}==states
        assert len(sets)==len(states)*(2**(69-len(v)))
    return domains


def verify_forecasts():
    keys={int(w['k']) for w in read('restarts/new_moons.csv') if '1151'<=w['date'][:4]<='1500'}
    with (OUT.parent/'evidence'/'sky.csv').open() as f:
        targets={int(w['k']) for w in csv.DictReader(f) if w['curve']=='S5' and w['horizon']=='3'
                 and w['site'] in ('Chichen','Uxmal','Tulum','Cozumel') and w['overlap']=='1'} & keys
    assert len(targets)==127
    pre={}
    for year,start in [(1083,-11338),(1116,-10933)]:
        for h in (223,358,405):
            pre[year,h]={m:{k for k in range(start+m,max(keys)+1,h) if k in keys} for m in ALL}
    rows=read_rows('forecasts')
    for w in rows:
        active=BASE-set(map(int,w['removed'].split())) | set(map(int,w['added'].split()))
        for rule in (223,358,405):
            issue=pre[int(w['anchor']),rule]
            prediction=set().union(*(issue[m] for m in active))
            assert len(prediction)==int(w['warnings'+str(rule)])
            assert len(prediction & targets)==int(w['hits'+str(rule)])
    print(len(rows)*3,'variable-length fixed schedules agree with forward expansions.')


if __name__=='__main__':
    verify_separation()
    verify_counts()
    verify_centers()
    verify_forecasts()

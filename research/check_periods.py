"""Independent recurrence for Copán. Read public extracts and results only."""
import csv
from collections import Counter
from functools import lru_cache
from itertools import accumulate, pairwise
from pathlib import Path

ROOT = Path(__file__).resolve().parent
P = (53,223,358,405)


def load(name, folder='results/five'):
    with (ROOT/folder/(name+'.csv')).open(encoding='utf-8') as f:
        return list(csv.DictReader(f))


def nums(s):
    return list(map(int,s.split()))


def count_day(w):
    return sum(x*y for x,y in zip(map(int,w['lc'].split('.')),(144000,7200,360,20,1),strict=True))


records = {w['id']:w for table in ('stelae','neighbors') for w in load(table,'data/monuments')}
days = [count_day(records[k])-int(records[k].get('age_test',records[k].get('age_trial'))) for k in 'AMNT']
delta = [t-days[1] for t in days]
moons = [round(t/29.53059) for t in delta]
coeff = [int(records[k].get('coefficient',records[k].get('c_trial'))) for k in 'AMNT']
length = [int(records[k].get('length',records[k].get('A_days'))) for k in 'AMNT']
need = {i+coeff[1]-c:c for i,c in zip(moons,coeff)}
cols = [0]+[int(w['lunation']) for w in load('stations','data')]


def check_prefixes():
    assert delta==[-9213,0,1801,2628] and moons==[-312,0,61,89]
    assert coeff==[6,5,1,6] and length==[29,30,30,30]
    assert need=={-313:6,0:5,65:1,88:6}
    hits = []
    for period in P:
        seq = [b-a for a,b in pairwise(cols) if b<=period]
        phases = []
        for i in range(len(seq)):
            pos = [c for size in seq[i:]+seq[:i] for c in range(1,size+1)]
            pred = [pos[(4+d)%period] for d in moons]
            if pred[1:]==coeff[1:]:
                assert pred[0]!=6
                if period==405:
                    assert pred[0]==4
                phases.append((i+1,pos[23]==1))
        hits.append(len(phases))
    assert hits==[4,18,28,31] and sum(y for i,y in phases)==8
    blocks = [tuple(int(w['d'+str(i)]) for i in range(1,7)) for w in load('groups','data/monuments')]
    blocks[-1] = blocks[-1][:5]
    for i in (5,6):
        order = blocks[i:]+blocks[:i]
        months = sum(order,())
        index = [j for b in order for j in range(1,len(b)+1)]
        # Count backwards to Stela A without relying on negative integer division.
        x = 6*53+4-312
        assert sum((months*7)[x:6*53+4])==9213
        assert (index[x],months[x])==(5,30)


def shape_counts(p, required, forbidden=()):
    # Walk left to right. Never step over a required boundary.
    marks = {}
    for x,c in required.items():
        marks[x%p] = max(c,marks.get(x%p,0))
    track = [Counter() for i in range(p+1)]
    track[0][0] = 1
    for x in range(p):
        if x in forbidden:
            continue
        for n in (5,6):
            if x+n>p or n<marks.get(x,0) or any(i in marks for i in range(x+1,x+n)):
                continue
            for g,k in track[x].items():
                track[x+n][g+1] += k
    return track[-1]


def check_periods():
    fixed = [shape_counts(p,need)[cols.index(p)] for p in P]
    assert fixed==[0,1540,0,0]
    assert sum(shape_counts(223,need).values())==768334560
    control = load('period_controls')
    for w in control:
        p = int(w['period'])
        possible = shape_counts(p,need)
        assert sum(possible.values())==int(w['all_orders'])
        assert possible[round(69*p/405)]==int(w['at_near405'])
        assert possible[round(38*p/223)]==int(w['at_near223'])
    assert len(control)==226
    assert [sum(int(w[k])>0 for w in control) for k in ('all_orders','at_near405')]==[145,117]
    for i,n in [(23,560),(70,385),(71,1155),(194,0),(205,1540)]:
        assert shape_counts(223,{**need,i:1})[38]==n
    # The T-to-A arc is 45 moons. Its first group has six moons. The other
    # seven give three short and four long groups. Then five months precede A.
    assert 2*6585-(delta[3]-delta[0])==1329 < 30+3*148+4*177+148==1330
    for row in load('period_extra'):
        k = row['record']
        d = count_day(records[k])+int(row['date_shift'])-int(row['age'])-days[1]
        c = int(row['C'])
        mark = round(d/29.53059)+5-c
        assert int(row['group_start'])==mark
        if row['period']=='223' and row['trial_C']=='1' and (row['scope']=='AMNT' or k!='S12'):
            assert int(row['any_orders'])==0
            if k=='T3':
                assert 223-mark in (8,9,10)
    assert len(load('period_extra'))==3024


@lru_cache(None)
def count_dates(pattern,at23,total,flex):
    # A state is the set of all possible (four-month offset, current day)
    # pairs for one prefix of group lengths. Merge identical states, keeping
    # multiplicities of group orders, never the number of fillings.
    required = {x%223:c for x,c in need.items()}
    forbidden = set()
    if pattern!='none':
        for start in map(int,pattern.split('_')):
            for j in range(-1,6):
                ix = (start+6*j)%223
                if j in (-1,5):
                    forbidden.add(ix)
                else:
                    required.setdefault(ix,1)
    if at23==1:
        required[23]=1
    if at23==-1:
        forbidden.add(23)
    # Each key is a month index. Each value is the matching start in days
    # relative to the start of the Stela M month and its required length.
    observed = {4:(0,30),65:(1801,30),93:(2628,30),138:(2*total-9213,29)}
    initial = frozenset((t,0) for t in range(116,121))
    paths = [Counter() for j in range(224)]
    paths[0][0,initial] = 1
    for x in range(223):
        for n in (5,6):
            y = x+n
            if y>223 or y in forbidden or n<required.get(x,0) or any(i in required for i in range(x+1,y)):
                continue
            sums = (177,178) if n==6 else ((147,148) if flex else (148,))
            here = [(i-x,d,v) for i,(d,v) in observed.items() if x<=i<y]
            assert len(here)<=1
            for (g,state),count in paths[x].items():
                if here:
                    j,d,v = here[0]
                    tail = n-j-1
                    dest = frozenset((t,z+h) for t,z in state for h in sums
                                     if 29*j<=t+d-z<=30*j and 29*tail<=z+h-t-d-v<=30*tail)
                else:
                    dest = frozenset((t,z+h) for t,z in state for h in sums)
                if dest:
                    paths[y][g+1,dest] += count
    good = Counter()
    for (n,state),mult in paths[223].items():
        ok = [t for t,z in state if z==total]
        if ok:
            good[n] += mult
            for t in ok:
                good[n,t] += mult
    return good


def check_dates():
    for w in load('period_free'):
        n,D = int(w['groups']),int(w['days'])
        pattern = w['require_fives']
        must = need.copy()
        banned = set()
        if pattern!='none':
            for a in map(int,pattern.split('_')):
                for i in range(5):
                    must.setdefault((a+6*i)%223,1)
                banned.update([(a-6)%223,(a+30)%223])
        if int(w['require23']):
            must[23]=1
        assert int(w['ordinals'])==shape_counts(223,must,banned)[n]
        ways = count_dates(pattern,int(w['require23']),D,False)
        assert ways[n]==int(w['dated'])
        assert all(ways[n,t]==int(w['offset'+str(t)]) for t in range(116,121))
    for w in load('period_short_days'):
        n = int(w['groups'])
        ways = count_dates('76_211',1 if int(w['at23']) else -1,int(w['days']),int(w['allow147']))
        assert (ways[n],ways[n,118])==(int(w['dated']),int(w['match_day1919']))
    assert count_dates('76_211',0,6586,False)[39]==7920
    assert count_dates('76_211',-1,6586,True)[40]==443520
    for source in ('period_examples','period_free_examples'):
        for w in load(source):
            groups = nums(w['group_sizes'] if 'group_sizes' in w else w['groups'])
            months = nums(w.get('month_lengths',w.get('moon_lengths')))
            assert len(months)==sum(groups)==223 and set(months)=={29,30}
            assert sum(months)==int(w['days'])==6586
            assert sum(months[:4])==int(w['offset'])
            ordinal = [r for n in groups for r in range(1,n+1)]
            boundaries = list(accumulate(groups,initial=0))
            for i,j in pairwise(boundaries):
                assert sum(months[i:j]) in ({148} if j-i==5 else {177,178})
            for m,c,L,d,q in zip((138,4,65,93),coeff,length,delta,(-2,0,0,0)):
                assert sum(months[:m])-sum(months[:4])+q*6586==d
                assert ordinal[m]==c and months[m]==L
            if w.get('require_fives')=='76_211':
                assert (sum(months[:23]),sum(months[:65]))==(679,1918)
                assert 23 in boundaries and int(w['origin_shift'])==33
                for z in (76,211):
                    assert [((z+6*i)%223) in boundaries for i in range(-1,6)]==[False]+[True]*5+[False]


def check_glyphs():
    # A second implementation tracks attainable civil days through 94.
    # All records are in one pass, so there is no folding by a period.
    @lru_cache(None)
    def attainable(m_age,n_age,n_c,flex):
        d1 = 1800 + m_age - n_age
        d2 = 837 + n_age - 11
        n_slot = 4+round(d1/29.53059)
        n_start = n_slot+1-n_c
        assert n_slot+round(d2/29.53059)==93
        limits = {4:0,n_slot:d1,93:d1+d2}
        marks = {0,n_start,88,94}
        states = [Counter() for _ in range(95)]
        # The current day is relative to the beginning of M's fifth moon.
        states[0][0,(),frozenset(range(-120,-115))] = 1
        for x in range(94):
            for size in (5,6):
                y = x+size
                if y>94 or (x==88 and size==5) or any(x<b<y for b in marks):
                    continue
                permitted = (177,178) if size==6 else ((147,148) if flex else (148,))
                for (ng,points,times),count in states[x].items():
                    reachable = set()
                    for z in times:
                        possible = {z}
                        for month in range(x,y):
                            if month in limits:
                                possible &= {limits[month]}
                            possible = {t+k for t in possible for k in ((30,) if month in limits else (29,30))}
                        reachable.update(possible & {z+h for h in permitted})
                    if reachable:
                        key = (ng+int(x<n_start),points+((y,) if y in (23,65,70,71,76,82) else ()),
                               frozenset(reachable))
                        states[y][key] += count
        return states[94]
    for w in load('glyph_controls'):
        counter = Counter()
        for (n,points,times),mult in attainable(*(int(w[k]) for k in ('age_M','age_N','C_N','allow147'))).items():
            if w['head_relation'] not in ('free','same' if n%3==0 else 'different'):
                continue
            counter['dated'] += mult
            for i in points:
                counter['at'+str(i)] += mult
            if 70 not in points and 76 in points and 82 in points:
                counter['possible76'] += mult
                if 23 in points:
                    counter['possible76_with23'] += mult
        keys = 'dated at23 at65 at70 at71 at76 at82 possible76 possible76_with23'.split()
        assert all(counter[k]==int(w[k]) for k in keys),(w,counter)



if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Use Python without -O.')
    check_prefixes()
    check_periods()
    check_dates()
    check_glyphs()
    print('Verified four Copán dates, 226 periods, 168 glyph trials, all 223 group counts and the 7,920 paired fits.')

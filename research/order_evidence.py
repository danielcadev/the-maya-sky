"""An exact order test for the 20-by-5 experiment with the 55 intended stations."""
from functools import lru_cache
from itertools import combinations,product,accumulate
from math import comb
from typing import NamedTuple
import orders as previous
import restarts as r
from independent_sky import RULES, save, rows, DATA
from phase_evidence import FIG,text,targets,sources,K1048,K790

NL,NS=20,5
N=358*NL+223*NS
TOTAL=comb(NL+NS,NS)
STUDY={1048:K1048,790:K790,919:-13369,932:-13198,994:-12435,1008:-12259,
       1034:-11937,713:-15916,767:-15247,823:-14554,980:-12606}
PAIRS={'retain':(563,734),'replace':(563,241),'through18':(563,376)}
MEDIUM={gap:sum(1<<m for m in FIG if m<=gap+18) for gap in (223,358)}


def direct_masks(pos):
    _,(retain,replace,_)=previous.path(pos)
    base=medium=0
    for j in range(1,NL+NS+1):
        gap=223 if j in pos else 358
        medium|=MEDIUM[gap]<<base
        base+=gap
    return retain,replace,medium&previous.INSIDE


class Bound(NamedTuple):
    long: int   # one-based
    short: int
    first: str  # which of the two steps must be first


def exchanges():
    """Swap S,L for L,S. An origin at 581 is shared by both paths."""
    masks={}
    for policy in PAIRS:
        def pair(x,y):
            if policy=='retain':
                return {b+m for b in (0,x,x+y) for m in FIG}
            grace=18 if policy=='through18' else 0
            return {m for m in FIG if m<=x+grace}|{x+m for m in FIG if m<=y+grace}
        short=pair(223,358)
        long=pair(358,223)
        assert short-long=={563} and long-short=={PAIRS[policy][1]}
        masks[policy]=(short,long)
    return masks


@lru_cache(maxsize=3)
def cells(policy):
    keys={}
    for i in range(1,NL+1):
        for j in range(1,NS+1):
            base=358*(i-1)+223*(j-1)
            for d,first in zip(PAIRS[policy],('S','L')):
                v=base+d
                if v<N:
                    assert v not in keys
                    keys[v]=Bound(i,j,first)
    return keys


@lru_cache(maxsize=3)
def constant(policy):
    """Months captured by all histories. S-first at every comparison is a valid baseline."""
    base=direct_masks(tuple(range(1,6)))[tuple(PAIRS).index(policy)]
    return base & ~sum(1<<d for d in cells(policy))


def verdict(policy,v):
    if not 0<v<N:
        return 'outside'
    if v in cells(policy):
        return cells(policy)[v]
    return 'always' if (constant(policy)>>v)&1 else 'never'


def admissible(order,b):
    return order[b.short-1] < b.long if b.first=='S' else order[b.short-1]>=b.long


def schedules(bounds):
    """Count weakly increasing vectors b[j] of long steps before short step j."""
    lower=[0]*NS
    upper=[NL]*NS
    for b in bounds:
        j=b.short-1
        if b.first=='L':
            lower[j]=max(lower[j],b.long)
        else:
            upper[j]=min(upper[j],b.long-1)
    dp=[1]+[0]*NL
    for j in range(NS):
        running=0
        for i,prior in enumerate(dp):
            running+=prior
            dp[i]=running if lower[j]<=i<=upper[j] else 0
    return sum(dp)


def conflicts(b,c):
    l,s=(b,c) if b.first=='L' else (c,b)
    return l.first=='L' and s.first=='S' and l.short<=s.short and l.long>=s.long


def evaluate(policy,A,ks):
    variable={}
    missed=set()
    common=0
    for k in sorted(ks):
        b=verdict(policy,k-A)
        if b=='never':
            missed.add(k)
        elif b=='always':
            common+=1
        elif b!='outside':
            variable[k]=b
    pairs=[(k,l) for k,l in combinations(variable,2) if conflicts(variable[k],variable[l])]
    count=schedules(tuple(variable.values()))
    assert (count==0)==bool(pairs)
    return common,missed,variable,pairs,count


def row_masks(policy):
    flags=cells(policy)
    return [[sum(1<<v for v,b in flags.items()
                 if b.short==j and ((b.first=='L')==(n>=b.long)))
             for n in range(NL+1)] for j in range(1,NS+1)]


def verify_all():
    """Independently generate each 8274-bit forecast by the previous union algorithm."""
    exchanges()
    flags={p:row_masks(p) for p in PAIRS}
    assert schedules(())==TOTAL
    tests=[]
    for y,a in r.STARTS.items():
        for policy in PAIRS:
            for group in ((790,),(1048,),(790,1048),(994,),(994,1048),(919,1048),(919,932),(713,994),(1008,1048)):
                ks=[STUDY[t] for t in group]
                if min(ks)<=a-N or max(ks)>=a:
                    continue
                n,missed,var,pairs,count=evaluate(policy,a-N,ks)
                bits=previous.bits(ks,a-N)
                tests.append([y,policy,text(group),bits,len(var),len(missed),len(pairs),count if not missed else 0,0])
    groups={p:[w for w in tests if w[1]==p] for p in PAIRS}
    n=0
    for pos in combinations(range(1,26),5):
        n+=1
        order=[v-j for j,v in enumerate(pos,1)]
        s=direct_masks(pos)
        for p,mask in zip(PAIRS,s):
            constructed=constant(p)
            for i,k in enumerate(order):
                constructed|=flags[p][i][k]
            assert mask==constructed
            for test in groups[p]:
                if mask&test[3]==test[3]:
                    test[-1]+=1
    assert n==TOTAL
    assert all(w[-2]==w[-1] for w in tests)
    save('order_cases','anchor policy required_years variable common_misses conflicts feasible enumerated',
         [(*w[:3],*w[4:]) for w in tests])
    print('All',n,'forecasts per policy agree with the exchange formula and',len(tests),'case counts')


def lifetimes():
    # An older-only warning can occur only at one of these positions.
    cuts={g:{m-g for m in FIG if m>g and m-g not in FIG} for g in (223,358)}
    assert cuts=={223:{18,153},358:{18}}
    out=[]
    for after_long,after_short in product((0,18),(0,18,153)):
        grace={358:after_long,223:after_short}
        phases=[{(b+m)%1655 for b,g in zip(accumulate(rule,initial=0),rule)
                 for m in FIG if m<=g+grace[g]} for rule in r.MIX.values()]
        v=sorted(set.union(*phases)-set.intersection(*phases))
        for y,a in r.STARTS.items():
            ok=[i for i,f in enumerate(phases,1) if (K1048-a)%1655 in f]
            if K1048<a:
                n=0
                for suffix in product((358,223),repeat=5):
                    if any((m:=sum(suffix[i:])+K1048-a) in FIG and m<=g+grace[g] for i,g in enumerate(suffix)):
                        n+=comb(20,5-suffix.count(223))
                # Six short steps already exceed the furthest required backward distance.
                assert 6*223>a-K1048+405
            else:
                n=''
            out.append((y,after_long,after_short,len(phases[0]),len(v),text(v),text(ok),n))
    save('lifetimes','anchor keep_after_358 keep_after_223 cycle_warnings variable_count variable_residues phases_1048 orders_1048',out)


def report():
    T=targets()
    source=sources()
    inventory,cases=[],[]
    sample={int(w['k']) for w in rows('lunations',DATA) if 'order' in w['reason'].split()}
    dated=set()
    for y,a in r.STARTS.items():
        A=a-N
        for p in PAIRS:
            for v,b in sorted(cells(p).items()):
                k=A+v
                dated.add(k)
                pair=A+358*(b.long-1)+223*(b.short-1)+PAIRS[p][int(b.first=='S')]
                inventory.append((y,p,b.long,b.short,b.first,v,k,r.MONTHS[k],r.ECLIPSES.get(k,''),
                                  pair,int(pair<a),schedules([b]),int(k in source['fig2']),int(k in source['fig9']),
                                  *(int(k in T['north','S5',3,c]) for c in RULES)))
            for year,k in STUDY.items():
                b=verdict(p,k-A)
                if isinstance(b,Bound):
                    relation='variable'
                    first=b.first
                    l=b.long
                    s=b.short
                    n=schedules([b])
                else:
                    relation=b
                    first=l=s=''
                    n={'outside':'','never':0,'always':TOTAL}[b]
                cases.append((y,p,year,k,r.ECLIPSES[k],k-A,relation,l,s,first,n))
    assert sample<=dated
    assert all(k in r.MONTHS for k in dated-sample)
    save('order_cells','anchor policy long_step short_step required_first offset k new_moon_ut eclipse_tt paired_k paired_in_window feasible fig2 fig9 '+' '.join(RULES),inventory)
    save('order_date_test','anchor policy year k eclipse_tt offset status long_step short_step required_first feasible',cases)
    sums,proofs=[],[]
    conditions=[(key,s) for key,s in T.items() if key[0] in ('north','grid','USAC','PocoUinic')]
    conditions+=[(('study','NA','NA',name),s) for name,s in source.items()]
    for y,a in r.STARTS.items():
        A=a-N
        for policy in PAIRS:
            for (region,curve,h,criterion),s in sorted(conditions):
                n,missed,var,pairs,ok=evaluate(policy,A,s)
                key=(y,policy,region,curve,h,criterion)
                extra=evaluate(policy,A,s|{K1048}) if A<K1048<a else None
                sums.append((*key,n+len(missed)+len(var),n,len(missed),len(var),len(pairs),ok,
                             0 if missed else ok,extra[-1] if extra else '',
                             (0 if extra[1] else extra[-1]) if extra else '',text(sorted(missed)),text(sorted(var))))
                if curve in ('NA','S5') and h in ('NA',3):
                    for k,l in pairs:
                        proofs.append((*key,k,r.ECLIPSES[k],*var[k],l,r.ECLIPSES[l],*var[l]))
    save('order_constraints','anchor policy region curve horizon criterion targets always never variable conflicting_pairs variable_feasible all_feasible variable_plus_1048 all_plus_1048 never_k variable_k',sums)
    save('order_conflicts','anchor policy region curve horizon criterion k1 date1 long1 short1 first1 k2 date2 long2 short2 first2',proofs)
    print('Calendar cells',len(dated),'distinct absolute months',len(inventory),'policy-anchor memberships',len(dated-sample),'new in the overlap extension')


if __name__=='__main__':
    verify_all()
    lifetimes()
    report()

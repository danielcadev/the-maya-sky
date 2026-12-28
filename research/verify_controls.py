"""Independent finite checks on the controls for dates and lunar periods."""

from collections import Counter
from itertools import combinations,product
from fractions import Fraction
from math import comb,gcd
from coba_control import observations,solve,span
from coba_transfer import stations
from independent_sky import rows


def prefix_possible(d,m,limits):
    """Propagate feasible cumulative day ranges through fixed checkpoints."""
    pos=lo=hi=0
    for i,a,b in sorted(limits+[(m,d,d)]):
        lo=max(a,lo+29*(i-pos))
        hi=min(b,hi+30*(i-pos))
        if lo>hi:
            return False
        pos=i
    return True


def word_checks():
    for m in range(2,8):
        words=list(product((29,30),repeat=m))
        for d in range(29*m,30*m+1):
            matches=[w for w in words if sum(w)==d]
            for a,b in combinations(range(m+1),2):
                sums={(sum(w[:a]),sum(w[:b])) for w in matches}
                for s,t in product(range(29*a,30*a+1),range(29*b,30*b+1)):
                    w,idx=solve(d,m,[(a,s),(b,t)])
                    assert (w is not None)==((s,t) in sums)
                    assert (idx is not None)==any(((a*d+j)//m,(b*d+j)//m)==(s,t) for j in range(m))
    src=observations()
    series={r['label']:int(r['elapsed_days'])-int(r['age']) for r in src}
    assert list(series.values())==[-23,1382375,1386093]
    checks=rows('coba_schedules')
    assert len(checks)==288
    for w in checks:
        if w['example_word']:
            word=[30 if x=='L' else 29 for x in w['example_word']]
            assert len(word)==int(w['months']) and sum(word)==int(w['days'])
            e=list(map(int,w['example_errors'].split()))
            parts=w['sample'].split('_')
            n=list(map(int,w['elapsed_months'].split()))
            for i,z in enumerate(parts):
                assert span(word,n[i])==series[z]-series[parts[0]]+e[0]-e[i]
                if w['require_equal_c']=='1':
                    assert n[i]%6==0
                if w['glyph_a']!='ignore':
                    assert word[(n[i]-int(w['glyph_a']=='previous'))%len(word)]==30
        if w['sample']=='era_period_accession' and w['require_equal_c']=='1':
            assert bool(int(w['viable_error_vectors']))==(w['days'] in ('2392','11960'))
            assert int(w['floor_error_vectors'])==0
    # The long interval alone, for any order of 29- and 30-day months.
    for d,m,expected in ((59,2,{46987}),(1447,49,set()),(2392,81,{46938}),
                         (4400,149,{46939}),(11959,405,{46942}),(11960,405,{46938})):
        admitted=set()
        for n in range(1386114//30,1386118//29+1):
            q,r=divmod(n,m)
            least=max(29*r,d-30*(m-r))+q*d
            most=min(30*r,d-29*(m-r))+q*d
            if least<=1386118 and most>=1386114:
                admitted.add(n)
        assert admitted==expected
    assert 958*1447-4*29==1386110
    assert 46938+42==116*405==580*81
    assert 116*11960-1386116==1244
    print('Verified arbitrary month words, calendar witnesses and the 42-month test')


def exact_transfers():
    # Unlike the main algorithm, try each integer starting day and propagate
    # day ranges in one direction. Check all exact-age and ±1 cases.
    tables=stations()
    seen=0
    for w in rows('coba_transfer'):
        d,m,h,e=map(int,(w['days'],w['months'],w['day_tolerance'],w['age_tolerance']))
        table=tables[w['reading']]
        limits=[(0,0,0),(m,d,d)]
        for k,t in table.items():
            q,r=divmod(k,m)
            limits.append((r,t-q*d-h,t-q*d+h))
        valid=prefix_possible(d,m,limits)
        assert valid==bool(int(w['table_possible']))
        err=set()
        phases=set()
        hits=0
        if valid:
            for u in range(m):
                # Bound the day of the Era month from the closest earlier checkpoint.
                i,a,b=max(z for z in limits if z[0]<=u)
                candidates=[v for v in range(a+29*(u-i),b+30*(u-i)+1)
                            if prefix_possible(d,m,limits+[(u,v,v)])]
                for error in product(range(-e,e+1),repeat=3):
                    ops=[(u,0),(u+46812,1382398+error[0]-error[1]),(u+46938,1386116+error[0]-error[2])]
                    if w['glyph_a']!='ignore':
                        sign=1 if w['glyph_a']=='current' else -1
                        ops+=[(n+sign,j+30*sign) for n,j in ops]
                    for v in candidates:
                        test=[]
                        for n,j in ops:
                            q,i=divmod(n,m)
                            t=v+j-q*d
                            test.append((i,t,t))
                        if prefix_possible(d,m,limits+test):
                            err.add(error)
                            phases.add(u)
                            hits+=1
                            break
        assert (hits,len(err),len(phases))==tuple(int(w[k]) for k in ('combinations','error_vectors','rotations'))
        seen+=1
    print('Verified',seen,'joint month cases by independent day propagation')


def period_checks():
    models=rows('clock_transfer')[:39]
    items=rows('route_targets')
    allowed={(int(w['days']),int(w['months']),int(w['b'])) for w in models}
    for row in rows('clock_limits'):
        pts=[(int(w['month']),int(w['days'])) for w in items if w['fit']=='1'
             or (row['sample']!='four' and w['extra']=='1') or row['sample']=='all']
        pts.sort(key=lambda z:-abs(z[0]))
        tol=int(row['tolerance'])
        # Use the longest single displacement, then test each candidate b.
        k,t=pts[0]
        result=set()
        for q in range(1,406):
            p0=q*t//k
            for p in range(p0-1,p0+2):
                if gcd(p,q)!=1 or abs(k*p-t*q)>=(1+tol)*q:
                    continue
                for b in range(q):
                    if all(abs((n*p+b)//q-d)<=tol for n,d in pts):
                        result.add((p,q,b))
        assert len(result)==int(row['distinct_clocks'])
        assert len({r[:2] for r in result})==int(row['reduced_periods'])
        if row['sample']=='eleven' and not tol:
            assert allowed==result and len(result)==39
    period_rows=rows('clock_eight')
    assert len(period_rows)==139 and sum(w['north']=='1' for w in period_rows)==11
    for w in period_rows:
        n=int(w['k'])+13216
        predicted=[2061274+(n*int(z['days'])+int(z['b']))//int(z['months']) for z in models]
        assert predicted==list(map(int,w['dates_by_clock'].split()))
        if w['north']=='1':
            assert max(abs(v-int(w['local_jdn'])) for v in predicted)<=1
            assert predicted[0]==predicted[1]
    dates=rows('clock_dates')
    for w in rows('clock_transfer'):
        selected=[z for z in dates if w['era']==z['era'] and
                  (w['rule']=='overlap' or z[w['rule']]=='1')]
        errors=[int(z['errors_by_clock'].split()[int(w['clock'])]) for z in selected]
        assert len(errors)==int(w['targets'])==int(w['within_one'])
        assert max(map(abs,errors))<=1 and errors.count(0)==int(w['exact'])
    print('Recounted all floor models, 139 phase-sensitive months and 273 transfer events')


def date_checks():
    # Check date intervals with exact fractions and the target day included as
    # a fourth constraint. Check the two boundary days and their neighbors.
    pool=[(-int(w['months_before']),-int(w['days_before'])) for w in rows('date_earlier')]
    assert len(pool)==34
    outcomes=Counter()
    table=rows('date_triples')
    assert len(table)==comb(34,3)
    for idx,w in zip(combinations(range(34),3),table):
        assert idx==tuple(int(w[z]) for z in ('first','second','third'))
        pts=[pool[i] for i in idx]
        for tol in (0,1):
            low=max(Fraction(29),*(Fraction(t-s-1-2*tol,j-i) for (i,s),(j,t) in combinations(pts,2)))
            high=min(Fraction(30),*(Fraction(t-s+1+2*tol,j-i) for (i,s),(j,t) in combinations(pts,2)))
            if low>=high:
                assert not tol and w['outcome']=='inconsistent' and not w['low'] and not w['high']
                continue
            a,b=(int(w[z]) for z in (('low','high') if not tol else ('relaxed_low','relaxed_high')))
            if tol:
                assert a<0<b
            for predicted in (a-1,a,b,b+1):
                lower=max(low,*(Fraction(predicted-s-1-tol,-i) for i,s in pts))
                upper=min(high,*(Fraction(predicted-s+1+tol,-i) for i,s in pts))
                assert (lower<upper)==(a<=predicted<=b)
        outcomes[w['outcome']]+=1
    assert outcomes=={'inconsistent':82,'ambiguous':5778,'correct':94,'wrong':30}
    report=rows('date_selection')
    assert all(sum(int(r[z]) for z in outcomes)==int(r['triples'])==comb(int(r['candidates']),3)
               for r in report)
    assert len(report)==128 and report[0]['k']=='-11766'
    assert sum(int(w['correct'])>0 for w in report[1:])==121
    assert sum(int(w['wrong'])>0 for w in report[1:])==106
    assert sum(w['fixed_outcome']=='correct' for w in report[1:])==1
    print('Verified all 5,984 date triples at both tolerances and the transfer counts')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Use Python without -O.')
    word_checks()
    exact_transfers()
    period_checks()
    date_checks()

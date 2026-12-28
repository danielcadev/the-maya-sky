"""Arithmetic controls. Exact phases, a family of fixed means and reconstruction tests."""
from collections import Counter
from fractions import Fraction
from itertools import accumulate,combinations

from adjust_data import (BASE, CLOCKS, FIG, G, LABELS, LOW, MOONS, NOM, RAW, SIZES, UP,
                         delta, load, raw_ok, save, text)
from adjust_cycles import READINGS,shift

RATES=((59,2),(1447,49),(2392,81),(4400,149),(886,30),(1565,53),(3986,135),
       (11959,405),(11960,405),(2953059,100000))


def fit_score(seq):
    s=[sum(a==b for a,b in zip(seq,series)) for series in (FIG,LABELS,UP)]
    u=sum(a==b for a,b in zip(seq,RAW) if b is not None)
    n=sum(raw_ok(row,d+BASE) for row,d in zip(G,seq))
    return (*s,u,n,sum(a==b for a,b in zip(delta(seq),LOW)))


def fixed(x,y,by_col=False):
    ix=list(range(1,70)) if by_col else MOONS
    # All phases in each interval give the same vector of calendar dates.
    edges=sorted({(-i*x)%y for i in ix}|{0,y})
    for b,c in zip(edges,edges[1:]):
        yield b,c-b,[(i*x+b)//y for i in ix]


def guthe(delayed=False,at=()):
    full=[]
    for k in (1,2,3):
        for j,n in enumerate([47,47,41]):
            lengthen=(38 if delayed and j==0 and k==1 else 32) if n==47 else (40 if k in at else -1)
            full.extend(30 if i%2 or i==lengthen else 29 for i in range(1,n+1))
    return full


def positional(word):
    a=list(accumulate(word,initial=0))
    return [a[i%len(word)]+(i//len(word))*a[-1] for i in MOONS]


def rotations(word):
    for i in range(len(word)):
        yield i,1,positional(word[i:]+word[:i])


def families():
    for x,y in RATES:
        yield 'days_per_month_'+str(x)+'_'+str(y),fixed(x,y)
    yield 'season_17331_100',fixed(17331,100,True)
    yield 'season_11958_69',fixed(11958,69,True)
    w=[int(a['d'+str(i)]) for a in load('monuments/groups') for i in range(1,7)]
    assert sum(w[:53])==1565 and sum(w[:30])==886
    yield 'VM_53',rotations(w[:53])
    yield 'VM_30',rotations(w[:30])
    for label,p,k in [('15_17_49',49,1),('15_17_81',81,2),('15_17_149',149,2)]:
        size=(p+2*k)//17
        words=set()
        for combo in combinations(range(size),k):
            pat=tuple(30-j%2 for i in range(size) for j in range(15 if i in combo else 17))
            assert len(pat)==p
            for j in range(p):
                words.add(pat[j:]+pat[:j])
        yield label,((i,1,positional(list(v))) for i,v in enumerate(sorted(words)))
    for name,delay,extra in [('guthe_upper',False,()),('guthe_first',False,(1,)),
                             ('guthe_end',False,(1,3)),('delayed_first',True,(1,)),
                             ('delayed_end',True,(1,3))]:
        yield name,[(0,1,positional(guthe(delay,extra)))]
    for label in ('fig7_printed','step258','step264'):
        yield label,[(0,1,READINGS[label])]


def model_report():
    short,detail=[],[]
    def summary(v):
        f=[v[MOONS.index(m)] for m in (23,65,88,135,223,358,405)]
        return (*f,*fit_score(v),text(m for m,a,b in zip(MOONS,v,FIG) if a!=b))
    for label,gen in families():
        a=list(gen)
        k=sum(w for _,w,_ in a)
        tallies=Counter()
        best=[0]*6
        peak=-1
        for i,w,v in a:
            row=summary(v)
            detail.append((label,i,w,*row))
            score=row[7:13]
            best=[max(t,b) for t,b in zip(score,best)]
            tallies['fig_all']+=int(score[0]==69)*w
            tallies['within1']+=int(all(abs(d-u)<=1 for d,u in zip(v,FIG)))*w
            tallies['65']+=int(v[10]==1919)*w
            tallies['both']+=int(v[10]==1919 and v[3]==679)*w
            tallies['triple']+=int(v[10]==1919 and v[3]==679 and v[14]==2599)*w
            tallies['to65']+=int(v[:11]==FIG[:11])*w
            if v[10]==1919:peak=max(peak,score[0])
        short.append((label,k,len(set(tuple(v) for i,w,v in a)),tallies['65'],tallies['both'],
                      tallies['triple'],tallies['to65'],*best,tallies['fig_all'],tallies['within1'],peak))
    save('mechanisms','family phases distinct_vectors at65 at23_65 at23_65_88 fig_to_65 best_fig '
         'best_lifted best_amended best_reported_upper best_reported_first best_reported_lower '
         'all_figure within_one_figure best_fig_requiring_1919',short)
    save('phase_scores','family start weight d23 d65 d88 d135 d223 d358 d405 fig lifted amended '
         'upper_read first_read lower_read disagree_figure_months',detail)
    assert positional(guthe())==UP and positional(guthe(False,(1,)))==LABELS
    assert positional(guthe(True,(1,)))==FIG


def added_days():
    # Within each segment try every replacement of exactly one 29-day month by 30.
    # Segment boundaries are given by the template. No extrapolation to other calendars.
    table=[]
    for label,seq in {**CLOCKS,'fig_end':READINGS['fig_end'],'guthe_end':READINGS['guthe_end']}.items():
        baseline=0
        for third in range(3):
            start=third*135
            for n in (47,47,41):
                xs={m-start:d-baseline for m,d in zip(MOONS,seq) if start<m<=start+n}
                assert n in xs
                valid=[]
                for choice in [0]+list(range(2,n+1,2)):
                    if all(29*r+(r+1)//2+int(0<choice<=r)==d for r,d in xs.items()):
                        valid.append(choice+start if choice else 0)
                table.append((label,third+1,start,n,xs[n],len(valid),text(valid)))
                baseline+=xs[n]
                start+=n
    save('month_options','reading third start length days placements absolute_months_zero_none',table)


def any_rate(points):
    '''Exact maximum number of matches with any common slope and a phase in [0,1).

    At a feasible solution lower its intercept until at least one matched
    point is on the lower edge. If that point is (i,d), the intercept is d-i*r.
    Other matches then impose half-open intervals on r. Sweep their endpoints.
    Include the origin as a compulsory match and 29 <= r <= 30.
    '''
    best=(-1,None,None)
    xy=[(0,0),*points]
    for i,d in xy:
        # The value at each boundary can differ from both its left and right limits.
        cuts={Fraction(29),Fraction(30)}
        for j,e in xy:
            if i==j:continue
            cuts.update(a for a in (Fraction(e-d,j-i),Fraction(e-d+1,j-i)) if 29<=a<=30)
        cuts=sorted(cuts)
        for r in cuts+[(a+b)/2 for a,b in zip(cuts,cuts[1:])]:
            x,y=r.numerator,r.denominator
            b=d*y-i*x
            if not 0<=b<y:continue
            score=sum((j*x+b)//y==v for j,v in points)
            if score>best[0]:best=(score,r,Fraction(b,y))
    return best


def variable():
    out=[]
    for k,v in {**READINGS,'upper_read':RAW}.items():
        for span in (65,405):
            xy=[(m,d) for m,d in zip(MOONS,v) if d is not None and m<=span]
            score,r,b=any_rate(xy)
            fail=text(m for m,d in xy if int(m*r+b)!=d)
            out.append((k,span,len(xy),score,len(xy)-score,str(r),str(b),fail))
    save('any_rate','reading through available best_exact min_errors example_slope '
         'example_phase missed',out)


if __name__=='__main__':
    model_report()
    added_days()
    variable()
    print('Compared mean clocks, block templates and all single-rate models.')

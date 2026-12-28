"""All rotations of an arbitrary 29/30 word with two sources of day constraints."""

from itertools import product
import csv
from coba_control import ROOT,choices,observations,solve,span,write


def stations():
    with (ROOT/'data'/'stations.csv').open() as f:
        table={int(w['lunation']):int(w['days_fig1']) for w in csv.DictReader(f)}
    with (ROOT/'data'/'evidence'/'guthe_1921.csv').open() as f:
        guthe=[int(w['upper_edited']) for w in csv.DictReader(f)]
    assert len(table)==len(guthe)==69
    return {'figure':table,'Guthe':dict(zip(table,guthe))}


def tighten(m,limits):
    """The number of 30-day months in a prefix has increments 0 or 1."""
    lower=[0]*(m+1)
    upper=list(range(m+1))
    for i,a,b in limits:
        lower[i]=max(lower[i],a)
        upper[i]=min(upper[i],b)
    for i in range(1,m+1):
        lower[i]=max(lower[i],lower[i-1])
        upper[i]=min(upper[i],upper[i-1]+1)
    for i in range(m-1,-1,-1):
        lower[i]=max(lower[i],lower[i+1]-1)
        upper[i]=min(upper[i],upper[i+1])
    if all(x<=y for x,y in zip(lower,upper)):
        return lower,upper


def station_limits(d,m,table,tol):
    size=d-29*m
    limits=[(m,size,size)]
    for n,t in table.items():
        q,r=divmod(n,m)
        h=t-29*n-q*size
        limits.append((r,h-tol,h+tol))
    return limits


def candidates(d,m,delta,a,obs):
    """The same C numeral at all three dates requires multiples of six months."""
    points=[(0,0)]
    first=int(obs[0]['age'])+delta[0]
    for w,e in zip(obs[1:],delta[1:]):
        gap=int(w['elapsed_days'])-int(w['age'])-e+first
        n,=choices(gap,d,m,True)
        points.append((n,gap))
    assert [n for n,t in points]==[0,46812,46938]
    if a:
        points+=[(n+a,t+30*a) for n,t in points]
    assert solve(d,m,points)[0] is not None
    return points


def allowed(d,m,bounds,points,u):
    """Place the Era month at Dresden offset u. Only X[u] is unknown.

    The translated fixed points satisfy the pairwise slope constraints because
    they extend to a word on their own. Bounds already include every station.
    """
    lower,upper=bounds
    lo,hi=lower[u],upper[u]
    fixed=[]
    for n,t in points:
        q,r=divmod(u+n,m)
        z=t-29*n-q*(d-29*m)
        fixed.append((r,z))
        lo=max(lo,lower[r]-z)
        hi=min(hi,upper[r]-z)
        if lo>hi:
            return None
    return [(r,z+lo,z+lo) for r,z in fixed]


def run():
    obs=observations()
    result=[]
    for (d,m),(name,table),tol in product(((2392,81),(11960,405)),stations().items(),(1,2)):
        limits=station_limits(d,m,table,tol)
        bounds=tighten(m,limits)
        for a,budget in product((0,1,-1),(0,1)):
            phases=set()
            errors=set()
            best=None
            hits=0
            if bounds:
                corrections=sorted(product(range(-budget,budget+1),repeat=3),key=lambda e:sum(map(abs,e)))
                for delta in corrections:
                    points=candidates(d,m,delta,a,obs)
                    for u in range(m):
                        forced=allowed(d,m,bounds,points,u)
                        if forced is None:
                            continue
                        hits+=1
                        phases.add(u)
                        errors.add(delta)
                        if best is None:
                            low,_=tighten(m,limits+forced)
                            word=tuple(29+y-x for x,y in zip(low,low[1:]))
                            assert sum(word)==d and set(word)=={29,30}
                            assert all(span(word,n+u)-span(word,u)==t for n,t in points)
                            assert max(abs(span(word,n)-t) for n,t in table.items())<=tol
                            best=(u,' '.join(map(str,delta)),''.join('L' if t==30 else 'S' for t in word))
            result.append((d,m,name,tol,int(bool(bounds)),{0:'ignore',1:'current',-1:'previous'}[a],
                           budget,len(errors),len(phases),hits,*(best or ('','',''))))
    write('coba_transfer','days months reading day_tolerance table_possible glyph_a '
          'age_tolerance error_vectors rotations combinations era_offset age_errors example_word',result)
    return result


if __name__=='__main__':
    for row in run():
        if row[5]=='ignore':
            print('Joint transfer',row[:10])

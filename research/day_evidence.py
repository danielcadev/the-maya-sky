"""Do continuous day counts add evidence beyond the station month?"""
from collections import Counter,defaultdict
from itertools import combinations,product
from math import comb
import restarts as r
from calendar_evidence import FIG
from independent_sky import NORTH,rows,save
from phase_evidence import MIX, K790,K1048,POLICIES,GRACE,PERIODS,text
from order_evidence import NL,NS,N,TOTAL

DATES=(K790,K1048)
DAY_SETTINGS=tuple(product((-1,0,1),(0,1)))
RESOLUTION=((None,None),)+DAY_SETTINGS
STEP={223:(0,1),358:(1,0)}


def local_dates():
    wanted={K790:'PocoUinic',K1048:'Chichen',**{k:'Chichen' for k in r.STARTS.values()}}
    found={int(q['k']):int(q['local_jdn']) for q in rows('sky')
           if q['curve']=='S5' and q['horizon']=='3' and wanted.get(int(q['k']))==q['site']}
    assert found=={k:r.jdn(r.ECLIPSES[k]) for k in wanted}
    return found


def count_paths(grid):
    """Collect bitwise unions of warnings along each path, merging equal states."""
    dp=defaultdict(Counter)
    dp[0,0][0]=1
    for i,j in product(range(NL+1),range(NS+1)):
        for g,(di,dj) in STEP.items():
            if i+di<=NL and j+dj<=NS:
                add=grid[i,j,g]
                dest=dp[i+di,j+dj]
                for mask,total in dp[i,j].items():
                    dest[mask|add]+=total
    return dp[NL,NS]


def backward_check(a,local):
    """Direct enumeration from the endpoint, all three clocks and policies at once."""
    # Cache each backward edge. State variables here count steps already undone.
    indexed={}
    totals=Counter()
    clocks=list(r.CLOCKS)
    for pos in combinations(range(1,NL+NS+1),NS):
        s=0
        mask=0
        for u in range(NL+NS):
            g=223 if u+1 in pos else 358
            key=(u,s,g)
            if key not in indexed:
                longs=u-s+(g==358)
                shorts=s+(g==223)
                origin=a-358*longs-223*shorts
                value=0
                for idx,k in enumerate(DATES):
                    m=k-origin
                    if not a-N<k<a or m not in FIG:
                        continue
                    for cp,clock in enumerate(clocks):
                        units=r.CLOCKS[clock]
                        if units:
                            day=local[a]-longs*units[358]-shorts*units[223]
                            day+=units[g] if m==g else r.STATIONS[m][1]
                        else:
                            day=local[a]+round((k-a)*29.53059)
                        for pp,policy in enumerate(POLICIES):
                            if m-g>GRACE[policy]:
                                continue
                            start=((cp*3+pp)*2+idx)*len(RESOLUTION)
                            value|=1<<start
                            for n,(shift,tol) in enumerate(DAY_SETTINGS,1):
                                if local[k]-tol<=day+shift<=local[k]+tol:
                                    value|=1<<(start+n)
                indexed[key]=value
            mask|=indexed[key]
            s+=g==223
        totals[mask]+=1
    assert sum(totals.values())==TOTAL
    return totals


def order_days(local):
    detail=[]
    scores=[]
    width=2*len(RESOLUTION)
    for y,a in r.STARTS.items():
        check=backward_check(a,local)
        for q,(clock,policy) in enumerate(product(r.CLOCKS,POLICIES)):
            units=r.CLOCKS[clock]
            if units:
                zero=local[a]-NL*units[358]-NS*units[223]
            grid=defaultdict(int)
            for i,j in product(range(NL+1),range(NS+1)):
                origin=a-N+i*358+j*223
                for g,(di,dj) in STEP.items():
                    if i+di>NL or j+dj>NS:
                        continue
                    for idx,k in enumerate(DATES):
                        m=k-origin
                        if not a-N<k<a or m not in FIG or m>g+GRACE[policy]:
                            continue
                        if units:
                            day=zero+i*units[358]+j*units[223]
                            day+=units[m] if m==g else r.STATIONS[m][1]
                        else:
                            day=local[a]+round(29.53059*(k-a))
                        diff=day-local[k]
                        ways=comb(i+j,j)*comb(NL+NS-i-j-1,NS-j-dj)
                        detail.append((y,policy,clock,r.ECLIPSES[k],i,j,g,m,diff,ways))
                        for n,(shift,tol) in enumerate(RESOLUTION):
                            if shift is None or abs(diff+shift)<=tol:
                                grid[i,j,g]|=1<<(n+idx*len(RESOLUTION))
            summary=count_paths(grid)
            direct=Counter()
            for mask,count in check.items():
                direct[(mask>>(width*q))&((1<<width)-1)]+=count
            assert summary==direct and sum(summary.values())==TOTAL
            def hits(query):
                return sum(n for m,n in summary.items() if m&query==query)
            for n,(shift,tol) in enumerate(RESOLUTION):
                x=1<<n
                z=x<<len(RESOLUTION)
                scores.append((y,policy,clock,'month' if n==0 else 'day',shift,tol,hits(x),
                               hits(z) if K1048<a else '',hits(x|z) if K1048<a else ''))
    save('dated_orders','anchor policy clock resolution shift tolerance hits_790 hits_1048 both',scores)
    save('dated_edges','anchor policy clock date earlier_long earlier_short gap month warning_minus_local paths_using_edge',detail)
    print('Daily order tests',len(scores),'with independent backward enumeration',flush=True)


def comparison(targets,warnings,shift,tolerance):
    variable=common=split=retained=lost=0
    hit_sets=[set() for _ in warnings]
    for k,local in targets.items():
        available=sum(bool(w.get(k)) for w in warnings)
        hit=[any(abs(d+shift-j)<=tolerance for d in w.get(k,()) for j in local) for w in warnings]
        total=sum(hit)
        for i,ok in enumerate(hit):
            if ok:
                hit_sets[i].add(k)
        if available==5:
            common+=1
            split+=0<total<5
            lost+=total==0
        elif available:
            variable+=1
            retained+=total>0
    return (len(targets),common,variable,split,lost,retained,len(set(map(frozenset,hit_sets))),*map(len,hit_sets))


def phase_days(local):
    pools=defaultdict(lambda:defaultdict(set))
    for w in rows('sky'):
        if w['site'] in NORTH and w['curve']=='S5' and w['horizon']=='3':
            for name in ('overlap','linear_area'):
                if w[name]=='1':
                    pools[name][int(w['k'])].add(int(w['local_jdn']))
    totals,examples=[],[]
    low,high=r.window(PERIODS[-1])
    for y,a in r.STARTS.items():
        for clock in r.CLOCKS:
            warnings=[]
            for rule in MIX:
                schedule=defaultdict(set)
                for k,j,_,_ in r.issue(a,rule,'intended','retain',low,high,clock):
                    schedule[k].add(j)
                warnings.append(schedule)
            for k in DATES:
                offsets=[text(sorted(j-local[k] for j in w.get(k,()))) for w in warnings]
                examples.append((y,clock,r.ECLIPSES[k],*offsets))
            for period in PERIODS:
                lo,hi=r.window(period)
                for name,pool in pools.items():
                    data={k:d for k,d in pool.items() if lo<=k<=hi and k!=a}
                    for shift,tol in DAY_SETTINGS:
                        result=comparison(data,warnings,shift,tol)
                        if clock=='mean':
                            assert result[3]==0
                        totals.append((y,clock,period,name,shift,tol,*result))
    save('dated_phases','anchor clock period criterion shift tolerance targets common_months variable_months common_split common_lost variable_retained signatures '+' '.join(MIX),totals)
    save('dated_cases','anchor clock date '+' '.join(MIX),examples)


if __name__=='__main__':
    local=local_dates()
    order_days(local)
    phase_days(local)


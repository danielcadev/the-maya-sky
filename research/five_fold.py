"""A within-table control using three spans of 135 lunar months."""
from collections import Counter
from itertools import combinations, product
from five_core import (BOUND, COL, DAY, FIXED, FULL, NODE, SCALE, YEARS, centered, cycle_runs, forms,
                       issued, measures, r, save, scores, signature, text)
from five_calendar import calendars, paths
from role_evidence import PIC

TRIPLES = {i:{i,i+135,i+270} for i in range(1,136)}


def nearest(s,size):
    # For fixed cardinality the nearest periodic sets maximize retained members.
    weight = {i:len(t&s) for i,t in TRIPLES.items()}
    cut = sorted(weight.values(),reverse=True)[size-1]
    fixed = {i for i,x in weight.items() if x>cut}
    optional = [i for i,x in weight.items() if x==cut]
    for subset in combinations(optional,size-len(fixed)):
        yield set.union(*(TRIPLES[x] for x in fixed|set(subset)))


def possible(s,d):
    # A single center must select exactly the specified members. At each
    # unlisted month propagate both admissible day counts to the next endpoint.
    known = {m:centered(d[m]*SCALE,NODE) for m in sorted(FULL)}
    low = max(known[m] for m in FULL&s)-BOUND
    high = min(known[m] for m in FULL&s)+BOUND
    if low>high:
        return False,False,0,''
    points = {low,high}
    allpaths,values = paths(d)
    for v in [*known.values(),*(centered(u*SCALE,NODE) for x in values.values() for u in x[-1])]:
        points.update(k for k in (v-BOUND,v+BOUND) if low<=k<=high)
    # Work in half-ticks to test the open gaps between consecutive breakpoints.
    test = sorted(points)
    centers = sorted({2*k for k in points}|{a+b for a,b in zip(test,test[1:])})
    exact_written = False
    best,at = 0,''
    for c in centers:
        if any((abs(2*x-c)<=2*BOUND)!=(m in s) for m,x in known.items()):
            continue
        exact_written = not s-FULL
        current = Counter({0:1})
        for m in range(1,406):
            following = Counter()
            for before,n in current.items():
                for day in (before+29,before+30):
                    if m in d and day!=d[m]:
                        continue
                    inside = abs(2*centered(day*SCALE,NODE)-c)<=2*BOUND
                    if inside==(m in s):
                        following[day]+=n
            current = following
            if not current:
                break
        count = sum(current.values())
        assert count<=allpaths
        if count>best:
            best,at = count,c/(2*SCALE)
    return True,exact_written,best,at


def sections():
    modules,series,numbers,sim = [],[],[],[]
    for q,t in TRIPLES.items():
        if not t&FULL:
            continue
        modules.append((q,signature(t),signature(t&FULL),signature(t-FULL),len(t&FULL),
                        *(signature(t&s) for s in forms().values())))
    for j in range(3):
        for i in range(7):
            m = 70+j*135+6*i
            series.append((j+1,i,m,COL.get(m,''),int(m in FULL),DAY.get(m,''),
                           PIC.get(COL.get(m),''),*(int(m in s) for s in forms().values())))
    for (tag,s),size in product(forms().items(),(18,19)):
        candidates = list(nearest(s,size))
        for j,t in enumerate(candidates,1):
            key = (tag,3*size,j,len(candidates),len(t^s),signature(t-s),signature(s-t),
                   signature(t-FULL))
            rr = cycle_runs(t,405)
            assert all((m+135-1)%405+1 in t for m in t)
            for name,d in calendars().items():
                ok,exact,count,center = possible(t,d)
                assert ok or not exact
                numbers.append((*key,name,text(map(len,rr)),sum(len(g)==5 for g in rr),
                                int(ok),int(exact),int(count>0),count,center))
            lo,hi = r.window(r.MAIN)
            goals = {k for k in measures()['solar_north'] if lo<=k<=hi}
            for y,rule in product(YEARS,FIXED):
                a = r.STARTS[y]
                z = issued(t,rule,'retain',a,lo,hi)
                before = issued(s,rule,'retain',a,lo,hi)
                if rule=='405':
                    assert z=={k for k in range(lo,hi+1) if (k-a-1)%135+1 in t}
                sim.append((*key,y,rule,*scores(z,goals),len(z-before),len(before-z),
                            len((z-before)&goals),len((before-z)&goals)))
    save('fold','residue triple written unlisted present base55 band5 band6 upper3',modules)
    save('three_sections','section step month column written fig1 picture_after base55 band5 band6 upper3',series)
    head='list positions choice alternatives changes added removed unlisted '
    save('symmetric',head+'clock run_sizes fives chosen_written_fit exact_on69 exact_on405 '
         'max_paths_at_one_center example_center',numbers)
    save('symmetric_scores',head+'anchor rule opportunities hits warnings misses unmatched '
         'hits_per100 added_warnings lost_warnings added_hits lost_hits',sim)


if __name__=='__main__':
    sections()
    print('Minimum changes and every admissible 29/30-day completion checked.')

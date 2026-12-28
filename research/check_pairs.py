"""Reproduce the two-date exclusion without choosing an anchor or a step budget.

Run 'python3 -B check_pairs.py' in the extracted archive. Read-only, CPU, offline.
"""
from collections import defaultdict
from itertools import combinations
from bessel_bounds import can_reach
from phase_evidence import (FIG, FULL, PRINTED, MIX, POLICIES, NORTH, K1048,
                            forecast, rows, sources)
import restarts as r


def possible(mask, limit):
    # The two issuing starts may appear in either time order if their lives overlap.
    spread=max(mask)-min(mask)
    gaps={a-b for a in mask for b in mask}
    starts={0}
    for x in range(limit+spread+1):
        if x in starts:
            starts.update((x+223,x+358))
    return {abs(s+g) for s in starts for g in gaps if abs(s+g)<=limit}


def direct_pairs(n,mask):
    # For n > 399 the earlier warning must come from the earlier table.
    assert n>399
    return [(a,b,x,y) for a in range((n+399)//358+1)
            for b in range((n+399-358*a)//223+1) for x in sorted(mask)
            if (y:=n+x-358*a-223*b) in mask]


def cycle(month,base):
    return (month-base-1)%405+1


def joint_witness(events, anchor):
    """Construct a free ordering through a required start and check the whole union."""
    from bisect import bisect_right
    targets=sorted(events)
    first,last=targets[0],targets[-1]
    assert first<anchor<last
    paths={(a,0):(a,) for a in range(first-405,first)}
    for a in range(first-405,last):
        for old in (0,223,358):
            path=paths.get((a,old))
            if not path:
                continue
            for step in (223,358):
                if a<anchor<a+step:
                    continue
                # Two steps exceed 405, so only the preceding table can overlap.
                here=targets[bisect_right(targets,a):bisect_right(targets,a+step)]
                if any(k-a not in FIG and (not old or k-a+old not in FIG) for k in here):
                    continue
                if a+step>=last:
                    assert anchor in path
                    assert all(y-x in (223,358) for x,y in zip(path,path[1:]))
                    assert events<={x+m for x in path for m in FIG}
                    return path
                paths.setdefault((a+step,step),path+(a+step,))
    return None



def run():
    lo,hi=r.window('0356-1500')
    sky=defaultdict(list)
    for w in rows('sky'):
        k=int(w['k'])
        if lo<=k<=hi and w['site'] in NORTH:
            sky[k].append(w)
    baseline={k for k,v in sky.items() if any(w['curve']=='S5' and w['horizon']=='3' for w in v)}
    assert (len(sky),len(baseline))==(434,402)
    ok=possible(FIG,hi-lo)
    catalog=sorted(k for k in r.ECLIPSES if lo<=k<=hi and abs(k-K1048) not in ok)
    assert len(catalog)==211
    local=set(catalog)&sky.keys()
    expected={r.LOOKUP[d] for d in ('0919-02-03','0973-03-07','0976-12-23')}
    assert local==expected==baseline.intersection(catalog)
    assert local.isdisjoint(sources()['fig2']|sources()['fig9'])
    # Continuous rotation control, separate from the sampled DE441 tracks.
    for k in catalog:
        for site in NORTH:
            assert can_reach(k,site,0.)[0]==('yes' if k in local else 'no')
    print('Incompatible global dates',len(catalog),'northern opportunities',len(local))
    for k in sorted(local):
        d=K1048-k
        assert not direct_pairs(d,FIG) and direct_pairs(d,FULL)
        assert direct_pairs(d,FIG-{376}|{23})
        assert all(can_reach(k,site,.25)[0]=='no' for site in NORTH)
        areas=[float(w['area']) for w in sky[k]]
        assert len(areas)==72
        print(r.ECLIPSES[k],d,'months, peak area %.2f to %.2f percent'%(100*min(areas),100*max(areas)))
    # A selection check on all pairs, not only the ones containing 1048.
    for sample in (baseline,sources()['fig2'],sources()['fig9']):
        assert all(lo<=k<=hi for k in sample)
        count=sum(abs(b-a) not in ok for a,b in combinations(sample,2))
        print('Pair exclusions for',len(sample),'events:',count)
        assert count==(63 if sample==baseline else 0)

    union=sources()['fig2']|sources()['fig9']
    assert len(union)==148
    for year in (1083,1116):
        witness=joint_witness(union,r.STARTS[year])
        assert witness is not None
        print('Joint coverage',year,'start k',witness[0],'gaps',*(v-u for u,v in zip(witness,witness[1:])))
    assert all(direct_pairs(1603,FIG|{m}) for m in FULL-FIG)
    print('Every single added connecting station admits the 919 and 1048 pair.')
    dates=sorted(local|{K1048})
    placements=[m for m in sorted(FIG) if all(cycle(k,K1048-m) in FIG for k in dates)]
    assert placements==[59,106,241,376]
    assert all(cycle(K1048,a) not in FIG for a in r.STARTS.values())
    later_start,_=r.window('1151-1500')
    later={k for k in baseline if later_start<=k}
    assert len(later)==127
    for m in placements:
        a=K1048-m
        hits=sum(cycle(k,a) in FIG for k in later)
        print('405 start',r.ECLIPSES[a],'stations',[cycle(k,a) for k in dates],
              'start settings',len(sky.get(a,[])),'later',hits,'of',len(later))
    # Distinguish the two fixed, periodic starts. No claim for irregular orders.
    robust=None
    for mask in (FIG,FULL,set.union(*map(set,PRINTED))):
        for policy in POLICIES:
            phases=[forecast(j,mask,policy) for j in MIX]
            opposite=set()
            for k in sky:
                if k in (r.STARTS[1083],r.STARTS[1116]):
                    continue
                scores=tuple(sum((k-r.STARTS[y])%1655 in f for f in phases) for y in (1083,1116))
                if abs(scores[0]-scores[1])==5:
                    opposite.add((k,scores))
            if robust is None:
                assert len(opposite)==11
                robust=opposite
            else:
                robust&=opposite
    assert robust=={(r.LOOKUP['0673-04-22'],(5,0))}
    print('Stable split across nine variants:',[(r.ECLIPSES[k],v) for k,v in robust])


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled.')
    run()

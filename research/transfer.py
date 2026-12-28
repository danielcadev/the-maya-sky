"""Out-of-period comparison. See PROTOCOL.md for the frozen decision rule."""
from collections import Counter
from itertools import accumulate
import hashlib
import pilot as p


def run(step=120):
    assert hashlib.sha256((p.ROOT/'PROTOCOL.md').read_bytes()).hexdigest()==(
        p.ROOT/'protocol.sha256').read_text().split()[0]
    p.OUT.mkdir(exist_ok=True)
    station,_=p.load()
    dresden=set(station)
    regular={round(i*405/69) for i in range(1,70)}
    ideal={round(i*173.30906/29.53059) for i in range(1,70)}
    gaps=[b-a for a,b in zip([0]+list(station),station)]
    rotations=[set(accumulate(gaps[j:]+gaps[:j])) for j in range(69)]
    assert rotations[0]==dresden and len(ideal)==len(regular)==69
    events={int(k):(date,float(g),tuple(map(float,v)))
            for date,k,g,*v in p.rows('transfer.csv')}
    assert len(events)==822 and max(events)==-6173
    anchors=[k for k in events if k+405<=max(events)]
    assert anchors[-1]+405==max(events)
    for k,(_,gamma,e) in events.items():
        assert abs((e[0]-events[min(events)][2][0])/29.53059-(k-min(events)))<.1
        assert abs(gamma)<1.61
    # Compute coverage once per eclipse and site, independent of the alert schedules.
    masks={}
    circumstances=[]
    for curve,offset in [('S5',0),('NASA',0),('S5',-15),('S5',15)]:
        sites={s:(lat,lon+offset) for s,(lat,lon) in p.SITES.items()}
        horizons=p.HORIZONS if (curve,offset)==('S5',0) else (3,)
        for h in horizons:
            masks[curve,offset,h]={s:set() for s in sites}
        for k,(date,_,elements) in events.items():
            shift=p.spline(date)-elements[5] if curve=='S5' else 0
            for site in sites:
                for h,obs in p.peaks(elements,site,shift,step,sites):
                    if h in horizons:
                        masks[curve,offset,h][site].add(k)
                        circumstances.append((date,k,curve,offset,h,site))
    p.write('transfer_visibility.csv','date k curve longitude_shift horizon_deg site',circumstances)
    totals,per_anchor,changes,blocks,rotation_scores=[],[],[],[],[]
    def evaluate(name,targets,starts):
        counts=Counter()
        d_only=r_only=0
        different=set()
        for k in starts:
            hits={m for m in range(1,406) if k+m in targets}
            a=hits & (dresden-regular)
            b=hits & (regular-dresden)
            counts.update(hits)
            d_only+=len(a)
            r_only+=len(b)
            different.update(k+m for m in a|b)
            if name=='primary':
                per_anchor.append((events[k][0],k,events[k][1],int(k in targets),len(hits),
                                   len(hits&dresden),len(hits&regular),len(a),len(b)))
                for m in sorted(a|b):
                    changes.append((k,events[k][0],m,k+m,events[k+m][0],
                                    'Dresden' if m in a else 'regular'))
        def score(schedule):
            return sum(counts[m] for m in schedule)
        actual=score(dresden)
        ranks=[score(model) for model in rotations]
        assert actual-score(regular)==d_only-r_only
        totals.append((name,len(starts),sum(counts.values()),actual,score(regular),score(ideal),
                       d_only,r_only,len(different),round((d_only-r_only)/len(starts),6),
                       sum(v<actual for v in ranks),sum(v==actual for v in ranks)))
        if name=='primary':
            rotation_scores.extend(enumerate(ranks))
            low=min(events)
            n=(max(events)-low+1)//405
            for i in range(n):
                left=low+405*i
                right=left+404 if i<n-1 else max(events)
                removed=sum(1 if x[-1]=='Dresden' else -1 for x in changes if left<=x[3]<=right)
                blocks.append((left,right,removed,round((d_only-r_only-removed)/len(starts),6)))
    primary=masks['S5',0,3]
    union=set.union(*primary.values())
    evaluate('primary',union,anchors)
    evaluate('regional_starts',union,[k for k in anchors if k in union])
    for lo,hi in [(0,.5),(.5,1),(1,2)]:
        evaluate(f'abs_gamma_{lo}_to_{hi}',union,[k for k in anchors if lo<=abs(events[k][1])<hi])
    for site in primary:
        evaluate(site,primary[site],anchors)
        evaluate('without_'+site,set.union(*(v for s,v in primary.items() if s!=site)),anchors)
    for (curve,offset,h),mask in masks.items():
        if (curve,offset,h)!=('S5',0,3):
            evaluate(f'{curve}_lon{offset}_h{h}',set.union(*mask.values()),anchors)
    p.write('transfer_summary.csv','sample anchors event_pairs dresden regular ideal_node dresden_only regular_only distinct_discordant_events mean_difference rotations_lower rotations_tied',totals)
    p.write('transfer_anchors.csv','date k gamma in_network events dresden regular dresden_only regular_only',per_anchor)
    p.write('transfer_disagreements.csv','anchor_k anchor_date month event_k event_date captured_by',changes)
    p.write('transfer_blocks.csv','first_k last_k removed_difference remaining_mean',blocks)
    p.write('transfer_rotations.csv','rotation hits',rotation_scores)
    print('Eligible anchors:',len(anchors),'through',events[anchors[-1]][0])
    print('Ideal vs regular differing months:',sorted(ideal^regular))
    print('Primary:',totals[0])

if __name__=='__main__':
    run()

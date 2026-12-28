"""Scrutinize candidate bases using all stations, then shuffle intact picture segments."""
from collections import Counter, defaultdict
from itertools import accumulate
from functools import lru_cache
import restarts as r
from calendar_evidence import FIG,FULL
from independent_sky import save,rows
from phase_evidence import K1048,text
from picture_evidence import PICTURE_STEPS,permutations


def base_tests():
    possible=defaultdict(set)
    for w in rows('picture_calendar'):
        if w['origin']=='base' and w['compatible']=='1':
            possible[int(w['k'])].add(int(w['gmt']))
    f=[w for w in rows('picture_starts') if w['origin']=='base' and w['complete']=='1']
    global_events=set(r.ECLIPSES)
    scores=[]
    for w in f:
        k=int(w['k'])
        if k not in global_events:
            continue
        assert '0301'<=w['date_tt'][:4] and r.MONTHS[k+405][:4]<='1500'
        eligible={m for m in FULL if k+m in global_events}
        scores.append((k,w['date_tt'],int(k in r.STARTS.values()),text(sorted(possible[k])),
                       w['additional_matches'],len(FIG&eligible),len(eligible-FIG),
                       text(sorted(FIG-eligible))))
    save('picture_followup','k date_tt reference_start compatible_gmt local_picture_hits worldwide_I worldwide_C absent_I',scores)
    print('Complete bases after 300',len(scores),'all 55',sum(w[5]==55 for w in scores),
          'also calendar',sum(bool(w[3]) and w[5]==55 for w in scores))


def restore(seq):
    # The fixed 17-month first segment and the variable segments end in short gaps.
    gaps=[6,6,5]
    for days in seq:
        m=round(days/29.53059)
        assert m%6==5
        gaps.extend([6]*(m//6)+[5])
    gaps.extend([6]*4)
    assert len(gaps)==69 and gaps.count(5)==9 and sum(gaps)==405
    return tuple(accumulate(gaps))


def structural():
    f={int(w['jdn']):int(w['k']) for w in rows('picture_starts') if w['origin']=='base'}
    j0=next(j for j,k in f.items() if k==K1048)
    starts=[int(w['jdn']) for w in rows('picture_starts') if w['origin']=='base' and w['complete']=='1']
    assert len(starts)==525 and sorted(starts)==starts
    fixed=1<<starts.index(j0)
    one=(1<<len(starts))-1
    @lru_cache(maxsize=None)
    def mask(t):
        return sum(1<<i for i,j in enumerate(starts) if any(j+t+d in f for d in (-1,0,1)))
    bins=defaultdict(Counter)
    unique=defaultdict(set)
    assert set(restore(PICTURE_STEPS[:-1]))==FULL
    # Force the final 708-day segment to occupy the last position.
    # It is the only segment with no five-month gap.
    for whole in permutations(Counter(PICTURE_STEPS)):
        if whole[-1]!=708:
            continue
        slots=restore(whole[:-1])
        offsets=tuple(accumulate(whole,initial=502))
        assert offsets[-1]==11959
        # Independent exact-hit histogram, split into matched and unmatched starts.
        counts=[one]
        for t in offsets:
            yes=mask(t)
            copy=[0]*(len(counts)+1)
            for n,b in enumerate(counts):
                copy[n]|=b&~yes
                copy[n+1]|=b&yes
            counts=copy
        assert sum(q.bit_count() for q in counts)==len(starts)
        at_1048=next(n for n,b in enumerate(counts) if b&fixed)
        best=max(n for n,b in enumerate(counts) if b)
        n5=sum(b.bit_count() for b in counts[5:])
        for name,need in [('all',set()),('223',{223}),('358',{358}),('both',{223,358})]:
            if need.issubset(slots):
                bins[name][at_1048,best,n5]+=1
                unique[name].add(slots)
    result=[]
    for name,dist in bins.items():
        ge=lambda i,b:sum(n for key,n in dist.items() if key[i]>=b)
        result.append((name,len(starts),sum(dist.values()),len(unique[name]),ge(0,5),ge(1,5),ge(2,8)))
    assert result[0][2:4]==(5040,1680)
    print('Intact segments',result)
    save('picture_structural','required_stations starts day_orders month_orders five_at_1048 five_somewhere eight_starts_at_five',result)


if __name__=='__main__':
    base_tests()
    structural()


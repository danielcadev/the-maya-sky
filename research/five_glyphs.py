"""No fixed period. Cross-check proposed head classes with the three post-M dates."""
from collections import Counter
from functools import lru_cache
from itertools import accumulate, combinations, product
from five_adjacent import DATE, LENGTH, C, lunar, save, signature
from five_periods import first_options


@lru_cache(None)
def paths(distance):
    # Classify all distinct sequences from one observed group start to the next.
    return tuple(seq for n in range((distance+5)//6,distance//5+1)
                 for short in combinations(range(n),6*n-distance)
                 for seq in [tuple(5 if i in short else 6 for i in range(n))])


def classify(path):
    return path[0],path[1:].count(5),path[1:].count(6)


@lru_cache(None)
def local_fits(m,n,cN,d1,d2,flex):
    def between(a,first,days):
        return first+(148-flex)*a[1]+177*a[2]<=days<=first+148*a[1]+178*a[2]
    for (v,p),(u,q),(_,r) in product(first_options(m[0],C['M'],LENGTH['M'],flex),
                                     first_options(n[0],cN,LENGTH['N'],flex),
                                     first_options(6,C['T'],LENGTH['T'],flex)):
        if between(m,v,d1+p-q) and between(n,u,d2+q-r):
            return True
    return False


def cases():
    out = []
    for am,an,cN,flex in product((2,5),(-1,0,1,2,27,28,29),(1,2),(0,1)):
        d1 = DATE['N']-an-DATE['M']+am
        d2 = DATE['T']-11-DATE['N']+an
        y = lunar(d1)+C['M']-cN
        z = lunar(d2)+cN-C['T']
        assert y+z==88
        for head in ('free','same','different'):
            seen = Counter()
            counts = set()
            for left in paths(y):
                if head!='free' and (len(left)%3==0)!=(head=='same'):
                    continue
                for right in paths(z):
                    seen['shapes'] += 1
                    if not local_fits(classify(left),classify(right),cN,d1,d2,flex):
                        continue
                    points = set(accumulate(left+right+(6,),initial=0))
                    assert 88 in points and 94 in points
                    counts.add(len(left))
                    seen['dated'] += 1
                    for i in (23,65,70,71,76,82):
                        seen[i] += i in points
                    eligible = 70 not in points and {76,82,88,94}<=points
                    seen['partial'] += eligible
                    seen['partial23'] += eligible and 23 in points
            out.append((am,an,cN,flex,head,d1,d2,y,z,seen['shapes'],seen['dated'],signature(counts),
                        *(seen[i] for i in (23,65,70,71,76,82,'partial','partial23'))))
    save('glyph_controls','age_M age_N C_N allow147 head_relation days_MN days_NT start_N gap_NT '
         'orders dated MN_counts at23 at65 at70 at71 at76 at82 possible76 possible76_with23',out)


if __name__=='__main__':
    cases()
    print('Tested the optional relation of the M and N heads in 168 cases without a fixed period.')

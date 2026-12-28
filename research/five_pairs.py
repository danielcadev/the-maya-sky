"""Can the two five-warning runs coexist on a complete month grid?

Tests are local to the proposed runs, without requiring any other station
except where explicitly testing 23. Each experiment gives the model a free
common center. The phase changes between windows in the scan.
"""
from collections import Counter
from itertools import product
from five_core import COVER, DATA, MONTH, NODE, SCALE, TICKS, WIDTH, r, rows, save
from prepare_restarts import jdn

SUB = (23,70,76,82,88,94,100,106,205,211,217,223,229,235,241)
NODES = (4,12,13,14,15,16,17,18,35,36,37,38,39,40,41)


def clocks():
    data = rows('new_moons',DATA.parent/'restarts')
    t = tuple(jdn(w['date'])*1440+int(w['ut'][:2])*60+int(w['ut'][3:]) for w in data)
    k0 = int(data[0]['k'])
    yield 'ut_minute',1440, t, k0
    yield 'ut_date',1, tuple(x//1440 for x in t),k0
    yield 'monte_alban_s2',1,tuple(map(int,(DATA.parent/'crescents.txt').read_text().split())),1


def results(z,w):
    """A five requires its flanks to be strictly outside."""
    z23,a,*rest = z
    b,c,d = z[7],z[8],z[14]
    left,right = z[2:7],z[9:14]
    assert a<min(left) and max(left)<b and c<min(right) and max(right)<d
    x = b-a>w and max(left)-min(left)<=w
    y = d-c>w and max(right)-min(right)<=w
    joint = x and y and min(b,d)-max(a,c)>w and max(left+right)-min(left+right)<=w
    # In any feasible common center, the two excluded lower neighbors have
    # to lie below the entire selected core, and the upper ones above.
    joint = joint and max(a,c)<min(left+right) and min(b,d)>max(left+right)
    with23 = joint and max(a,c)<z23<min(b,d) and max(left+right+[z23])-min(left+right+[z23])<=w
    return (x,y,x and y,joint,with23,b-c>w,a<z23,c<z23)


def test():
    lengths, table, frontier, periods, illustrations = [], [], [], [], []
    for kind,unit,t,origin in clocks():
        for q,j in ((36,6),(47,8),(99,17),(135,23),(171,29),(182,31)):
            span = [b-a for a,b in zip(t,t[q:])]
            by = Counter(span)
            for tick in TICKS:
                low = min(by)
                high = max(by)
                lengths.append((kind,tick/SCALE,q,j,len(span),round(low/unit,7),round(high/unit,7),
                                round((low*SCALE-j*tick*unit)/(SCALE*unit),7),
                                round((high*SCALE-j*tick*unit)/(SCALE*unit),7),
                                by[low],by[high],span.index(low)+origin,span.index(high)+origin))
        for tick,w in product(TICKS,COVER):
            paired = Counter()
            all_z = []
            for i in range(len(t)-36):
                eq = (t[i+36]-t[i])*SCALE>(6*tick+w)*unit
                all_z.append(eq)
            for i in range(len(t)-171):
                # Start the first window at its left (excluded) neighbor.
                a = (t[i+36]-t[i])*SCALE-6*tick*unit
                b = (t[i+135]-t[i])*SCALE-23*tick*unit
                c = (t[i+171]-t[i])*SCALE-29*tick*unit
                margin = min(a,c)-max(0,b)-w*unit
                if tick==NODE and w==WIDTH and (a-b>w*unit or margin>0):
                    frontier.append((kind,origin+i,origin+i+135,
                                     (t[i+36]-t[i])/unit,(t[i+135]-t[i+36])/unit,
                                     (t[i+171]-t[i+135])/unit,round(margin/unit/SCALE,7),int(margin>0)))
                if i<47:
                    continue
                z = [(t[i+m-70]-t[i])*SCALE-(col-12)*tick*unit for m,col in zip(SUB,NODES)]
                tests = results(z,w*unit)
                assert tests[0]==all_z[i] and tests[1]==all_z[i+135]
                assert tests[3]==(margin>0)
                paired.update([j for j,value in enumerate(tests) if value])
                if tick==NODE and w==WIDTH and (i+origin-70 in r.STARTS.values() or tests[3]):
                    illustrations.append((kind,origin+i-70,*[round(u/unit/SCALE,7) for u in z],*map(int,tests)))
            table.append((kind,tick/SCALE,w/SCALE,len(t)-218,*(paired[j] for j in range(8))))
            # Matched 36-month flanks at neighboring spacings for which a common
            # phase is meaningful. Use the nearest integer number of node periods.
            if tick!=NODE or w!=WIDTH:
                continue
            for shift in (*range(37,361),405,669):
                gap = round(shift*MONTH/tick)
                if abs(shift*MONTH-gap*tick)>6*SCALE:
                    continue
                slots,independent,positive,margin = len(t)-shift-36,0,0,-10**20
                for i in range(slots):
                    if all_z[i] and all_z[i+shift]:
                        independent += 1
                    a = (t[i+36]-t[i])*SCALE-6*tick*unit
                    b = (t[i+shift]-t[i])*SCALE-gap*tick*unit
                    c = (t[i+shift+36]-t[i])*SCALE-(gap+6)*tick*unit
                    m = min(a,c)-max(0,b)-w*unit
                    if m>0:
                        # Ensure phase separation inside both five-state cores.
                        u = [(t[i+off+x*6]-t[i])*SCALE-(offgap+x)*tick*unit
                             for off,offgap in ((0,0),(shift,gap)) for x in range(1,6)]
                        assert max(0,b)<min(u) and max(u)<min(a,c) and max(u)-min(u)<=w*unit
                        positive+=1
                    margin=max(margin,m)
                periods.append((kind,shift,gap,(shift*MONTH-gap*tick)/SCALE,slots,independent,positive,
                                round(margin/(SCALE*unit),7)))
    columns = 'first second both_separate common common_with23 cross_possible before70_below23 before205_below23'
    save('duration_bounds','sample spacing months nodes windows minimum maximum min_residual max_residual '
         'min_count max_count min_start max_start',lengths)
    save('paired_fives','sample spacing width windows '+columns,table)
    save('pair_exceptions','sample index70 index205 days70_106 days106_205 days205_241 '
         'margin_days both_without23',frontier)
    save('pair_starts','sample index0 '+' '.join('d'+str(m) for m in SUB)+' '+columns,illustrations)
    save('shift_controls','sample shift nodes mean_offset windows both_separate common max_margin',periods)


if __name__=='__main__':
    test()
    print('Paired flanks checked against all complete sliding windows.')

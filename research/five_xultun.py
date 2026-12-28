"""Respect the distinction between the published reconstruction and the surviving tail."""
from collections import Counter
from itertools import combinations, pairwise
from math import comb
from five_core import DATA, DAY, NODE, SCALE, WIDTH, rows, save, text
from five_calendar import extent


def tail():
    records = rows('xultun',DATA)
    numbers = [360*int(w['tun_drawing'])+20*int(w['uinal_drawing'])+int(w['kin_drawing'])
               for w in records]
    drawn = tuple(b-a for a,b in pairwise([0]+numbers))
    assert drawn==(177,177)+(177,177,177,177,178)*5
    bounds = [(int(w['col']),int(w['reported_min']),int(w['reported_max']))
              for w in records if w['reported_min']]
    assert bounds==[(25,4427,4429),(26,4606,4606),(27,4784,4784)]
    a,b=[],[]
    for limit in (178,179):
        reachable = {0:1}
        for j in range(1,28):
            nxt = Counter()
            for x,n in reachable.items():
                for step in range(177,limit+1):
                    if all(lo<=x+step<=hi for col,lo,hi in bounds if col==j):
                        nxt[x+step]+=n
            reachable=nxt
            if j in (25,26,27):
                for val,n in sorted(reachable.items()):
                    a.append((limit,j,val,n))
        for y in range(4427,4430):
            number = 0
            if 177<=4606-y<=limit:
                for high in range(26):
                    middle = y-25*177-2*high
                    if high and limit<179:
                        continue
                    if 0<=middle<=25-high:
                        number += comb(25,high)*comb(25-high,middle)
            b.append((limit,y,4606-y,178,number))
        assert sum(row[-1] for row in b if row[0]==limit)==sum(reachable.values())
    save('xultun_paths','maximum_step col day partial_paths',a)
    save('xultun_tail','maximum_step day25 step26 step27 complete_paths',b)
    return drawn


def patterns(drawn):
    diagnostics, phases, aggregates, matched = [],[],Counter(),Counter()
    ref = tuple(DAY[x+6]-DAY[x] for x in range(76,106,6))
    assert ref==(178,177,177,177,177)
    assert tuple(DAY[x+6]-DAY[x] for x in range(211,241,6))==ref
    # Translate a five-step word to one of 27 possible starting indices.
    for name,word in [('drawing',drawn),('even',tuple((i+1)*4784//27-i*4784//27 for i in range(27)))]:
        for j in range(27):
            within = j+5<=27
            block = (word*2)[j:j+5]
            # Identify the phase of a five-station run beginning immediately
            # after j steps. The 6 steps include both outside neighbors.
            span = (word*3)[j+26:j+32]
            ok = extent([v*SCALE for v in span],NODE,WIDTH)>0
            phases.append((name,j,int(within),text(block),sum(block[:4]),sum(block),int(block[:4]==ref[:4]),
                           int(block==ref),text(span),int(ok)))
    for indices in combinations(range(26),4):
        idx = set(indices)|{26}
        word = tuple(177+int(j in idx) for j in range(27))
        assert 4427<=sum(word[:25])<=4429 and sum(word[:26])==4606 and sum(word)==4784
        zs = (word*2)
        four = sum(zs[j:j+4]==ref[:4] for j in range(27))
        five = sum(zs[j:j+5]==ref for j in range(27))
        good = sum(sum(zs[j:j+6])>=1064 for j in range(27))
        blocks = sum(sum(word[j:j+5])==886 for j in range(2,27,5))
        regular = int(sum(word[:2])==354 and blocks==5)
        checks = sum(word[:25]),regular,int(four>0),int(five>0),int(good>0)
        aggregates[checks]+=1
        for circular in (0,1):
            windows = range(27) if circular else range(23)
            any4 = any(word[j:j+4]==ref[:4] for j in range(24)) if not circular else bool(four)
            any5 = any(zs[j:j+5]==ref for j in windows)
            interior = range(27) if circular else range(1,23)
            same4 = any(zs[j:j+4]==ref[:4] and word[j-1]+sum(zs[j:j+5])>=1064 for j in interior)
            same5 = any(zs[j:j+5]==ref and word[j-1]+sum(zs[j:j+5])>=1064 for j in interior)
            matched[circular,regular,int(any4),int(any5),int(same4),int(same5)]+=1
        if word==drawn or len(diagnostics)==0 or good==0 or five==0:
            diagnostics.append((text(i+1 for i in sorted(idx)),int(word==drawn),*checks[:2],
                                four,five,good))
    assert sum(aggregates.values())==14950 and sum(n for k,n in aggregates.items() if k[1])==625
    save('xultun_phases','clock steps_before five_steps_inside word span4 span5 match4 match5 '
         'with_neighbors possible_five',phases)
    save('xultun_examples','long_steps drawing day25 five_886_blocks positions4 positions5 possible_five',diagnostics)
    save('xultun_local','repeat five_886_blocks match4 match5 same_phase4_can_five same_phase5_can_five completions',
         ((*k,n) for k,n in sorted(matched.items())))
    save('xultun_counts','day25 five_886_blocks match4 match5 possible_five completions',
         ((*k,n) for k,n in sorted(aggregates.items())))


if __name__=='__main__':
    patterns(tail())
    print('Xultun drawing, endpoint constraints and repeated-clock controls checked.')

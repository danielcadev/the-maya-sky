"""Flexible periodic month lengths, without presupposing an eclipse reset.

Fix a duration for a whole period. A date at any turn then constrains a
prefix of just one period. Independent gaps can be filled with 29s and
30s exactly when their number of 30s is an integer in range.
"""

from itertools import pairwise,combinations
from math import comb
from adjust_data import CLOCKS, FIG, LABELS, MOONS, SIZES, UP, delta, load, save, text
from adjust_budget import AGES, LENS, MONTHS, subtract

F7=[int(a) for r in load('roles/figure7') for a in r['days_printed'].split()]
TARGETS=[(49,1447),(53,1565),(81,2392),(135,3986),(149,4400),(162,4784),
         (223,6585),(223,6586),(358,10571),(358,10572),(405,11959),(405,11960)]
X=load('five/xultun')
XD=[int(r['tun_drawing'])*360+int(r['uinal_drawing'])*20+int(r['kin_drawing']) for r in X]
assert XD[-2:]==[4606,4784] and len(F7)==69


def shift(vec,where,k=1):
    return [d+k*(m>=where) for m,d in zip(MOONS,vec)]


READINGS={**CLOCKS,'fig7_printed':F7,'step258':shift(FIG,258),'step264':shift(FIG,264),
          'fig_end':shift(FIG,405),'guthe_end':shift(LABELS,405)}


def folded(points,p,D):
    return sorted({(m%p,d-(m//p)*D) for m,d in points}|{(0,0),(p,D)})


def gaps(coords):
    return [(i,d,j,e) for (i,d),(j,e) in pairwise(coords) if not 29*(j-i)<=e-d<=30*(j-i)]


def ways(coords):
    out=1
    for (i,d),(j,e) in pairwise(coords):
        k=e-d-29*(j-i)
        if not 0<=k<=j-i:return 0
        out*=comb(j-i,k)
    return out


def witness(coords):
    word=()
    for (i,d),(j,e) in pairwise(coords):
        k=e-d-29*(j-i)
        assert 0<=k<=j-i
        word+=(30,)*k+(29,)*(j-i-k)
    return word


def imposed(n,ages=AGES,lens=LENS,prefix=118):
    pts=[]
    for m,e,l in list(zip(MONTHS,subtract(ages),lens))[:n]:
        pts.extend([(m,e+prefix),(m+1,e+prefix+l)])
    return pts


def grid():
    rows,controls,conflicts,examples=[],[],[],[]
    for label,v in READINGS.items():
        pts=list(zip(MOONS,v))
        for p,D in TARGETS:
            xy=folded(pts,p,D)
            fails=gaps(xy)
            w=ways(xy)
            for i,d,j,e in fails:
                def origins(r):
                    return text(m for m,y in pts if m%p==r) if r not in (0,p) else 'period'
                conflicts.append((label,p,D,i,d,j,e,e-d,origins(i),origins(j)))
            full=[w]+[ways(folded(pts+imposed(n),p,D)) for n in range(1,5)]
            rows.append((label,p,D,len(fails),*full))
            if w:
                for n in [0,4]:
                    if full[n]:
                        word=witness(folded(pts+imposed(n),p,D))
                        assert sum(word)==D
                        examples.append((label,p,D,n,text(word)))
        if label not in CLOCKS:continue
        for p in range(1,406):
            q,r=divmod(405,p)
            # Endpoint condition removes periods with no possible remainder.
            for D in range(max(29*p,(v[-1]-30*r+q-1)//q),min(30*p,(v[-1]-29*r)//q)+1):
                w=ways(folded(pts,p,D))
                if w:controls.append((label,p,D,w,ways(folded(pts+imposed(4),p,D))))
    save('cycles','reading period days bad_gaps fits with_M with_MN with_MNT with_MNTA',rows)
    save('cycle_conflicts','reading period days left day_left right day_right days_in_gap '
         'source_left source_right',conflicts)
    save('cycle_examples','reading period days imposed_MNTA word',examples)
    save('cycle_scan','reading period days words words_with_MNTA',controls)


def xfits(coords,phase,rule):
    '''Phase = Xultun column zero measured in Dresden months. Anchor all cycles.
    The start day is a prefix, summed over its disjoint possibilities.
    Dynamic programming counts actual words, not paths chosen among fitted phases.
    '''
    P,D=162,4784
    if gaps(coords):return 0,()
    high=min(d+30*(phase-i) if i<=phase else d-29*(i-phase) for i,d in coords)
    low=max(d+29*(phase-i) if i<=phase else d-30*(i-phase) for i,d in coords)
    # Move each supplied mark inside the segment [phase,phase+162).
    edges=[(i-phase+(i<phase)*P,d+(i<phase)*D) for i,d in coords if i<P]
    inside=[sorted((i,d) for i,d in edges if j*6<=i<=(j+1)*6) for j in range(27)]
    count=0
    ex=()
    for origin in range(low,high+1):
        state={0:(1,())}
        for j,anchors in enumerate(inside):
            after={}
            for start,(n,prefix) in state.items():
                for step in (177,178):
                    end=start+step
                    if rule=='drawing' and end!=XD[j]:continue
                    if rule=='terminal' and X[j]['reported_min'] and not (
                        int(X[j]['reported_min'])<=end<=int(X[j]['reported_max'])):continue
                    if rule=='eighteen' and step==178 and (j+1)%3:continue
                    if rule=='eighteen' and j==25 and end!=4606:continue
                    if not 177*(26-j)<=D-end<=178*(26-j):continue
                    pts=[(6*j,start+origin),*anchors,(6*(j+1),end+origin)]
                    k=ways(pts)
                    if k:
                        num,word=after.get(end,(0,()))
                        after[end]=(num+n*k,word or prefix+witness(pts))
            state=after
            if not state:break
        if D not in state:continue
        n,word=state[D]
        count+=n
        if not ex:ex=word[-phase:]+word[:-phase] if phase else word
    return count,ex


def xultun():
    summary,detail=[],[]
    candidates=[(label,0,v) for label,v in READINGS.items()]
    for label,base in CLOCKS.items():
        for m in MOONS:
            v=shift(base,m)
            if ways(folded(zip(MOONS,v),162,4784)):candidates.append((label,m,v))
    for label,m,v in candidates:
        g=folded(zip(MOONS,v),162,4784)
        base=ways(g)
        row=[label,m or '',base]
        for rule in ('terminal','drawing','eighteen'):
            hits=0
            aligned=0
            for phase in (range(162) if base else ()):
                n,w=checked_xfits(g,phase,rule)
                if not n:continue
                hits+=1
                aligned+=phase%6==0
                detail.append((label,m or '',rule,phase,n,text(w)))
            row+= [hits,aligned]
        summary.append(row)
    save('xultun_cycle','reading add_one_from arbitrary_words terminal_phases terminal_mod6 '
         'drawing_phases drawing_mod6 eighteen_phases eighteen_mod6',summary)
    save('xultun_phases','reading add_one_from rule start_phase words example_from_Dresden_zero',detail)


def checked_xfits(points,phase,rule):
    n,w=xfits(points,phase,rule)
    if n:
        assert len(w)==162 and sum(w)==4784 and all(sum(w[:j])==d for j,d in points)
        rot=w[phase:]+w[:phase]
        prefix=[sum(rot[:k]) for k in range(6,163,6)]
        assert prefix[-1]==4784 and prefix[-2]==4606
        assert 4427<=prefix[-3]<=4429 and set(delta(prefix))=={177,178}
        if rule=='drawing':assert prefix==XD
        if rule=='eighteen':
            assert all(k%3==0 for k,t in enumerate(delta(prefix),1) if t==178)
    return n,w


def one_step():
    out=[]
    for label,v in CLOCKS.items():
        for p,D in TARGETS:
            base=ways(folded(zip(MOONS,v),p,D))
            for k in (-1,1):
                kept,usual,precise=[],[],[]
                for m in MOONS:
                    seq=shift(v,m,k)
                    if not ways(folded(zip(MOONS,seq),p,D)):continue
                    kept.append(m)
                    if all(d in ((148,) if z==5 else (177,178)) for z,d in zip(SIZES,delta(seq))):
                        usual.append(m)
                    if all(x==y for x,y in zip(seq[:10],v[:10])) and seq[10]==1919:precise.append(m)
                out.append((label,p,D,k,int(bool(base)),len(kept),text(kept),len(usual),text(usual),
                            len(precise),text(precise)))
    save('step_scan','reading period days change unshifted shifts starts normal_step_count '
         'normal_starts preserve_through65_count preserve_through65_starts',out)


def rows_of_65():
    spans=[]
    from adjust_data import RAW
    for i,j in combinations(range(70),2):
        if ([0]+MOONS)[j]-([0]+MOONS)[i]!=65:continue
        def v(series):
            d,e=([0]+series)[i],([0]+series)[j]
            return '' if d is None or e is None else e-d
        assert SIZES[i:j].count(5)==1 and SIZES[i:j].count(6)==10
        spans.append((i,j,([0]+MOONS)[i],([0]+MOONS)[j],v(RAW),v(UP),v(LABELS),v(FIG),
                      text(m for m,d in zip(MOONS[i:j],delta(FIG)[i:j]) if d==178)))
    save('spans65','col1 col2 start end reported_upper amended_upper lifted_first figure '
         'figure_steps_178',spans)


if __name__=='__main__':
    grid()
    one_step()
    xultun()
    rows_of_65()
    print('Folded 1–405-month calendars, all single suffix shifts and the Xultun constraints.')

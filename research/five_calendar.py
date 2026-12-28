"""Calendar sensitivity, including unwritten months. Every day is an integer tick."""
from collections import Counter, defaultdict
from itertools import pairwise, product
from math import comb
from five_core import (ADD, COL, COVER, DATA, DAY, FIG, FULL, GROUPS, MONTH, NODE, SCALE, SLOTS,
                       TICKS, WIDTH, centered, forms, names, positions, rows, save, sign_name,
                       signature, text)
from role_evidence import G, PIC
from month_models import RATIOS, day_function, words
from five_layouts import OPTIONS


def calendars():
    # First labels are lifted to dates with the same column numbers as in Figure 1.
    dates = {m: (positions()[m]+COL[m]*NODE)//SCALE for m in SLOTS}
    assert {m for m in SLOTS if dates[m]!=DAY[m]}=={35}
    old = {m:int(w['upper_edited']) for m,w in zip(SLOTS,G)}
    assert all(dates[m]-old[m]==int(m>=135) for m in SLOTS)
    return {'labels':{0:0,**dates},'fig1':{0:0,**DAY},'guthe':{0:0,**old}}


def phase(d, step):
    return {m:d[m]*SCALE-COL[m]*step for m in SLOTS}


def paths(d):
    # The number of admissible words factors over intervals between written positions.
    out = {}
    total = 1
    for a,b in pairwise(sorted(d)):
        z = d[b]-d[a]-29*(b-a)
        assert 0<=z<=b-a
        count = comb(b-a,z)
        total *= count
        for m in range(a+1,b):
            x,y = m-a,b-m
            vals = {d[a]+29*x+j:comb(x,j)*comb(y,z-j) for j in range(max(0,z-y),min(z,x)+1)}
            assert sum(vals.values())==count
            out[m] = a,b,count,vals
    assert len(out)==405-69
    return total, out


def complete():
    tests, choices, diffs, gaps = [], [], [], []
    for clock,d in calendars().items():
        npaths,open_days = paths(d)
        for step in TICKS:
            v = phase(d,step)
            for m in sorted(FULL):
                diffs.append((clock,step/SCALE,m,COL[m],d[m],sign_name(names('edited')[m]),
                              int(m in names('raw')),v[m]/SCALE,abs(v[m]-v[23])/SCALE,
                              int(abs(v[m]-v[23])<=WIDTH)))
            for tag,sel in forms().items():
                for width in COVER:
                    lo = max(v[m] for m in sel)-width//2
                    hi = min(v[m] for m in sel)+width//2
                    head = (clock,step/SCALE,tag,width/SCALE)
                    if lo>hi:
                        tests.append((*head,0,lo/SCALE,hi/SCALE,npaths,'','','',''))
                        continue
                    forced, possible = set(),set()
                    for m in range(1,406):
                        if m in sel:
                            continue
                        if m in FULL:
                            a,b,ct,counts = m,m,1,{d[m]:1}
                        else:
                            a,b,ct,counts = open_days[m]
                        vals = {t:centered(t*SCALE,step) for t in counts}
                        if not any(lo-width//2<=u<=hi+width//2 for u in vals.values()):
                            continue
                        possible.add(m)
                        if all(hi-width//2<=u<=lo+width//2 for u in vals.values()):
                            forced.add(m)
                        for t,u in vals.items():
                            choices.append((*head,m,int(m in FULL),a,b,t,counts[t],ct,u/SCALE,
                                            int(hi-width//2<=u<=lo+width//2),
                                            int(lo-width//2<=u<=hi+width//2)))
                    tests.append((*head,1,lo/SCALE,hi/SCALE,npaths,signature(forced-FULL),
                                  signature(possible-forced-FULL),signature(forced&FULL),
                                  signature((possible-forced)&FULL)))
                    if step==NODE and width==WIDTH and clock in ('fig1','labels'):
                        assert possible==ADD[tag]
                        assert forced==(set() if tag=='base55' else ADD[tag])
                        assert len({open_days[m][0] for m in possible})==len(possible)
                        # At this width the choice of center does not change the result.
                        for m in possible:
                            for t in open_days[m][-1]:
                                u = centered(t*SCALE,step)
                                assert (lo-width//2<=u<=hi+width//2)==(hi-width//2<=u<=lo+width//2)
            for m in (70,205):
                for t in open_days[m][-1]:
                    val = centered(t*SCALE,step)
                    nextval = v[m+6]
                    gaps.append((clock,step/SCALE,m,t,m+1,d[m+1],m+6,d[m+6],v[23]/SCALE,
                                 val/SCALE,nextval/SCALE,int(v[23]<val<nextval),
                                 d[m+1]-d[m-5],d[m+6]-d[m+1],t-d[m-5],d[m+6]-t,
                                 PIC[COL[m+6]]))
    save('day_spreads','clock node month column day first_label known_raw residual difference23 pair_fits',diffs)
    save('all_months','clock node list width feasible low high paths forced_unwritten optional_unwritten '
         'forced_other_columns optional_other_columns',tests)
    save('unwritten','clock node list width month written left right day local_paths interval_paths '
         'residual every_center some_center',choices)
    save('shift_148','clock node unlisted day next_column_month next_column_day following following_day '
         'residual23 residual_unlisted residual_following between written_first written_second '
         'altered_first altered_second picture_after_following',gaps)


def reduced_bands():
    """Exact count of 55-station lists in shifted or enlarged windows.

    Only one group product is explored per calendar. Partial states covering too
    many days are discarded before considering the next group.
    """
    results = []
    for clock,d in calendars().items():
        for step in TICKS:
            v = phase(d,step)
            cnt, examples = Counter(), {}
            def walk(gs,low,high,n):
                i = len(gs)
                if i==len(GROUPS):
                    if n!=55:
                        return
                    gaps = [(b[0]-a[-1])%405 for a,b in zip(gs,gs[1:]+gs[:1])]
                    nf = sum(len(g)==5 for g in gs)
                    inc = int(23 in gs[0])
                    std = int(set(gaps)<={11,17})
                    for w in COVER:
                        if high-low<=w:
                            key = (w,nf,inc,std)
                            cnt[key]+=1
                            if key not in examples or high-low<examples[key][0]:
                                examples[key]=(high-low,gs,gaps)
                    return
                rest = 8-i
                for g in OPTIONS[i]:
                    if not n+len(g)+5*rest<=55<=n+len(g)+7*rest:
                        continue
                    a = min(v[m] for m in g)
                    b = max(v[m] for m in g)
                    l,h = (min(low,a),max(high,b)) if gs else (a,b)
                    if h-l<=max(COVER):
                        walk(gs+[g],l,h,n+len(g))
            walk([],0,0,0)
            for (w,nf,inc,std),n in sorted(cnt.items()):
                width,gs,gaps = examples[w,nf,inc,std]
                t = {x for g in gs for x in g}
                results.append((clock,step/SCALE,w/SCALE,nf,inc,std,n,width/SCALE,
                                signature(t-FIG),signature(FIG-t),text(gaps)))
    save('clock_layouts','clock node width fives includes23 gaps11or17 lists minimum_days added removed gaps',results)


def extent(intervals,spacing,width):
    """Admissible centers for five consecutive states and both neighbors out.

    Each difference here is positive after subtracting one node interval.
    The first and last of the seven are the two outside neighbors.
    """
    e = [d-spacing for d in intervals]
    assert len(e)==6 and min(e)>0
    low = max(sum(e[:-1])-width//2,width//2)
    high = min(e[0]+width//2,sum(e)-width//2)
    # Inclusion is closed, exclusion is strict. At our precisions there are no
    # contacts at a singleton admissible center.
    assert high!=low or sum(e)==width or sum(e[1:-1])!=width
    return max(0,high-low)


def calendars_short():
    output, totals = [],[]
    for days,n,k in RATIOS:
        phases = list(words(days,n,k))
        for tick,width in product(TICKS,COVER):
            summary = defaultdict(Counter)
            for j,(word,parent,start,isfloor) in enumerate(phases):
                f = day_function(word)
                six = tuple((f(m+6)-f(m))*SCALE for m in range(-6,30,6))
                widthok = extent(six,tick,width)
                z = {m:centered(f(m)*SCALE,tick) for m in range(1,406)}
                hit = tuple(int(max(z[m] for m in s)-min(z[m] for m in s)<=width)
                            for s in forms().values())
                # Require 76..100 and 211..235 at once with all four flanks out.
                core = [z[m] for h in (76,211) for m in range(h,h+25,6)]
                a = max(max(core)-width//2,max(z[70],z[205])+width//2)
                b = min(min(core)+width//2,min(z[106],z[241])-width//2)
                assert max(z[70],z[205])<min(core) and min(z[106],z[241])>max(core)
                can_both = a<b
                if tick==NODE and width==WIDTH:
                    output.append((n,j,parent,start,isfloor,f(405),text(d//SCALE for d in six),
                                   sum(six)//SCALE,widthok/SCALE,*hit,int(can_both)))
                for kind in ['all']+(['alternate'] if parent!='floor' else [])+(['floor'] if isfloor else []):
                    c = summary[kind]
                    c.update(dict(phases=1,can_five=int(widthok>0),both_fives=int(can_both),
                                  base55=hit[0],band5=hit[1],band6=hit[2],upper3=hit[3],
                                  day11959=int(f(405)==11959),day11959_five=int(f(405)==11959 and widthok>0)))
            for kind,s in sorted(summary.items()):
                totals.append((n,kind,tick/SCALE,width/SCALE,*(s[name] for name in
                               'phases can_five both_fives base55 band5 band6 upper3 day11959 day11959_five'.split())))
    save('lunar_clocks','months phase pattern start floor days405 six_steps span36 phase_width '
         'base55 band5 band6 upper3 both_fives',output)
    save('clock_totals','months family node width phases can_five both_fives base55 band5 band6 upper3 '
         'day11959 day11959_can_five',totals)


def timings():
    from prepare_restarts import jdn
    data = rows('new_moons',DATA.parent/'restarts')
    k0 = int(data[0]['k'])
    assert all(int(w['k'])-k0==i for i,w in enumerate(data))
    tt = [jdn(w['date'])*1440+int(w['ut'][:2])*60+int(w['ut'][3:]) for w in data]
    tests = []
    for tick,w in product(TICKS,COVER):
        for unit in ('mean','ut_minute','ut_date'):
            n,ok = 0,0
            sizes = Counter()
            if unit=='mean':
                ok = int(extent([MONTH*6]*6,tick,w)>0)
                n=1
                sizes[round(36*MONTH/SCALE,5)] = 1
            else:
                scale = 1440 if unit=='ut_minute' else 1
                q = tt if scale>1 else [u//1440 for u in tt]
                for i in range(len(q)-36):
                    steps = [(q[j+6]-q[j])*SCALE for j in range(i,i+36,6)]
                    ok += extent(steps,tick*scale,w*scale)>0
                    n += 1
                    sizes[round((q[i+36]-q[i])/scale,5)] += 1
            tests.append((unit,tick/SCALE,w/SCALE,n,ok,min(sizes),max(sizes),round(6*tick/SCALE+w/SCALE,5)))
    save('timing_bounds','clock node width windows possible_five minimum_days maximum_days '
         'necessary_above_days',tests)


if __name__=='__main__':
    complete()
    reduced_bands()
    calendars_short()
    timings()
    print('Checked 405 months, 29/30-day completions and independent timing controls.')

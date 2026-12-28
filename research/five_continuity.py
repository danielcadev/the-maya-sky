"""When can different tables produce two alerts just five months apart?"""
from itertools import product
from calendar_evidence import read_raw
from five_core import (BASE, COL, CYCLE, MONTH, SCALE, SLOTS, TICKS, WIDTH,
                       measures, r, rows, save, signature, sky, text)
from five_gaps import GAPS, LISTS, SIGNALS, clocks, layouts, spans
from five_calendar import calendars
from five_pairs import clocks as conjunctions
from role_evidence import G


def five_months():
    scans,totals = [],[]
    for name,unit,v,k0 in conjunctions():
        delta=[b-a for a,b in zip(v,v[5:])]
        for step in TICKS:
            bound=step-WIDTH
            possible=[sum((q+n*unit)*SCALE>=bound*unit for q in delta) for n in range(4)]
            scans.append((name,step/SCALE,len(delta),min(delta)/unit,max(delta)/unit,
                          k0+delta.index(max(delta)),bound/SCALE,(step*unit-max(delta)*SCALE)/unit/SCALE,
                          *possible))
    for name,s in measures().items():
        for era in ('0301-1900',r.MAIN):
            if name.startswith('region') and era!=r.MAIN:continue
            lo,hi=r.window(era)
            z={k for k in s if lo<=k<=hi}
            pair={k for k in z if k+5 in z}
            mixed={k for k in z if all(k+m in z for m in SIGNALS['mixed'])}
            pure={k for k in z if all(k+m in z for m in (6,12,18,24))}
            interior={k for k in pure if lo<=k-6 and k+30<=hi and k-6 not in z and k+30 not in z}
            totals.append((era,name,len(z),len(pair),len(mixed),len(pure),len(interior),
                           signature(pair) if len(pair)<12 else '',signature(mixed) if len(mixed)<12 else ''))
    save('gap_duration','clock node windows minimum maximum max_k required minimum_width '
         'no_error plus_one plus_two plus_three',scans)
    save('gap_sky','period target events pairs mixed_equal_or_extra equal_windows exact_five '
         'rare_pair_starts rare_mixed_starts',totals)


def carries():
    data,transitions=[],[]
    switched=rows('gap_changes')
    # A shared time coordinate also propagates the center when a table is renewed.
    for step in TICKS:
        for clock,d in calendars().items():
            v=clocks(step)[clock]
            for rule in GAPS:
                alternatives={'table':d[rule]*SCALE,'nominal':r.CLOCKS['rounded'][rule]*SCALE,
                              'mean':MONTH*rule}
                seq=layouts((rule,),SIGNALS['mixed'])
                for name,t in alternatives.items():
                    drift=t-COL[rule]*step
                    profiles=[]
                    for q in seq:
                        earliest=min(b for b,m in q)
                        vals=[v[m]+(b-earliest)//rule*drift for b,m in q]
                        profiles.append((max(vals)-min(vals),q))
                    width,q=min(profiles)
                    with23=[w for w,s in profiles if any(m==23 for b,m in s)]
                    data.append((clock,step/SCALE,rule,name,t/SCALE,drift/SCALE,len(profiles),width/SCALE,
                                 sum(w<=WIDTH for w,s in profiles),min(with23)/SCALE if with23 else '',
                                 text(m for b,m in q)))
                for row in switched:
                    if row['clock']!=clock or row['retention']!='retain' or row['rule']!=str(rule): continue
                    old,new=[LISTS[k] for k in row['labels'].split()]
                    a,b=min(v[m] for m in old),max(v[m] for m in old)
                    c,e=min(v[m] for m in new),max(v[m] for m in new)
                    # Both have to fit AND every cross pair must be within W.
                    low,high=b-WIDTH-c,a+WIDTH-e
                    ok=max(b-a,e-c)<=WIDTH and low<=high
                    transitions.append((clock,step/SCALE,rule,row['residue'],row['labels'],
                                        int(ok),low/SCALE if ok else '',high/SCALE if ok else '',
                                        *(int(ok and low<=x-COL[rule]*step<=high) for x in alternatives.values())))
    save('gap_carry','calendar node rule elapsed_model restart_days drift possibilities '
          'least_width feasible least_using23 witness',data)
    save('gap_motion','calendar node rule residue lists individually_possible '
         'min_drift max_drift table nominal mean',transitions)


def amounts():
    out=[]
    for step in TICKS:
        for kind,v in clocks(step).items():
            if kind not in ('labels','fig1','guthe'):continue
            # Closed window can be slid left to its first contained point when
            # testing inclusion and maximum size.
            for g in GAPS:
                combos=layouts((g,),SIGNALS['mixed'])
                for lo in sorted(v.values()):
                    allowed={m for m,y in v.items() if lo<=y<=lo+WIDTH}
                    works=[q for q in combos if all(m in allowed for b,m in q)]
                    if not works: continue
                    out.append((kind,step/SCALE,g,lo/SCALE,len(allowed),int(23 in allowed),
                                len(works),int(any(any(m==23 for b,m in q) for q in works)),
                                signature(allowed)))
    save('gap_capacity','calendar node rule left positions active23 assignments uses23 months',out)


def partial():
    # Enumerate all completions compatible with the surviving coefficient or sign
    # at the at most two damaged columns involved in a five-month pair.
    profiles,placements=[],[]
    lower=[int(w['optimal_months']) for w in sky.rows('admissible_columns') if w['evidence']=='lower']
    allowed={}
    for m,w in zip(SLOTS,G):
        c,s=read_raw(w)
        allowed[m]=[i for i in range(260) if (c is None or i%13+1==c) and (s is None or i%20==s)]
    for step in TICKS:
        for label,offsets in SIGNALS.items():
            for g in GAPS:
                seq=layouts((g,),offsets)
                for q in sorted(seq):
                    defined=[m for b,m in q]
                    if all(len(allowed[m])==1 for m in defined):continue
                    raw=clocks(step)['raw']
                    if spans(defined,raw)>WIDTH:continue
                    n=valid=0
                    dev=None
                    for dates in product(*(allowed[m] for m in defined)):
                        v={m:(i-BASE)*SCALE-COL[m]*step for m,i in zip(defined,dates)}
                        assert all((raw[m]-v[m])%CYCLE==0 for m in set(v)&set(raw))
                        width=spans(defined,v)
                        n+=1
                        valid+=int(width<=WIDTH)
                        if dev is None or width<dev[0]:dev=(width,dates)
                    profiles.append((label,step/SCALE,g,text(defined),n,valid,dev[0]/SCALE,text(dev[1])))
            if label!='mixed': continue
            for method,slots in [('standard',SLOTS),('lower',lower)]:
                back=dict(zip(slots,SLOTS))
                for g in GAPS:
                    z=set()
                    for m in range(1,g+1):
                        opts=[[(t-h,back[h]) for h in slots if (m+t-h)%g==0] for t in offsets]
                        z.update(product(*opts))
                    for clock,v in clocks(step).items():
                        cost=[(spans([m for b,m in q],v),q) for q in z]
                        hi=[(w,q) for w,q in cost if w<=WIDTH]
                        cols=tuple(COL[m] for b,m in min(cost)[1]) if z else ()
                        placements.append((method,step/SCALE,g,int(g in slots),clock,len(z),len(hi),
                                          sum(23 in [m for b,m in q] for w,q in hi),
                                          min(cost)[0]/SCALE if z else '',text(cols)))
    save('gap_partial','pattern node rule months completions fits least_days example_ordinals',profiles)
    save('gap_map','map node rule restart_listed clock assignments fits fits23 least_days '
         'example_columns',placements)


if __name__=='__main__':
    five_months()
    carries()
    amounts()
    partial()
    print('Audited elapsed-time consistency, five-lunation spans, and incomplete labels.')

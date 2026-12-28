"""All nine-run selections of 55 and variable-size alternatives. CPU only."""
from collections import Counter, defaultdict
from itertools import product

from five_core import (COVER, FIG, GROUPS, NODE, SCALE, TICKS, WIDTH, YEARS, positions, r, save,
                       signature, text)
from role_models import alerts, columns, packed_targets

STEPS = ('223','358','405')
CLOCKS = ('raw','bridge','edited')
BANDS = [(mode,step) for mode in CLOCKS for step in TICKS]
OPTIONS = [tuple(g[j:j+n] for n in (5,6,7) for j in range(len(g)+1-n)) for g in GROUPS]
CHECK = [(y,k) for y in YEARS for k in STEPS]


def half(lists, variants, cols):
    """Combine the first four or last five groups. Only joins totaling 55 are needed."""
    by_size = defaultdict(list)
    for spans in product(*lists):
        selected = frozenset(m for run in spans for m in run)
        widths = []
        for v in variants:
            u = [v[m] for m in selected if m in v]
            widths.append((min(u), max(u)))
        bits = [alerts(c, selected) for c in cols]
        inner = tuple((b[0]-a[-1])%405 for a,b in zip(spans,spans[1:]))
        by_size[len(selected)].append((selected, sum(len(z)==5 for z in spans),
                                       spans[0][0], spans[-1][-1], inner,
                                       widths, bits))
    return by_size


def variants_by_count():
    """Exact path counts around a circle, even when the list length is not given."""
    rows = []
    scenarios = [('shape', None)] + [(name,positions(name)) for name in CLOCKS]
    for name, v in scenarios:
        for gap_rule in ('open','11_17'):
            def ok(a,b):
                return gap_rule == 'open' or (b-a)%405 in (11,17)
            count = Counter()
            # Enumerate only the 31-million product's reachable states.
            def profile(g):
                times = [v[m] for m in g if m in v] if v else [0]
                return min(times),max(times)
            for first in OPTIONS[0]:
                lo,hi = profile(first)
                if hi-lo > WIDTH:
                    continue
                states = Counter({(first[-1],len(first),int(len(first)==5),lo,hi):1})
                for col in OPTIONS[1:]:
                    following = Counter()
                    for group in col:
                        a,b = profile(group)
                        if b-a > WIDTH:
                            continue
                        for (last,n,q,x,y),total in states.items():
                            low,high = min(x,a),max(y,b)
                            if high-low<=WIDTH and ok(last,group[0]):
                                following[group[-1],n+len(group),q+(len(group)==5),low,high] += total
                    states = following
                for (last,n,q,x,y),amount in states.items():
                    if ok(last,first[0]):
                        count[n,q,int(23 in first)] += amount
            rows.extend((name,gap_rule,*key,amount) for key,amount in sorted(count.items()))
            if name=='shape' and gap_rule=='open':
                assert sum(count.values())==31492800
    save('counts','names allowed_gaps positions fives includes23 lists',rows)
    return rows


def report(result, key, delta, rate, witness):
    # delta and rate are signed quantities. Positive always favors 358.
    c = result[key]
    c[0] += 1
    c[1] += delta > 0
    c[2] += delta == 0
    c[3] += rate > 0
    c[4] += rate == 0
    c[5] += delta > 0 and rate > 0
    c[6] += delta < 0 and rate < 0
    if delta < c[7]:
        c[7], c[9] = delta, witness
    if delta > c[8]:
        c[8] = delta


def exhaustive():
    variants = [positions(mode,step) for mode,step in BANDS]
    # The raw 65 outlier cannot invalidate the spread test. Every layout includes
    # a point near zero, and all qualifying arcs are narrower than 30 days here.
    assert all(max(v.values())<20*SCALE and min(v.values())>-118*SCALE
               for v in variants)
    cols = [columns(r.MAIN,y,'retain',k) for y,k in CHECK]
    left,right = (half(OPTIONS[:4],variants,cols),half(OPTIONS[4:],variants,cols))
    target = packed_targets(r.MAIN)['north']
    counts, limits = Counter(), {}
    tallies = defaultdict(lambda: [0]*7+[1000,-1000,None])
    agreements = Counter()
    examples, cases = {}, []
    for size in sorted(left):
        for (one,n1,a,b,i1,range1,first) in left[size]:
            inc = int(23 in one)
            for (two,n2,c,d,i2,range2,second) in right[55-size]:
                five = n1+n2
                gaps = i1 + ((c-b)%405,) + i2 + ((a-d)%405,)
                normal = int(min(gaps)>=11 and max(gaps)<=17)
                assert all(g%6==5 for g in gaps)
                sel = (one,two)
                scores = []
                for u,v in zip(first,second):
                    s = u | v
                    scores.append(((s&target).bit_count(),s.bit_count()))
                matches = []
                for (mode,step),(l1,h1),(l2,h2) in zip(BANDS,range1,range2):
                    span = max(h1,h2)-min(l1,l2)
                    key = (mode,step,five,inc,normal)
                    if key not in limits or span < limits[key][0]:
                        limits[key] = (span,sel)
                    for w in COVER:
                        if span<=w:
                            counts[(*key,w)] += 1
                    if step==NODE and span<=WIDTH:
                        matches.append(mode)
                base = (five,inc,normal)
                counts[('none',0,*base,0)] += 1
                if matches:
                    t = set(one|two)
                    cases.append((text(matches),*base,text(gaps),signature(t-FIG),signature(FIG-t),
                                  *(z for p in scores for z in p)))
                either = []
                for off,y in ((0,1083),(3,1116)):
                    good = True
                    h,n = scores[off+1]
                    for rival,j in (('223',off),('405',off+2)):
                        alt,m = scores[j]
                        delta,rate = h-alt,h*m-alt*n
                        good = good and delta>0 and rate>0
                        report(tallies, (*base,y,rival),delta,rate,sel)
                        if delta<=0:
                            k = (*base,y,rival)
                            if k not in examples or delta<examples[k][0]:
                                examples[k]=(delta,sel,tuple(scores[off:off+3]))
                    either.append(int(good))
                agreements[(*base,*either)] += 1
    assert sum(agreements.values())==1008270
    assert sum(n for (q,*_),n in agreements.items() if q==0)==6960
    assert len(cases)==158
    assert sum('bridge' in w[0] for w in cases)==3
    assert sum('edited' in w[0] for w in cases)==3
    save('layout_counts','names step fives includes23 gaps11or17 width lists',
         ((name,step/SCALE,f,inc,g,w/SCALE,n) for (name,step,f,inc,g,w),n in sorted(counts.items())))
    save('layout_limits','names step fives includes23 gaps11or17 least_days witness',
         ((name,step/SCALE,f,inc,g,span/SCALE,signature(a|b))
          for (name,step,f,inc,g),(span,(a,b)) in sorted(limits.items())))
    save('layout_scores','fives includes23 gaps11or17 anchor rival lists more_hits equal_hits '
         'higher_rate equal_rate wins_both loses_both min_gain max_gain example_min',
         ((*key,*x[:-1],signature(x[-1][0]|x[-1][1])) for key,x in sorted(tallies.items())))
    save('layout_joint','fives includes23 gaps11or17 wins1083 wins1116 lists',
         ((*key,n) for key,n in sorted(agreements.items())))
    save('layout_cases','names fives includes23 gaps11or17 gaps added removed '+
         ' '.join('hits'+str(y)+'_'+k+' warnings'+str(y)+'_'+k for y,k in CHECK),cases)
    save('layout_examples','fives includes23 gaps11or17 anchor rival gain_358 selected '
         'hits223 warnings223 hits358 warnings358 hits405 warnings405',
         ((*key,d,signature(a|b),*(e for pair in scores for e in pair))
          for key,(d,(a,b),scores) in sorted(examples.items())))
    return counts


if __name__ == '__main__':
    paths = variants_by_count()
    totals = exhaustive()
    for source,rule,n,q,i,count in paths:
        if n==55:
            name, step, w = ('none',0,0) if source=='shape' else (source,NODE,WIDTH)
            assert count==sum(totals[name,step,q,i,g,w] for g in ([0,1] if rule=='open' else [1]))
    print('All 1,008,270 layouts scored. Variable-size path counts checked at length 55.')

"""Release the number of groups and confront extra, less certain Copán records."""
from collections import Counter, defaultdict
from itertools import accumulate, combinations, product
from math import prod
from five_adjacent import C, DATE, LENGTH, lunar, save, text
from five_periods import (AGES, PRIMARY, PERIODS, NOMINAL, reduce_dates, arcs, parts,
                          rotations, ways, realizations, sample, first_options)


def shapes(i, gap, c, required, forbidden):
    # Store one example and the multiplicity of each kind of segment. The dates
    # constrain only its first group and the totals of the remaining groups.
    counts, examples = Counter(), {}
    for n,short,_ in parts(gap,c):
        for indices in combinations(range(int(c==6),n),short):
            seq = tuple(5 if j in indices else 6 for j in range(n))
            positions = set(accumulate(seq,initial=i))
            if required-positions or forbidden & positions:
                continue
            key = seq[0],seq[1:].count(5),seq[1:].count(6)
            counts[key] += 1
            examples.setdefault(key,seq)
    return [(key,counts[key],examples[key]) for key in counts]


def unconstrained():
    marks,days = reduce_dates(AGES,PRIMARY)
    a = arcs(223,marks,PRIMARY)
    results,examples = [],[]
    for starts,at23 in product(((),(76,),(211,),(76,211)),(False,True)):
        label = '_'.join(map(str,starts)) or 'none'
        required = {(start+6*j)%223 for start in starts for j in range(5)}
        if at23:
            required.add(23)
        forbidden = {(start+6*j)%223 for start in starts for j in (-1,5)}
        options = [shapes(i,gap,c,required & set(range(i,i+gap)),forbidden)
                   for i,gap,k,c in a]
        by,shown = Counter(),set()
        for selected in product(*options):
            status = tuple((k,*key) for k,(key,_,_) in zip('MNTA',selected))
            multiplicity = prod(n for key,n,seq in selected)
            segments = tuple(seq for key,n,seq in selected)
            groups = sum(segments,())
            n = len(groups)
            numbers = (sum(map(len,segments[:3]))-2*n,0,len(segments[0]),sum(map(len,segments[:2])))
            heads = ''.join('cls'[x%3] for x in numbers)
            by[n,'any'] += multiplicity
            for D in (6585,6586):
                fits = realizations(status,D)
                if not fits:
                    continue
                by[n,D] += multiplicity
                if heads=='scsc':
                    by[n,D,'heads'] += multiplicity
                for offset in fits:
                    by[n,D,offset] += multiplicity
                if (n,D,heads) in shown:
                    continue
                shown.add((n,D,heads))
                t = min(fits)
                months,sums = sample(segments,*fits[t])
                assert len(months)==223 and sum(months)==D
                for k in 'AMNT':
                    q,r = divmod(marks[k]+C[k]-1,223)
                    assert q*D+sum(months[:r])-t==days[k]
                examples.append((label,int(at23),n,D,heads,t,152-AGES['M']-t,
                                 text(numbers),text(groups),text(sums),text(months)))
        for n in sorted(ways(a)):
            for D in (6585,6586):
                results.append((label,int(at23),n,6*n-223,D,by[n,'any'],by[n,D],by[n,D,'heads'],
                                *(by[n,D,j] for j in range(116,121))))
    save('period_free','require_fives require23 groups short days ordinals dated with_heads '
         'offset116 offset117 offset118 offset119 offset120',results)
    save('period_free_examples','require_fives require23 groups days heads_AMNT offset origin_shift '
         'groups_AMNT group_sizes segment_days month_lengths',examples)


def extra_records():
    base,_ = reduce_dates(AGES,PRIMARY)
    dates = [('T1',10,0),('T1',5,0),('S12',3,0)]
    dates += [('T3',a,delta) for delta in (0,-20) for a in range(30)]
    results = []
    for (k,age,delta),c,scope,p in product(dates,range(1,7),('AMNT','MNT'),PERIODS):
        gap = DATE[k]+delta-age-DATE['M']+AGES['M']
        mark = lunar(gap)+C['M']-c
        marks = {**{q:base[q] for q in scope},k:mark}
        coeff = {**PRIMARY,k:c}
        a = arcs(p,marks,coeff)
        n = ways(a)
        results.append((scope,p,k,age,delta,c,int(c==C[k]),gap,lunar(gap),mark,mark%p,
                        text(s for _,s,_,q in a if not list(parts(s,q))),
                        sum(n.values()),n[NOMINAL[p]],len(list(rotations(p,a)))))
    save('period_extra','scope period record age date_shift C trial_C days moons group_start residue '
         'bad_gaps any_orders fixed_count prefix_rotations',results)


def day_ranges(status,D,flex):
    # Permit 147 as well as 148 in the sensitivity test. Keep each month in 29 or 30.
    marks,days = reduce_dates(AGES,PRIMARY)
    opts = [first_options(g,C[k],LENGTH[k],flex) for k,g,_,_ in status]
    good = set()
    for choice in product(*opts):
        starts = [days[k]-pref-D*(marks[k]//223) for (k,*_),(v,pref) in zip(status,choice)]
        if all(v+(148-flex)*s+177*l <= y-x <= v+148*s+178*l
               for ((v,pref),(_,g,s,l),x,y) in zip(choice,status,starts,starts[1:]+[starts[0]+D])):
            good.add(-starts[0])
    return good


def short_days():
    # Only the two strictly bounded runs with the four primary records.
    marks,_ = reduce_dates(AGES,PRIMARY)
    a = arcs(223,marks,PRIMARY)
    rows = []
    for at23 in (0,1):
        required = {211,217,0,6,12,76,82,88,94,100}
        if at23:
            required.add(23)
        forbidden = {205,18,70,106}
        if not at23:
            forbidden.add(23)
        options = [shapes(i,gap,c,required & set(range(i,i+gap)),forbidden)
                   for i,gap,k,c in a]
        for D,flex in product((6585,6586),(0,1)):
            by = Counter()
            for selected in product(*options):
                status = tuple((k,*key) for k,(key,_,_) in zip('MNTA',selected))
                n = sum(len(seg) for _,_,seg in selected)
                multiplicity = prod(b for key,b,seq in selected)
                offsets = day_ranges(status,D,flex)
                if not flex:
                    assert set(realizations(status,D))==offsets
                by[n,'any'] += multiplicity
                if offsets:
                    by[n,'fit'] += multiplicity
                if 118 in offsets:
                    by[n,'at1919'] += multiplicity
            rows.extend((D,flex,at23,n,by[n,'any'],by[n,'fit'],by[n,'at1919']) for n in sorted(ways(a)))
    save('period_short_days','days allow147 at23 groups ordinals dated match_day1919',rows)



if __name__=='__main__':
    unconstrained()
    extra_records()
    short_days()
    print('Checked all group counts at 223, both exact fives and 3,024 extra readings and scopes.')

"""Necessary conditions on periodic lunar groups, distinct from warning replays."""
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import accumulate, combinations, pairwise, product
from math import comb
from five_adjacent import C, DATE, GROUPS, LENGTH, SLOTS, group, lunar, rotate, save, signature, text

PERIODS=(53,223,358,405)
NOMINAL={p:SLOTS.index(p)+1 for p in PERIODS}
RECORDS='AMNT'
AGES={'A':15,'M':2,'N':1,'T':11}
PRIMARY={k:C[k] for k in RECORDS}


def reduce_dates(ages,counts):
    # Return boundary of the group and the elapsed days to the moon itself relative to M.
    days={k:DATE[k]-ages[k]-DATE['M']+ages['M'] for k in RECORDS}
    marks={k:lunar(days[k])+counts['M']-counts[k] for k in RECORDS}
    for i,j in combinations(RECORDS,2):
        assert marks[i]-marks[j]==lunar(days[i]-days[j])-counts[i]+counts[j]
    return marks,days


def arcs(p,marks,counts,omit=''):
    positions=defaultdict(list)
    for k,b in marks.items():
        if k!=omit:positions[b%p].append(k)
    left=sorted(positions)
    return [(i,j-i,''.join(positions[i]),max(counts[k] for k in positions[i]))
            for i,j in pairwise([*left,left[0]+p])]


def parts(size,c):
    # Counts of sequences indexed by number of groups, first size at least C.
    for n in range((size+5)//6,size//5+1):
        n5=6*n-size
        a=comb(n-int(c==6),n5)
        if a:yield n,n5,a


def ways(segments):
    counts=Counter({0:1})
    for _,s,_,c in segments:
        more=Counter()
        for n,five,k in parts(s,c):
            for r,u in counts.items():more[r+n]+=k*u
        counts=more
    return counts


def rotations(p,segments):
    v=GROUPS['Dresden'][:NOMINAL[p]]
    # For leave-M-out trials start the count at the first remaining boundary.
    for z in range(len(v)):
        by={i:n for i,n in zip(accumulate(rotate(v,z),initial=0),rotate(v,z))}
        if all(a-segments[0][0] in by and by[a-segments[0][0]]>=c for a,s,k,c in segments):
            yield z+1


def checks():
    for label in ['primary','age_M5','N_minus1','N_zero','N_two','N_27','N_28','N_29',
                  'C_N0','C_N2','C_M4','C_M6','C_A5','C_T5','T_age10','T_age12',
                  'omit_A','omit_M','omit_N','omit_T']:
        ages=AGES.copy()
        counts=PRIMARY.copy()
        omit=''
        if label.startswith('omit'):omit=label[-1]
        if label=='age_M5':ages['M']=5
        if label.startswith('N_'):
            fmt={'minus1':-1,'zero':0,'two':2,'27':27,'28':28,'29':29}
            ages['N']=fmt[label[2:]]
        if label.startswith('C_'): counts[label[-2]]=int(label[-1])
        if label.startswith('T_age'):ages['T']=int(label[-2:])
        yield label,ages,counts,omit


def sensitivity():
    table,detail,control=[],[],[]
    for label,ages,c,omit in checks():
        marks,days=reduce_dates(ages,c)
        for p in PERIODS:
            a=arcs(p,marks,c,omit)
            n=NOMINAL[p]
            counts=ways(a)
            matches=list(rotations(p,a))
            table.append((label,p,n,omit,text(marks.values()),text(k for i,s,k,q in a),
                          text(i for i,s,k,q in a),text(s for i,s,k,q in a),
                          text(s for i,s,k,q in a if not list(parts(s,q))),
                          sum(counts.values()),counts[n],len(matches),signature(matches)))
            if label=='primary':
                for i,s,k,q in a:
                    options=list(parts(s,q))
                    detail.append((p,k,i,q,s,signature(m for m,f,t in options),
                                   text(f for m,f,t in options),sum(t for m,f,t in options)))
        if label=='primary':
            for p in range(200,426):
                a=arcs(p,marks,c)
                counts=ways(a)
                nearest=round(69*p/405)
                ratio=round(38*p/223)
                control.append((p,nearest,ratio,text(k for i,s,k,q in a),text(s for i,s,k,q in a),
                                sum(counts.values()),counts[nearest],counts[ratio]))
    save('period_cases','case period groups omitted marks_AMNT order positions gaps impossible_arcs '
         'all_orders fixed_group_orders prefix_rotations rotation_ids',table)
    save('period_arcs','period start position C gap group_counts short_counts orders',detail)
    save('period_controls','period near405 near223 order gaps all_orders at_near405 at_near223',control)


def exact_words(arcs,n):
    def extend(i,left,old):
        if i==len(arcs):
            if left==0:yield old
            return
        _,s,_,c=arcs[i]
        remain=sum(t for _,t,_,_ in arcs[i+1:])
        for count,n5,_ in parts(s,c):
            if (left-count)*5<=remain<=(left-count)*6:
                for where in combinations(range(int(c==6),count),n5):
                    segment=tuple(5 if j in where else 6 for j in range(count))
                    yield from extend(i+1,left-count,old+(segment,))
    yield from extend(0,n,())


@lru_cache(None)
def block_options(n,c=0,length=0):
    return {(sum(word),sum(word[:c-1]) if c else 0):word for word in product((29,30),repeat=n)
            if (not c or word[c-1]==length) and sum(word) in ((148,) if n==5 else (177,178))}


@lru_cache(None)
def realizations(status,period_days):
    # A segment is identified by the record at its left end, size of the first group,
    # and how many short and long units follow. No assumption on their internal order.
    marks,d=reduce_dates(AGES,PRIMARY)
    choices=[]
    for k,first,short,long in status:
        opts=block_options(first,C[k],LENGTH[k])
        choices.append([(pref,total) for total,pref in opts])
    results={}
    for selection in product(*choices):
        t=selection[0][0]
        totals=[t+d[k]-(marks[k]//223)*period_days-pref
                for (k,*_), (pref,first) in zip(status,selection,strict=True)]
        assert totals[0]==0
        high=[]
        for (k,start,short,long),(pref,first),(y,z) in zip(
                status,selection,pairwise(totals+[period_days]),strict=True):
            extras=z-y-first-148*short-177*long
            if not 0<=extras<=long:break
            high.append(extras)
        else:
            results.setdefault(t,(selection,tuple(high)))
    return results


def sample(blocks,selection,high):
    months=[]
    parts=[]
    for k,seq,(pref,total),extra in zip('MNTA',blocks,selection,high,strict=True):
        part=list(block_options(seq[0],C[k],LENGTH[k])[total,pref])
        for g in seq[1:]:
            value=148 if g==5 else 177+int(extra>0)
            if g==6 and extra>0:extra-=1
            part.extend(block_options(g)[value,0])
        assert not extra
        months.extend(part)
        parts.append(sum(part))
    return months,parts


def words223():
    b,d=reduce_dates(AGES,PRIMARY)
    a=arcs(223,b,PRIMARY)
    assert [k for _,_,k,_ in a]==list('MNTA')
    totals=Counter()
    witnesses={}
    interiors=Counter()
    for segments in exact_words(a,38):
        word=sum(segments,())
        assert [sum(segment) for segment in segments]==[65,23,45,90]
        pos=set(accumulate(word,initial=0))
        short=[i for i,gap in enumerate(word) if gap==5]
        near=min(j-i for i,j in pairwise([*short,short[0]+38]))
        flags=tuple(int(j in pos) for j in (23,70,71,194))
        counts=tuple(group(word,b[k])[0] for k in RECORDS)
        heads=''.join('lsc'[('lsc'.index('c')+i)%3] for i in counts)
        assert all(group(word,b[k])[1]==1 for k in RECORDS)
        status=tuple((k,seq[0],seq[1:].count(5),seq[1:].count(6)) for k,seq in zip('MNTA',segments,strict=True))
        def qualifications(m):
            inside=all((m+6*j)%223 in pos for j in range(5))
            exact=inside and (m-6)%223 not in pos and (m+30)%223 not in pos
            return int(inside),int(exact)
        interiors[(near,int(23 in pos),int(70 in pos),int(194 in pos),int(205 in pos),
                   *qualifications(76),*qualifications(211))]+=1
        for day in (6585,6586):
            fits=realizations(status,day)
            key=(day,near,*flags,heads,signature(fits))
            totals[key]+=1
            if key not in witnesses and fits:
                t=min(fits)
                months,chunks=sample(segments,*fits[t])
                assert sum(months)==day
                for k in RECORDS:
                    q,m=divmod(b[k]+C[k]-1,223)
                    assert q*day+sum(months[:m])-t==d[k] and months[m]==LENGTH[k]
                witnesses[key]=(t,text(counts),text(word),text(chunks),text(months))
    save('period_boundaries','min_spacing at23 at70 at194 at205 core76 exact76 core211 exact211 orders',
         ((*k,n) for k,n in sorted(interiors.items())))
    header='days min_spacing at23 at70 at71 at194 heads_AMNT offsets_M'
    save('period_223',header+' orders',((*key,v) for key,v in sorted(totals.items())))
    save('period_examples',header+' offset group_numbers_AMNT groups segment_days moon_lengths',
         ((*key,*w) for key,w in sorted(witnesses.items())))


def segment_types(length,c):
    # Count orderings of the interior steps. The observed group comes first.
    for n,five,_ in parts(length,c):
        for first in (5,6):
            other=five-int(first==5)
            if first>=c and 0<=other<n:
                yield first,other,n-1-other,comb(n-1,other)


@lru_cache(None)
def first_options(n,c,want,allow147):
    assert 1<=c<=n
    return tuple(sorted({(sum(word),sum(word[:c-1])) for word in product((29,30),repeat=n)
                         if (not want or word[c-1]==want)
                         and (148-allow147<=sum(word)<=148 if n==5 else 177<=sum(word)<=178)}))


def fit_days(p,total,ages,coeff,need_lengths=True,allow147=False):
    marks,days=reduce_dates(ages,coeff)
    a=arcs(p,marks,coeff)
    if any(len(k)!=1 for i,s,k,c in a):
        raise ValueError('This test needs records in different groups.')
    count=0
    good=0
    for layout in product(*(segment_types(s,c) for i,s,k,c in a)):
        if sum(1+u+v for first,u,v,ways_here in layout)!=NOMINAL[p]:continue
        multiplicity=1
        for _,_,_,n in layout:multiplicity*=n
        count+=multiplicity
        options=[first_options(size,c,LENGTH[k] if need_lengths else 0,allow147)
                 for (_,_,k,c),(size,*_) in zip(a,layout,strict=True)]
        for variant in product(*options):
            starts=[days[k]-(marks[k]//p)*total-u for (_,_,k,_),(h,u) in zip(a,variant,strict=True)]
            pairs=pairwise(starts+[starts[0]+total])
            if all(h+(148-allow147)*f+177*l<=right-left<=h+148*f+178*l
                   for (left,right),(h,u),(_,f,l,_) in zip(pairs,variant,layout,strict=True)):
                good+=multiplicity
                break
    assert count==ways(a)[NOMINAL[p]]
    return count,good


def uncertainty():
    results=[]
    scenarios=[(label,a,c,True,False) for label,a,c,omit in checks() if not omit and c['N']>0]
    scenarios.extend([('A_age14',{**AGES,'A':14},PRIMARY,True,False),
                      ('A_age16',{**AGES,'A':16},PRIMARY,True,False),
                      ('allow147',AGES,PRIMARY,True,True),('no_lengths',AGES,PRIMARY,False,False)])
    for label,ages,c,need,flex in scenarios:
        for p,heights in {53:[1565],223:[6585,6586],358:[10571,10572],405:[11958,11959,11960]}.items():
            for total in heights:
                orders,feasible=fit_days(p,total,ages,c,need,flex)
                results.append((label,p,total,NOMINAL[p],text(ages.values()),text(c.values()),
                                int(need),int(flex),orders,feasible))
    save('period_uncertainty','case period days groups ages_AMNT counts_AMNT lengths allow147 orders possible',results)


if __name__=='__main__':
    sensitivity()
    words223()
    uncertainty()
    print('Checked four records, the three replay lengths, the 53-month scheme and period controls.')

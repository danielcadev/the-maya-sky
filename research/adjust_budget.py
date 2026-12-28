"""Exact 223-month calendar screen, with a month-level witness for every positive claim.

Two bounded runs fix the first part of a 39-group word. Moving whole, unobserved
groups inside the two free stretches preserves feasibility through month 100.
Fit patterns count distinct vectors of group durations for ONE representative.
Order counts count size words, each at most once. No priors on either.
"""
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import accumulate, combinations, pairwise, product
from math import comb
from adjust_data import CLOCKS, FIG, MOONS, SIZES, lc, load, lunations, save, text

REC='MNTA'
R=load('monuments/stelae')[:3]
A=load('monuments/neighbors')[0]
assert ''.join(r['id'] for r in R)+A['id']==REC
DATE=tuple(lc(r['lc']) for r in R+[A])
AGES=tuple(int(r['age_test']) for r in R)+(int(A['age_trial']),)
C=tuple(int(r['coefficient']) for r in R)+(int(A['c_trial']),)
LENS=tuple(int(r['length']) for r in R)+(int(A['A_days']),)
CUTS=(0,65,88,133,223)
MARKS=(0,65,88,-313)
MONTHS=(4,65,93,-308)
PROBES=(23,65,88,100,200,335)
TWO={23:679,65:1919}
PRIMARY=dict(zip(MOONS[:17],FIG[:17]))
OTHER=dict(zip(MOONS[:17],CLOCKS['names'][:17]))
TARGETS={'free':{},'65':{65:1919},'23_65':TWO,'23_65_88':TWO | {88:2599},
         'fig_to_100':PRIMARY,'guthe_to_100':OTHER}
N39=comb(5,2)*comb(12,5)


def subtract(ages):
    d=[t-a-DATE[0]+ages[0] for t,a in zip(DATE,ages)]
    assert tuple(lunations(t)+C[0]-c for t,c in zip(d,C))==MARKS
    assert tuple(lunations(t)+C[0]-1 for t in d)==MONTHS
    return tuple(d)


def layouts(n,k):
    for selected in combinations(range(n),k):
        yield tuple(5 if j in selected else 6 for j in range(n))


def double_words():
    for x,y in product(layouts(5,2),layouts(12,5)):
        yield ((6,6,5)+(6,)*8,(6,5,6,6),(6,6,5)+x,(6,)+y+(5,6,6))


def ordinary_words():
    for m,n,t in product(layouts(11,1),layouts(4,1),layouts(7,3)):
        yield (m,n,(6,)+t,(6,)*15)


@lru_cache(None)
def choices(size,who='',lengths=LENS,shorten=0):
    """Return all admissible (total, prefix) states with number and first month word."""
    out={}
    for w in product((29,30),repeat=size):
        s=sum(w)
        if size==5 and s!=148 and not (shorten==147 and s==147):continue
        if size==6 and s not in (177,178) and not (shorten==176 and s==176):continue
        p=0
        if who:
            r=REC.index(who)
            i=C[r]-1
            if w[i]!=lengths[r]:continue
            p=sum(w[:i])
        n,ex=out.get((s,p),(0,w))
        out[s,p]=(n+1,ex)
    return out


@lru_cache(None)
def remaining(seq,span,shorten):
    mins=tuple(148 if j==5 else 177 for j in seq)
    extra=span-sum(mins)+bool(shorten)
    longs=[i for i,f in enumerate(seq) if f==6]
    if not 0<=extra<=len(longs):return ()
    off=([i for i,v in enumerate(mins) if v-1==shorten] if shorten else [-1])
    out=[]
    for j in off:
        for hit in combinations([i for i in longs if i!=j],extra):
            v=list(mins)
            if j>=0:v[j]-=1
            for i in hit:v[i]+=1
            out.append(tuple(v))
    return tuple(out)


def solve(layout,day=6586,ages=AGES,lengths=LENS,shorten=0):
    """Enumerate admissible day words. When requested, exactly one 147 or 176."""
    d=subtract(ages)
    heads=[choices(seg[0],k,lengths,shorten) for k,seg in zip(REC,layout)]
    for head in product(*heads):
        count=sum(s==shorten for s,p in head)
        if count>1:continue
        pref=tuple(p for s,p in head)
        starts=tuple(di-mark//223*day+pref[0]-p for di,mark,p in zip(d,MARKS,pref))
        spans=tuple(y-x for x,y in pairwise(starts+(day,)))
        for where in (range(4) if shorten and not count else (-1,)):
            opts=[]
            for i,(ar,ds,(s,p)) in enumerate(zip(layout,spans,head)):
                u=remaining(ar[1:],ds-s,shorten if where==i else 0)
                if not u:break
                opts.append(u)
            else:
                for tails in product(*opts):
                    values=sum(((h[0],)+t for h,t in zip(head,tails)),())
                    yield values,pref,spans


def as_months(layout,solution,ages=AGES,lengths=LENS,shorten=0):
    values,pref,_=solution
    it=iter(values)
    count=1
    w=()
    for arc,k,p in zip(layout,REC,pref):
        for i,n in enumerate(arc):
            times,ex=choices(n,k if not i else '',lengths,shorten)[next(it),p if not i else 0]
            count*=times
            w+=ex
    for m,el,l in zip(MONTHS,subtract(ages),lengths):
        q,r=divmod(m,223)
        assert q*sum(w)+sum(w[:r])-pref[0]==el and w[r]==l
    assert len(w)==223 and sum(w)==sum(values) and sum(w[:4])==pref[0]
    return count,w


def check_day(days,period,m):
    q,r=divmod(m,223)
    return '' if r not in days else q*period+days[r]


def cases():
    yield 'base',6586,AGES,LENS,0
    for d in [6585,6587]:
        yield 'period_'+str(d),d,AGES,LENS,0
    for i,k in enumerate(REC):
        for a in sorted({AGES[i]-1,AGES[i]+1}|({5} if k=='M' else set())):
            yield 'age_'+k+str(a),6586,AGES[:i]+(a,)+AGES[i+1:],LENS,0
        changed=LENS[:i]+(59-LENS[i],)+LENS[i+1:]
        yield 'length_'+k+str(changed[i]),6586,AGES,changed,0
    for s in [147,176]:
        yield 'one_'+str(s),6586,AGES,LENS,s
    for a in product(*(range(v-1,v+2) for v in AGES)):
        if sum(x!=y for x,y in zip(AGES,a))==2:
            yield 'two_ages_'+'_'.join(map(str,a)),6586,a,LENS,0


def times(layout,v):
    return dict(zip(accumulate(sum(layout,()),initial=0),accumulate(v,initial=0),strict=True))


def matches(table,targets):
    return all(table.get(m)==d for m,d in targets.items())


def strict():
    layout=next(double_words())
    assert layout[-1][-4]==6
    yes200=comb(5,2)*comb(11,5)
    totals,examples,normal,placements,spansout=[],[],[],[],[]
    for label,day,ages,lengths,shorten in cases():
        counts=Counter()
        spots=defaultdict(set)
        days65=set()
        r65=defaultdict(set)
        spans=Counter()
        for sol in solve(layout,day,ages,lengths,shorten):
            v,p,span=sol
            t=times(layout,v)
            days65.add(t[65])
            r65[t[65]].add(p[0])
            if label=='base':
                n,word=as_months(layout,sol)
                spans[span]+=1
                normal.append((text(span),text(p),text(v),n,text(word)))
            for ref,test in TARGETS.items():
                if not matches(t,test):continue
                counts[ref]+=1
                if t[200]==5905:counts[ref+'_200_upper']+=1
                if t[200]==5906:counts[ref+'_200_names']+=1
                if shorten:
                    start=list(t)[v.index(shorten)]
                    spots[ref].add((start,start+(5 if shorten==147 else 6)))
                if counts[ref]==1:
                    n,word=as_months(layout,sol,ages,lengths,shorten)
                    examples.append((label,ref,text(ages),text(lengths),day,shorten or '',text(p),
                                     text(span),text(sum(layout,())),text(v),n,text(word)))
        for span,n in sorted(spans.items()):spansout.append((*span,n,N39))
        for ref in TARGETS:
            if spots[ref]:
                # A shortening on any unmarked group of the same size can move
                # to any such position in a reordered free stretch.
                locations=set(spots[ref])
                for left,right in ((105,133),(139,206)):
                    if any(left<=l<r<=right for l,r in locations):
                        for segment in layouts(5 if left==105 else 12,2 if left==105 else 5):
                            for l,r in pairwise(accumulate(segment,initial=left)):
                                if r-l==(5 if shorten==147 else 6):locations.add((l,r))
                placements.extend((label,ref,l,r,int((l,r) in spots[ref])) for l,r in sorted(locations))
            row=(label,day,text(ages),text(lengths),shorten or '',ref,text(sorted(days65)),
                 text(sorted(r65[1919])),counts[ref],N39 if counts[ref] else 0,
                 yes200 if counts[ref+'_200_upper'] else 0,yes200 if counts[ref+'_200_names'] else 0)
            totals.append(row)
    save('arc_options','M_to_N N_to_T T_to_A A_to_M duration_vectors_for_one_order eligible_orders',spansout)
    save('base_vectors','days_MNTA prefixes_MNTA group_days month_fillings example_29_30',normal)
    save('sensitivity','case period_days ages_MNTA lengths_MNTA exception target days65_before_target '
         'M_prefix_if_1919 representative_vectors orders also_at_200_upper also_at_200_names',totals)
    save('recoveries','case target start end in_example_order',placements)
    save('witnesses','case target ages_MNTA lengths_MNTA period_days exception prefixes_MNTA '
         'days_MNTA group_sizes group_days month_fillings example_29_30',examples)


def profiles():
    """Project every strict fit onto each named position. Use arc-local independence."""
    exemplar=next(double_words())
    fits=list(solve(exemplar))
    assert all(len(t)==len(exemplar[i]) for i,t in enumerate(exemplar))
    local={}
    for i,segment in enumerate(exemplar):
        # For a given boundary, durations attainable there depend only on the
        # number of earlier long and short groups in the arc (first is fixed).
        a=sum(map(len,exemplar[:i]))
        b=a+len(segment)
        for v,_,spans in fits:
            y=sum(v[:a])
            seq=v[a:b]
            for n in range(1,1+len(segment)):
                for short in range(0,min(n-1,segment.count(5))+1):
                    long=n-1-short
                    l=sorted(x for x in seq[1:] if x!=148)
                    if long>len(l):continue
                    pos=CUTS[i]+6*n-short
                    vmin=y+seq[0]+148*short+sum(l[:long])
                    vmax=y+seq[0]+148*short+sum(l[len(l)-long:])
                    local.setdefault((i,pos,n),set()).update(range(vmin,vmax+1))
    cnt=Counter()
    for order in double_words():
        cnt[0,0,0]+=1
        for i,s in enumerate(order):
            for n,r in enumerate(accumulate(s),1):
                cnt[i,CUTS[i]+r,n]+=1
    local[0,0,0]={0}
    out=[]
    for j,m in enumerate(MOONS):
        q,r=divmod(m,223)
        entries=[(count,{v+q*6586 for v in local[i,rr,n]}) for (i,rr,n),count in cnt.items() if rr==r]
        poss=set().union(*(t for _,t in entries))
        hits=[sum(k for k,t in entries if series[j] in t) for series in CLOCKS.values()]
        out.append((j+1,m,r,FIG[j],CLOCKS['names'][j],CLOCKS['upper'][j],sum(k for k,_ in entries),
                    text(sorted(poss)),*hits))
    save('profile_39','column month residue fig names upper orders_with_position possible_days '
         'orders_fig orders_names orders_upper',out)


@lru_cache(None)
def states(first,day):
    '''Totals at the four boundaries and at each first group, before checking the interiors.'''
    d=subtract(AGES)
    all_heads=[choices(s,k) for s,k in zip(first,REC)]
    for_test=[]
    for heads in product(*all_heads):
        p=tuple(x[1] for x in heads)
        cuts={m:e+p[0]-h-day*(mark//223) for m,e,h,mark in zip(CUTS,d,p,MARKS)}
        cuts[223]=day
        cuts.update((m+f,cuts[m]+a[0]) for m,f,a in zip(CUTS,first,heads))
        for_test.append((cuts,p))
    return for_test


def admit(layout,day,target):
    '''A fixed word permits a sum iff the number of needed extra days fits its sixes.'''
    seq=sum(layout,())
    idx={v:j for j,v in enumerate(accumulate(seq,initial=0))}
    if not set(target)<=idx.keys():return
    for cuts,p in states(tuple(s[0] for s in layout),day):
        if any(x in cuts and cuts[x]!=v for x,v in target.items()):continue
        anchors=sorted((cuts|target).items())
        values=()
        for (m,u),(n,v) in pairwise(anchors):
            mid=seq[idx[m]:idx[n]]
            extra=v-u-148*mid.count(5)-177*mid.count(6)
            if not 0<=extra<=mid.count(6):break
            for z in mid:
                values+=(148 if z==5 else 177+int(extra>0),)
                if z==6 and extra:extra-=1
        else:
            return values,p,tuple(cuts[b]-cuts[a] for a,b in pairwise(CUTS))


def controls():
    # At 39 groups a 12-group first arc costs >=1,921. The 11-group case
    # forces 16 groups in the final arc even after dropping both runs.
    arcout=[]
    for mn,am in ((11,15),(11,16),(12,15)):
        a5,b5=6*mn-65,6*am-90
        w=comb(mn,a5)*4*comb(7,3)*comb(am-1,b5)
        lo=a5*148+(mn-a5)*177
        past=29+148*b5+177*(am-b5-1)
        hi=subtract(AGES)[1]-subtract(AGES)[3]-6586-past
        arcout.append((mn+12+am,mn,am,w,lo,past,hi,int(lo<=1919<=hi)))
    save('budget','groups M_N_groups A_M_groups orders min_M_N min_after_A_moon_start max_M_N '
         'bound_allows_1919',arcout)
    tests={**TARGETS,**{'fig_to_'+str(m):dict(zip(MOONS[:i],FIG[:i])) for i,m in
                        enumerate(MOONS,1) if 106<=m<=135}}
    results,details=[],[]
    for period in (6585,6586,6587):
        cnt=Counter()
        seen=Counter()
        for order in ordinary_words():
            pos=set(accumulate(sum(order,()),initial=0))
            def run(m):
                return all((m+i*6)%223 in pos for i in range(5)) and all(
                    (m+i)%223 not in pos for i in (-6,30))
            flags=(run(76),run(211))
            for name,test in tests.items():
                if not set(test)<=pos:continue
                seen[name]+=1
                sol=admit(order,period,test)
                if not sol:continue
                cnt[name]+=1
                for idx,value in enumerate(flags):
                    if value:cnt[name,idx]+=1
                if all(flags):cnt[name,'both']+=1
                if cnt[name]==1:
                    n,w=as_months(order,sol)
                    details.append((period,name,text(sum(order,())),text(sol[0]),text(sol[1]),text(w)))
        for name in tests:
            results.append((period,name,1540,seen[name],cnt[name],cnt[name,0],cnt[name,1],cnt[name,'both']))
    save('orders_38','period_days target candidates boundaries fit also_exact76 also_exact211 both',results)
    save('example_38','period_days target sizes durations prefixes_MNTA example_29_30',details)


def no_repeat():
    '''Witness with a free prehistory up to 0. Use the entire Dresden word from 0 on.'''
    out=[]
    d=subtract(AGES)
    for ref,schedule in CLOCKS.items():
        after=()
        for start,step,t,u in zip([0]+MOONS, SIZES,[0]+schedule,schedule):
            who={0:'M',65:'N',88:'T'}.get(start,'')
            p=0 if not who else d[REC.index(who)]+118-t
            after+=choices(step,who)[u-t,p][1]
        assert len(after)==405 and sum(after)==schedule[-1]
        span=-d[-1]-118
        ago=-MONTHS[-1]-1
        for count in range((ago+5)//6,ago//5+1):
            fives=6*count-ago
            sixes=count-fives
            extra=span-LENS[-1]-148*fives-177*sixes
            if not 0<=extra<=sixes:continue
            before=(LENS[-1],)
            for size,value in [(6,178)]*extra+[(6,177)]*(sixes-extra)+[(5,148)]*fives:
                before+=choices(size)[value,0][1]
            assert len(before)==-MONTHS[-1] and sum(before)==span
            for e,a,h in zip(d,MONTHS,LENS):
                ix=len(before)+a
                assert sum((before+after)[:ix])-span-118==e and (before+after)[ix]==h
            out.append((ref,span,ago,count,fives,sixes,extra,comb(count,fives),
                        text(before),text(after)))
    save('no_223','clock A_moon_to_zero unobserved_moons groups fives sixes sixes_at178 '
         'possible_preorders from_A_sixth_to_zero following_405',out)


if __name__=='__main__':
    strict()
    profiles()
    controls()
    no_repeat()
    print('Checked 223-month budgets, relaxed controls and an unrepeated prehistory.')

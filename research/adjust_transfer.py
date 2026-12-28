"""Independent clocks as tests of a rigid 162-month transfer.

All shifts are tested before looking at Cobá. The Era is a computed date.
The historical pair can be tested even without it. These are transfer
hypotheses, not a claim that the three communities shared a calendar.
"""
from collections import Counter,defaultdict
from itertools import pairwise,product
from math import comb
from adjust_data import CLOCKS,FIG,MOONS,delta,load,save,text
from adjust_cycles import XD,folded,gaps,ways,shift,xfits,witness

P,D=162,4784
COBA=load('evidence/coba')
DATES=[int(r['elapsed_days']) for r in COBA]
AGE=tuple(int(r['age']) for r in COBA)
assert AGE==(23,25,19) and all(r['c']=='1' and r['month_days']=='30' for r in COBA)


def constraints(ages):
    m=[t-a for t,a in zip(DATES,ages)]
    short=289*D-(m[1]-m[0])
    long=290*D-(m[2]-m[0])
    # Even without using C, each multiple has a unique possible residual length.
    assert [(q+29)//30 for q in (short,long,long-short)]==[6,42,36]
    assert [q//29 for q in (short,long,long-short)]==[6,42,36]
    assert m[2]-m[1]==D-(long-short)
    return short,long


def limits(g):
    # Exact lower and upper day of each prefix. Values between consecutive
    # template marks can be chosen independently of other gaps.
    b={}
    for (a,x),(c,y) in pairwise(g):
        for i in range(a,c+1):
            b[i]=max(x+29*(i-a),y-30*(c-i)),min(x+30*(i-a),y-29*(c-i))
    return b


def relative(b,m):
    q,r=divmod(m,P)
    lo,hi=b[r]
    return lo+q*D,hi+q*D


def extrema(g,n):
    b=limits(g)
    for m in range(P):
        lo,hi=b[m]
        u,v=relative(b,m+n)
        # Include bounds from duration and complement for short, sparsely anchored gaps.
        yield m,max(u-hi,29*n,D-30*(P-n)),min(v-lo,30*n,D-29*(P-n))


def angles(g,short,long,era=True,month=0):
    '''One row per allowed relative phase. Test joint, not just individual bounds.'''
    b=limits(g)
    # s marks the Era moon modulo 162. An unused virtual origin does not
    # restrict the shift of a test that only uses the historical pair.
    marks=[(-6,-short),(-42,-long)]+([(0,0)] if era else [])
    if month:
        marks+=[(m+month,d+30*month) for m,d in marks]
    for s in range(P):
        lo,hi=b[s]
        if not era:lo,hi=-1,4800
        for m,d in marks:
            x,y=relative(b,s+m)
            lo,hi=max(lo,x-d),min(hi,y-d)
            if hi<lo:break
        for offset in range(lo,hi+1):
            merged=folded(g+[(s+m,offset+d) for m,d in marks],P,D)
            if ways(merged):
                yield s,merged
                break


def traces():
    for ref,base in CLOCKS.items():
        for where in MOONS:
            fixed=shift(base,where)
            g=folded(zip(MOONS,fixed),P,D)
            if ways(g):yield ref,where,g


def test_coba():
    out,byage,spans,wit,allages=[],[],[],[],[]
    a0=constraints(AGE)
    assert a0==(178,1244)
    options=[]
    for eps in product((-1,0,1),repeat=3):
        ages=tuple(u+j for u,j in zip(AGE,eps))
        a,b=constraints(ages)
        # Equal C1 interpreted as group start. Enumerate long-step counts over
        # the first 20, the next 6 and last semester. The 27-step drawing
        # is a reconstruction, never an additional independent ancient record.
        needed=[D-b-177*20,b-a-177*6,a-177]
        n=comb(20,needed[0])*comb(6,needed[1]) if (
            0<=needed[0]<=20 and 0<=needed[1]<=6 and 0<=needed[2]<=1) else 0
        at0=n*int(a==178)
        rot=sum(D-sum((delta(XD)*2)[i:i+20])==b and (delta(XD)*2)[i+26]==a for i in range(27))
        allages.append((*ages,a,b,D-b+a,text(needed),n,at0,rot))
        options.append((eps,ages,a,b))
    for label,m,g in traces():
        cnt=Counter()
        summary=defaultdict(set)
        for n in (6,36,42,65,126):
            bounds=list(extrema(g,n))
            lo,hi=min(r[1] for r in bounds),max(r[2] for r in bounds)
            spans.append((label,m,n,lo,hi,text(r[0] for r in bounds if r[1]==lo),
                          text(r[0] for r in bounds if r[2]==hi)))
        for eps,ages,a,b in options:
            changes=sum(abs(v) for v in eps)
            flags=[]
            for name,era,mo in (('pair',False,0),('all',True,0),('current30',True,1),('prior30',True,-1)):
                z=list(angles(g,a,b,era,mo))
                flags.append(len(z))
                if z:
                    summary[name].add(changes)
                    cnt[name]+=1
                    if cnt[name]==1:
                        s,w=z[0]
                        wit.append((label,m,name,text(ages),s,text(witness(w))))
                if not changes:cnt[name,'exact']=len(z)
            # Can the dated C1 months also be the beginnings of six-month
            # groups of 177 or 178? Every sequence totaling 4784 has a long
            # step, so it can be rotated to put 178 last as in Xultun.
            starts=[]
            for s,merged in angles(g,a,b):
                if xfits(merged,s,'all_groups')[0]:starts.append(s)
            if starts:
                summary['grouped'].add(changes)
                cnt['grouped']+=1
            byage.append((label,m,*ages,changes,*flags,len(starts),text(starts)))
        clean=lambda k:min(summary[k],default='')
        out.append((label,m,cnt['pair','exact'],cnt['all','exact'],clean('pair'),clean('all'),
                    clean('current30'),clean('prior30'),clean('grouped'),cnt['all'],cnt['grouped']))
    save('coba_only','era period accession six_days forty_two_days span126 required_longs_20_6_1 '
         'group_orders Xultun_tail_if_Era_zero drawing_rotations',allages)
    save('transfer_162','reading add_from pair_exact_phases three_exact_phases min_age_moves_pair '
         'min_moves_three min_moves_current30 min_moves_prior30 min_moves_grouped '
         'age_triples_with_fit age_triples_grouped',out)
    save('transfer_ages','reading add_from era period accession age_changes pair all_three current30 '
         'prior30 grouped grouped_phases',byage)
    save('transfer_examples','reading add_from test ages relative_phase example_Dresden_word',wit)
    save('interval_bounds','reading add_from span min_days max_days starts_at_min starts_at_max',spans)


if __name__=='__main__':
    test_coba()
    print('Transferred the 162-month candidate to all three Cobá ages and all relative phases.')

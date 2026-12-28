"""Post-fit controls. Advance civil days and compare a selected episode to all 31 runs."""
from itertools import product
from five_lunar_dates import (CASE, CORR, EVENTS, FIVE, FIXED, FULL, FULLDAY, LABELS,
                              NEW, SHIFTS, in_cycle, issuers, named, rows, save, signature)
from five_core import BASE, MONTH, SCALE
from five_calendar import calendars


def retime():
    tests=[]
    lengths=calendars()
    def elapsed(q):
        return (q*MONTH+SCALE//2)//SCALE
    segments=[('before',CASE-405,CASE-1),('middle',CASE,CASE+53),('after',CASE+54,CASE+458)]
    for phase,gmt in [(217,584283),(393,584286)]:
        anchor=CASE-phase
        day=NEW[anchor]
        inferred=(in_cycle(day,gmt)-BASE)%260+1
        assert inferred in (2,3)
        for rule,(tag,s) in product(FIXED,LABELS.items()):
            # Keep the actual epoch even when its residue is larger than the restart.
            for block,lo,hi in segments:
                warnings={k:z for k in range(lo,hi+1) if (z:=issuers(k,anchor,rule,'retain',s))}
                goals={k for k in EVENTS if lo<=k<=hi}
                covered=goals&warnings.keys()
                for name in ('direct','labels','fig1','guthe','block11960'):
                    if name=='block11960' and rule!='405':continue
                    def intervals(k,m):
                        j=k-anchor
                        if name=='direct':return elapsed(j)
                        if name=='block11960':return (j-m)//405*11960+lengths['fig1'][m]
                        return elapsed(j-m)+lengths[name][m]
                    dates={k:{day+intervals(k,m) for m in z} for k,z in warnings.items()}
                    cost=len({d+i for values in dates.values() for d in values for i in range(3)})
                    for row in (1,2,3):
                        hits=[0]*4
                        for k in covered:
                            n={NEW[k]-d+row for d in dates[k]}
                            f={FULLDAY[k]-15-d+row for d in dates[k]}
                            ok=bool(n & {1,2,3})
                            yes=bool(f & {1,2,3})
                            hits[0]+=ok
                            hits[1]+=yes
                            hits[2]+=any(1<=NEW[k]-d+row<=3 and 1<=FULLDAY[k]-15-d+row<=3 for d in dates[k])
                            hits[3]+=int(ok and FULLDAY[k]-NEW[k]==15)
                        tests.append((phase,gmt,rule,tag,name,row,int(row==inferred),block,
                                      len(goals),len(warnings),len(covered),cost,*hits))
    save('lunar_retimed','first_month gmt rule list clock anchor_row inferred segment '
         'events warnings hits day_budget new_hits full_hits both same_row',tests)


def single():
    cases=[]
    starts=[int(w['k_begin']) for w in rows('lunar_five_examples') if w['cut']=='0']
    for k,gmt,gap in product(starts,CORR,SHIFTS):
        perfect,both,bounded,marked,any23=[],[],[],[],[]
        for t in sorted(FULL):
            seq=[(t+j-1)%405+1 for j in FIVE]
            if not set(seq)<=FULL:continue
            pairs=[named(k+j,m,gmt,gap) for j,m in zip(FIVE,seq)]
            if not all(b<3 for a,b in pairs):continue
            perfect.append(t)
            if 23 in seq:any23.append(t)
            if t in (76,211):marked.append(t)
            if all(a<3 for a,b in pairs):both.append(t)
            if not any((t+h-1)%405+1 in FULL for h in (-6,30)):bounded.append(t)
        cases.append((k,gmt,gap,len(perfect),signature(perfect),len(both),signature(both),
                      signature(marked),signature(any23),signature(bounded)))
    save('lunar_five_dates','first gmt shift matches phases n_both both at76_or211 uses23 bounded69',cases)


if __name__=='__main__':
    retime()
    single()
    print('Checked the two selected epochs on a moving calendar and all single Copán fives.')

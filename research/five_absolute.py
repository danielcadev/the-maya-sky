"""Keep elapsed-time fits apart from a proposed calendar zero."""
from itertools import product
from five_stelae import (EPOCH,WITNESS,fit,free_count,functions,lc,model,observations,save,text)

FROM_M=lc(WITNESS['M']['lc'])-EPOCH
BLOCKS=model()['V53']
ORDER=list(map(len,BLOCKS))
C=(5,1,6)


def grouped(n,total,months,days,required,lengths):
    # Exactly one long semester among eight. The short group is always 148 days.
    ways=0
    for i,t in enumerate(lengths):
        if t==5:continue
        cut=[0]
        known=[0]
        for j,q in enumerate(lengths):
            cut.append(cut[-1]+q)
            known.append(known[-1]+(148 if q==5 else 177+(i==j)))
        assert cut[-1]==n and known[-1]==total
        ways+=free_count(n,total,months+cut,days+known,required)
    return ways


def run():
    fits,counts=[],[]
    for age,p,shift in product((2,5),range(9),(0,1)):
        ages=(age,1,11)
        boundaries,ok=fit('Copan',ages,C,ORDER,p)
        if not ok:continue
        d,m,h=observations('Copan',ages,C)
        blocks=BLOCKS[p:]+BLOCKS[:p]
        current=C[0]-1+shift
        o=sum(blocks,[])
        f=functions(o)
        j=[current+y for y in m]
        reset=FROM_M-age-f(current)
        elapsed=[f(u)-f(current)-days for u,days in zip(j,d)]
        lengths=[o[u%53] for u in j]
        label='completed' if shift else 'ordinal'
        fits.append((age,p+1,label,current,reset,text(lengths),int(lengths==[30]*3),
                     text(elapsed),int(elapsed==[0]*3),text(x for x in boundaries if x<=94),
                     *(reset+f(jj) if jj in boundaries else '' for jj in (23,65,70,71,88,94))))
        for use in (0,1):
            fixed={t%53:30 for t in j} if use else {}
            for actual in range(current*29,current*30+1):
                days=[0]+[actual+t for t in d]
                cuts=[0]+j
                ungrouped=free_count(53,1565,cuts,days,fixed)
                grouped_total=grouped(53,1565,cuts,days,fixed,list(map(len,blocks)))
                assert grouped_total<=ungrouped
                drawn=int(actual==f(current) and not any(elapsed) and
                          (not use or all(v==30 for v in lengths)))
                assert grouped_total>=drawn
                counts.append((age,p+1,label,use,FROM_M-age-actual,ungrouped,grouped_total,drawn))
    save('stelae_absolute','age_M group convention before_M origin_shift lengths length_fit '
         'day_errors day_fit boundaries elapsed23 elapsed65 elapsed70 elapsed71 elapsed88 elapsed94',fits)
    save('stelae_counts','age_M group convention use_A origin_shift unrestricted grouped explicit',counts)
    print('Counted 53-month calendars with exact and shifted origins.')


if __name__=='__main__':
    run()

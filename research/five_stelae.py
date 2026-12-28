"""Use six published Lunar Series records apart from seven reconstructed positions."""
from itertools import accumulate,product,pairwise
from math import comb
from five_core import (FULL,ROOT,SLOTS,rows,save,signature,text)
from five_calendar import calendars
from five_lunar_dates import CORR,NEW,julian
from five_520 import MASKS

INPUT=ROOT/'data/monuments'
TRIPLES={'Copan':['M','N','T'],'Naranjo':['S13','S14','S8']}
WITNESS={w['id']:w for w in rows('stelae',INPUT)}
TABLE=rows('derived',INPUT)
PHASE=-15388


def lc(s):
    return sum(n*x for n,x in zip(map(int,s.split('.')),(144000,7200,360,20,1),strict=True))


EPOCH=lc(TABLE[0]['lc'])
MOON=2953059


def lunar(d):
    return (d*100000+MOON//2)//MOON


def reductions():
    audit,when=[],[]
    dates=calendars()
    for w in TABLE:
        label=w['id']
        pos=int(w['group'])
        turn=int(w['turn'])
        d=lc(w['lc'])-EPOCH
        assert (d+167)%520+1==int(w['day520'])
        m=(SLOTS[pos-1] if pos else 0)
        actual=lunar(d)
        measured=lc(WITNESS[label.split('_')[0]]['lc'])-EPOCH
        opens={0}
        for i in range(actual):
            if i in opens:
                opens.update(i+q for q in (223,358,405) if i+q<actual)
        residuals={actual-b for b in opens if 0<actual-b<=405}
        audit.append((label,w['lc'],measured-d,d,actual,pos,m+405*turn,actual-m-405*turn,
                      *(d-v[m]-turn*v[405] for v in dates.values()),d-dates['fig1'][m]-11960*turn,
                      w['day520'],*(int(int(w['day520'])%520 in z) for z in MASKS.values()),
                      signature(residuals),signature(residuals&FULL),signature({x+1 for x in residuals}&FULL)))
        for g in CORR:
            k=PHASE+actual
            when.append((label,g,julian(EPOCH+measured+g),julian(EPOCH+d+g),k,
                         julian(NEW[k]),EPOCH+d+g-NEW[k]))
    save('stelae_teeple','record inferred_lc days_before_record elapsed nearest_month group claimed_month '
         'month_error label_error fig1_error upper_error returned11960_error day520 arcs102 solar111 '
         'remainders written if_one_later',audit)
    save('stelae_days','record gmt record_julian inferred_julian k conjunction_copan inferred_minus_new',when)


def readings():
    for age_m,age_n,c in product((2,5),(-1,0,1,2,27,28,29),(1,0)):
        yield 'Copan',(age_m,age_n,11),(5,c,6),int((age_m,age_n,c)==(2,1,1))
    for c in (2,3):
        yield 'Naranjo',(27,7,21),(4,c,2),int(c==2)


def observations(site,ages,coeff):
    keys=TRIPLES[site]
    recorded=[lc(WITNESS[i]['lc']) for i in keys]
    starts=[r-t for r,t in zip(recorded,ages)]
    durations=[d-starts[0] for d in starts]
    distances=list(map(lunar,durations))
    boundaries=[m+coeff[0]-c for m,c in zip(distances,coeff)]
    return durations,distances,boundaries


def decomposition():
    data,parts=[],[]
    for site,ages,coeff,primary in readings():
        d,m,h=observations(site,ages,coeff)
        for i,j in [(0,1),(1,2),(0,2)]:
            points=m[j]-m[i]
            b=h[j]-h[i]
            keys=TRIPLES[site]
            hours=d[j]-d[i]
            assert lunar(hours)==points
            data.append((site,primary,text(ages),text(coeff),keys[i],keys[j],hours,points,
                         round(hours-points*MOON/100000,5),coeff[j]-coeff[i],b,int(b%6==0),
                         int(all(lunar(hours+z)==points for z in range(-4,5)))))
            if primary or site=='Naranjo':
                for groups in range((b+5)//6,b//5+1):
                    short=6*groups-b
                    parts.append((site,primary,keys[i],keys[j],b,groups,groups-short,short,
                                  comb(groups,short),comb(groups-short+1,short)))
    save('stelae_intervals','site primary ages counts first second days elapsed_lunations '
         'day_residual c_change boundary_gap six_only stable_plusminus4',data)
    save('stelae_parts','site primary first second gap groups long short unrestricted nonadjacent',parts)


def model():
    source=rows('groups',INPUT)
    def prefix(n):
        return [[int(w['d'+str(i)]) for i in range(1,7)] for w in source[:n]]
    models={'V53':prefix(9),'V30':prefix(5)}
    models['V53'][-1].pop()
    assert sum(sum(g) for g in models['V53'])==1565
    assert sum(sum(g) for g in models['V30'])==886
    return models


def starts(word,phase,length):
    steps=word[phase:]+word[:phase]
    offset,seq=0,[]
    while offset<=length:
        for q in steps:
            if offset<=length:seq.append(offset)
            offset+=q
    return seq


def fit(site,ages,coeff,word,phase):
    d,m,h=observations(site,ages,coeff)
    seq=starts(word,phase,max(610,h[-1]+7))
    at={x:i for i,x in enumerate(seq)}
    # Ordinal current moon. A sixth moon cannot occur in a five-moon block.
    ok=all(x in at and seq[at[x]+1]-x>=c>0 for x,c in zip(h,coeff))
    return seq,ok


def shapes():
    data,summary,possible=[],[],[]
    groups=[b-a for a,b in pairwise([0,*SLOTS])]
    patterns={'Dresden':groups,'six':[6],'V53':[6]*8+[5]}
    for site,ages,c,main in readings():
        d,m,h=observations(site,ages,c)
        for key,word in patterns.items():
            selected=[]
            for ph in range(len(word)):
                seq,ok=fit(site,ages,c,word,ph)
                if not ok:continue
                selected.append(ph+1)
                if main or site=='Naranjo':
                    data.append((site,main,text(c),key,ph+1,text(h),int(23 in seq),
                                 int(94 in seq),int(106 in seq),int(241 in seq),
                                 text(x for x in seq if h[1]<=x<=h[2]) if site=='Copan' else '',
                                 text(x for x in seq if x<=106)))
            summary.append((site,main,text(ages),text(c),key,len(word),len(selected),text(selected)))
    # The 65 interval admits multiple 5/6 decompositions. Isolate the sparse case.
    for p,q in product(range(1,12),range(1,5)):
        gaps=tuple(5 if n in (p,11+q) else 6 for n in range(1,17))
        seq=list(accumulate(gaps,initial=0))
        assert seq[11:12]+seq[15:]==[65,88,94]
        assert all(x in seq for x in (0,65,88,94))
        # Every fifth to seventh *active* warning would be a different assumption.
        possible.append((p,q,11+q-p,int(23 in seq),text(gaps[11:15]),text(seq[11:16]),
                         int(tuple(seq[:17])==tuple([0,*SLOTS[:16]])),text(seq)))
    save('stelae_paths','site primary counts model first_group boundaries at23 at94 at106 at241 '
         'last_link early_positions',data)
    save('stelae_rotations','site primary ages counts model phases matches first_groups',summary)
    save('stelae_sparse','first_short later_short short_spacing at23 steps23 positions23 '
         'dresden unrolled',possible)


def functions(word):
    p=list(accumulate(word,initial=0))
    def elapsed(m):
        cycles,i=divmod(m,len(word))
        return cycles*p[-1]+p[i]
    return elapsed


def free_count(n,total,months,days,required):
    # Count binary words by cuts after removing all complete cycles.
    fixed={}
    for m,y in zip(months,days):
        turns,j=divmod(m,n)
        h=y-turns*total-29*j
        if j in fixed and fixed[j]!=h:return 0
        fixed[j]=h
    fixed[n]=total-29*n
    count=1
    for i,j in pairwise(sorted(fixed)):
        certain={k:y for k,y in required.items() if i<=k<j}
        left=j-i-len(certain)
        tall=fixed[j]-fixed[i]-sum(y-29 for y in certain.values())
        if not 0<=tall<=left:return 0
        count*=comb(left,tall)
    return count


def chronologies():
    trial,flex=[],[]
    for site,ages,c,primary in readings():
        if not primary and (site!='Copan' or c[1]==0 or ages[1] not in (0,1,2)):continue
        d,m,h=observations(site,ages,c)
        a=[int(WITNESS[l]['length']) for l in TRIPLES[site]]
        for name,blocks in model().items():
            w=list(map(len,blocks))
            for p in range(len(w)):
                seq,works=fit(site,ages,c,w,p)
                order=blocks[p:]+blocks[:p]
                order=sum(order,[])
                w0=c[0]-1
                word=order[w0:]+order[:w0]
                f=functions(word)
                dates=[f(j) for j in m]
                elapsed=[x-y for x,y in zip(dates,d)]
                actual=[word[j%len(word)] for j in m]
                trial.append((site,primary,text(ages),name,p+1,text(h),int(works),int(23 in seq),
                              text(actual),int(actual==a),text(d),text(dates),text(elapsed),
                              max(map(abs,elapsed)),max(elapsed)-min(elapsed)))
            n,total=len(order),sum(order)
            for use in (0,1):
                required={j%n:y for j,y in zip(m,a)} if use else {}
                for tol in (0,1,2):
                    count=sum(free_count(n,total,m,[0,d[1]+u,d[2]+v],required)
                              for u,v in product(range(-tol,tol+1),repeat=2))
                    flex.append((site,primary,text(ages),name,use,tol,count))
    save('stelae_calendar','site primary ages pattern start_group boundaries c_fit at23 lengths '
         'a_fit required_days actual_days errors max_from_first max_between',trial)
    save('stelae_free','site primary ages pattern use_lengths tolerance words',flex)


if __name__=='__main__':
    reductions()
    decomposition()
    shapes()
    chronologies()
    print('Checked the six Lunar Series records and seven proposed group boundaries.')

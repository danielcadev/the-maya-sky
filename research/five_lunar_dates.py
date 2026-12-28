"""Date and visibility checks outside the Copán ten and at the 405 return."""
from collections import defaultdict
from itertools import product
from five_core import (FIXED,FULL,ROOT,forms,issuers,measures,names,r,rows,
                       save,sign_name,signature)
from five_lunar_case import (ALT,CASE,CLOCKS,FIVE,LIMITS,MAG,MONTHS,SITES,SRC,TEN,
                             WINDOWS,altitude,delta,julian)
from five_madrid import in_cycle
from prepare_restarts import jdn

NAMES=names('edited')
CORR=(584283,584285,584286)
SHIFTS=(0,14,15,16)
A, B=-17548,-17143
LABELS={**forms(),'all69':FULL}
EVENTS=measures()['lunar_Copan']
NEW={int(w['k']):jdn(w['date'])+int((float(w['ut'][:2])*60+float(w['ut'][3:])+SITES['Copan'][1]*4)//1440)
     for w in rows('new_moons',ROOT/'data/restarts')}
FULLDAY={int(w['k']):int(w['local_jdn']) for w in rows('transfer_lunar_sky',ROOT/'results/roles')
         if w['site']=='Copan'}


def named(k,m,g,shift):
    n=(in_cycle(NEW[k],g)-NAMES[m])%260
    t=(in_cycle(FULLDAY[k],g)-NAMES[m]-shift)%260
    return n,t


def score(events,start,end,rule,epoch,lst,g,shift):
    warnings=new=full=both=joint=hits=0
    for k in range(start,end+1):
        issues=issuers(k,epoch,rule,'retain',lst)
        if not issues: continue
        warnings+=1
        if k not in events: continue
        hits+=1
        z=[named(k,m,g,shift) for m in issues]
        new+=any(n<3 for n,t in z)
        full+=any(t<3 for n,t in z)
        both+=any(t<3 and n<3 for n,t in z)
        joint+=any(t==n and n<3 for n,t in z)
    return (sum(k in events for k in range(start,end+1)),warnings,hits,new,full,both,joint)


def validation():
    fits,observed,transfer=[],[],[]
    chosen={CASE+j for j in TEN}
    assert chosen<=EVENTS
    for rule in FIXED:
        n=int(rule)
        for t in range(n):
            src={j:issuers(t+j,0,rule,'retain',FULL) for j in TEN}
            if not all(src.values()):continue
            for g,shift in product(CORR,SHIFTS):
                k0=CASE-t
                scores=score(chosen,CASE,CASE+53,rule,k0,FULL,g,shift)
                if scores[4]!=10: continue
                fits.append((rule,t,g,shift,k0,julian(NEW[k0]),sign_name(in_cycle(NEW[k0],g)),
                             int(k0 in EVENTS),int(k0 in r.ECLIPSES),*scores))
                for j in TEN:
                    k=CASE+j
                    for m in src[j]:
                        a,b=named(k,m,g,shift)
                        if b>=3:continue
                        observed.append((rule,t,g,shift,k,j,m,julian(NEW[k]),sign_name(in_cycle(NEW[k],g)),
                                         julian(FULLDAY[k]),sign_name(in_cycle(FULLDAY[k],g)),
                                         NAMES[m],sign_name(NAMES[m]),FULLDAY[k]-NEW[k],
                                         a+1 if a<3 else '',b+1,int(a==b),MAG[k]))
                for label,s in LABELS.items():
                    for period,lo,hi in [('before',CASE-405,CASE-1),('middle',CASE,CASE+53),
                                         ('after',CASE+54,CASE+458)]:
                        transfer.append((rule,t,g,shift,label,period,lo,hi,
                                         *score(EVENTS,lo,hi,rule,k0,s,g,shift)))
    fields='targets alerts hits new_names full_names both same_row'
    save('lunar_perfect','rule residue gmt shift origin conjunction origin_name local_umbral world_solar '+fields,fits)
    save('lunar_perfect_days','rule residue gmt shift k offset station new_date new_name full_date '
         'full_name ordinal first_label phase_days new_row full_row same_row umbral_magnitude',observed)
    save('lunar_adjacent','rule residue gmt shift list segment lo hi '+fields,transfer)


def deeper():
    assert B-A==405
    v=defaultdict(dict)
    for row in rows('moon',SRC):
        k=int(row['k'])
        if min(abs(k-A-12),abs(k-B-12))>18: continue
        pt=int(row['point'])
        s5=delta(MONTHS[k]['date_tt'])
        base=float(row['tdb_minus_ut'])
        for clock,dt in zip(CLOCKS,(float(MONTHS[k]['delta_t']),s5,s5-300,s5+300,base)):
            v[clock,k][pt]=altitude(row,dt-base)
    data,checks,positions=[],[],[]
    for a in (A,B):
        for h in (-6,*FIVE,30):
            k=a+h
            if k not in MONTHS:
                assert h in (-6,30)
                data.append((a,h,k,'','','','','','','','',0))
                continue
            z=v['NASA',k]
            data.append((a,h,k,MONTHS[k]['number'],MONTHS[k]['date_tt'],MAG[k],julian(FULLDAY[k]),
                         sign_name(in_cycle(FULLDAY[k])),round(z[0],5),round(max(z.values()),5),
                         round(max(z[q] for q in (-1,0,1)),5),int(k in EVENTS)))
        for clock,style,cut,mag in product(CLOCKS,WINDOWS,ALT,LIMITS):
            yes={h for h in (-6,*FIVE,30) if a+h in MONTHS and MAG[a+h]>=mag
                 and max(v[clock,a+h][pt] for pt in WINDOWS[style])>cut}
            checks.append((a,clock,style,cut,mag,len(set(FIVE)&yes),int(yes==set(FIVE)),
                           signature(set(FIVE)-yes),signature(yes-set(FIVE))))
        for head,g,shift in product((76,211),CORR,SHIFTS):
            hits=[named(a+j,head+j,g,shift) for j in FIVE]
            start=a-head
            positions.append((a,head,g,shift,start,int(start in EVENTS),int(start+23 in EVENTS),
                              sum(b<3 for n,b in hits),sum(n<3 and b<3 for n,b in hits),
                              sum(start+(287-head)+j in EVENTS for j in FIVE)))
    save('lunar_deep','first offset k nasa tt magnitude local name greatest highest inner visible',data)
    save('lunar_deep_checks','first clock sample altitude magnitude hits exact5 missing extras',checks)
    save('lunar_deep_positions','first position gmt shift origin at0 at23 name_hits both_names other_hits',positions)


def local_returns():
    data=[]
    lo,hi=min(r.MONTHS),max(r.MONTHS)
    for label in ('Copan',*tuple(s for s in SITES if s!='Copan'),'north','world'):
        v=measures()['lunar_'+label]
        for cut in LIMITS:
            u={k for k in v if MAG[k]>=cut}
            exact={k for k in u if k-6>=lo and k+30<hi and k-6 not in u and
                   k+30 not in u and all(k+j in u for j in FIVE)}
            for dt in (135,223,358,405,669):
                possible={k for k in exact if k+dt+30<hi}
                repeats={k for k in possible if k+dt in exact}
                data.append((label,cut,dt,len(possible),len(repeats),signature(repeats)))
    save('lunar_local_returns','site magnitude gap eligible repeated first_indices',data)


if __name__=='__main__':
    validation()
    deeper()
    local_returns()
    print('Checked all perfect phases beyond the selected ten and the 581/614 comparison.')

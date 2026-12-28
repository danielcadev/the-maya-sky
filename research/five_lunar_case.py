"""Two isolated runs at Copán, with a five-month jump between them."""
from collections import defaultdict
from itertools import product
from math import floor
from five_core import (FIXED, FULL, ROOT, YEARS, actual_runs, forms, issuers, measures,
                       names, ordinal, r, rows, save, sign_name, signature, text)
from lunar_transfer import SITES, MONTHS
from orders import delta
from role_copan import ALT, CLOCKS, WINDOWS, SRC, altitude, julian

CASE=-13868
FIVE=(0,6,12,18,24)
TEN=FIVE+tuple(29+h for h in FIVE)
LIMITS=(0,.01,.05,.10,.25,.50)
MAG={k:float(w['umbral_magnitude']) for k,w in MONTHS.items()}


def geometry():
    data=defaultdict(list)
    for w in rows('late_moon',SRC):
        k=int(w['k'])
        if CASE-6<=k<=CASE+59: data[k].append(w)
    series,tests,local=[],[],{}
    reference={k for k in MONTHS if CASE-6<=k<=CASE+59}
    assert set(data)==reference
    for site,pos in SITES.items():
        tracks=defaultdict(dict)
        for k,pts in sorted(data.items()):
            e=MONTHS[k]
            base=float(pts[2]['tdb_minus_ut'])
            s5=delta(e['date_tt'])
            for clock,dt in zip(CLOCKS,[float(e['delta_t']),s5,s5-300,s5+300,base]):
                vv=[altitude(q,dt-float(q['tdb_minus_ut']),pos) for q in pts]
                tracks[clock][k]=vv
                if clock!='NASA': continue
                day=floor(float(pts[2]['jd_tt'])-dt/86400+pos[1]/360+.5)
                if site=='Copan':local[k]=day
                series.append((site,k,k-CASE,e['number'],e['date_tt'],julian(day),
                               sign_name((day-584283+ordinal(4,'Ahau'))%260),
                               day-previous if k!=min(data) else '',MAG[k],pts[2]['umbral_minutes'],
                               *(round(v,5) for v in vv),int(max(vv)>0),int(k-CASE in TEN)))
                previous=day
        for clock,style,h,cut in product(CLOCKS,WINDOWS,ALT,LIMITS):
            visible={k for k,v in tracks[clock].items() if max(v[2+i] for i in WINDOWS[style])>h and MAG[k]>=cut}
            if (clock,style,h,cut)==('NASA','any',0,0):
                assert visible==reference&measures()['lunar_'+site]
            a={k-CASE for k in visible}
            packed=[int(set(g)<=a and g[0]-6 not in a and g[-1]+6 not in a) for g in (TEN[:5],TEN[5:])]
            tests.append((site,clock,style,h,cut,len(a&set(TEN)),*packed,int(all(packed)),
                          signature(set(TEN)-a),signature(a-set(TEN))))
    save('lunar_ten','site k month nasa tt local day_name days umbral_magnitude minutes '
         'start early greatest late end above included',series)
    save('lunar_ten_checks','site rotation sample horizon magnitude matched first5 second5 both missing extras',tests)
    return local


def reading(local):
    marked=names('edited')
    checks,shrunk,aligned=[],[],[]
    for rule in FIXED:
        n=int(rule)
        for label,lst in {**forms(),'all69':FULL}.items():
            phases={i:issuers(i,0,rule,'retain',lst) for i in range(n)}
            for gap in (0,14,15,16):
                for gmt in (584283,584285,584286):
                    scores=[]
                    for t in range(n):
                        src=[phases[(t+j)%n] for j in TEN]
                        hits=sum(bool(s) for s in src)
                        matched=sum(any((local[CASE+j]-gmt+ordinal(4,'Ahau')-marked[m]-gap)%260<3
                                        for m in s) for j,s in zip(TEN,src))
                        bounds=[k for k in (-6,30,23,59) if phases[(t+k)%n]]
                        involves=[j for j,s in zip(TEN,src) if 23 in s]
                        scores.append((t,hits,matched,len(bounds),int(bool(involves))))
                        if gmt==584283 and not gap and (hits==10 or t in [(CASE-r.STARTS[y])%n for y in YEARS]):
                            aligned.append((label,rule,t,hits,matched,text(bounds),text(involves),
                                            text('+'.join(map(str,s)) or '-' for s in src),
                                            text(y for y in YEARS if (CASE-r.STARTS[y])%n==t)))
                    best=max(w[1] for w in scores)
                    peaks=[w for w in scores if w[1]==best]
                    checks.append((label,rule,gmt,gap,n,best,len(peaks),max(x[2] for x in scores),
                                   sum(x[1]==10 for x in scores),sum(x[1]==10 and x[3]==0 for x in scores),
                                   sum(x[1]==10 and x[4] for x in scores),sum(x[2]==10 for x in scores)))
                    for y in YEARS:
                        t,hits,agree,flanks,by23=scores[(CASE-r.STARTS[y])%n]
                        shrunk.append((label,rule,gmt,gap,y,t,hits,agree,flanks,by23))
    save('lunar_ten_models','list rule gmt shift phases best_months at_best best_names '
         'all_months bounded_both all_with23 all_names',checks)
    save('lunar_ten_phases','list rule residue hits name_hits flanks offsets23 issuers anchor',aligned)
    save('lunar_ten_fixed','list rule gmt shift backcast residue hits name_hits extras uses23',shrunk)


def sensitivity():
    counts,report=[],[]
    lo,hi=min(r.MONTHS),max(r.MONTHS)-1
    for label in ('world',*SITES,'north'):
        z=measures()['lunar_'+label]
        for cut in LIMITS:
            select={k for k in z if MAG[k]>=cut}
            runs=[g for g in actual_runs(select,lo,hi) if len(g)==5]
            starts={g[0] for g in runs}
            same={k for k in starts if k+135 in starts}
            both={k for k in starts if k+29 in starts}
            counts.append((label,cut,len(select),len(starts),len(both),len(same),
                           sum(k-53 in select for k in same),int(CASE in both)))
            if label!='Copan': continue
            for g in runs:
                report.append((cut,g[0],g[-1],MONTHS[g[0]]['date_tt'],MONTHS[g[-1]]['date_tt'],
                               min(MAG[k] for k in g),int(g[0] in both),int(g[0] in same),
                               int(g[0]-6 in z),int(g[-1]+6 in z)))
    save('lunar_ten_thresholds','site magnitude events exact5 next29 next135 with23 case878',counts)
    save('lunar_five_examples','cut k_begin k_final date_begin date_final weakest '
         'before29 before135 preceding_before_cut following_before_cut', report)


if __name__=='__main__':
    reading(geometry())
    sensitivity()
    print('Tested the two Copán chains, all 1,350 visibility settings, phases and name shifts.')

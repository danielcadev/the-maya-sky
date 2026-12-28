"""Audit Iwaniszewski's printed 6n+5 groups independently of the solar scores."""
from collections import Counter, defaultdict
from itertools import combinations

from copan_transfer import FIRST, LO, LAST, FIXED
from prepare_restarts import jdn
from role_copan import MOON, BASE, SRC, calculate, julian
from role_design import runs
from role_evidence import DATA, OUT, SELECT, C, MONTH, NODE, r, sky, save, text

FORMS = ('base55', 'band5', 'band6', 'all69')
TABLE8 = {17:5,23:5,29:3,35:16,41:43,47:23,53:22,59:13,65:6,71:2,88:1}


def group(m):
    # The nearest mean number of half eclipse years fixes n6+n5.
    # Thus f = 6*(n6+n5) - m. This is a modern grouping check.
    n=(2*m*MONTH+NODE)//(2*NODE)
    return 6*n-m


def table7(hits,days):
    active=hits[BASE]
    printed=sky.rows('table7',SRC)
    gaps, records, pairs, endpoints=[],[],[],{}
    m=0
    for i,w in enumerate(printed):
        gap, total, sixes, fives = (int(w[k]) for k in ('interval','total','sixes','fives'))
        m+=gap
        assert m == 6*sixes+5*fives and group(m) == fives
        v=w['printed_date'].replace('.','')
        stamp='0'+v[4:]+'-'+v[2:4]+'-'+v[:2]
        k=FIRST+m
        same = [q for q in MOON if abs(jdn(MOON[q]['date_tt'])-jdn(stamp))<=1]
        assert same==[k], (w,k,same)
        local=days['NASA'][k]
        records.append((i+1,w['page'],w['side'],w['row'],stamp,gap,total,m-total,m,sixes,fives,k,
                        MOON[k]['date_tt'],julian(local),local-jdn(stamp),int(k in active),
                        int(k>=LO),int(m in C)))
        if i>0:
            endpoints[fives]=m
        if i>1:
            gaps.append((fives,gap))
            if gap==23:
                a=k-gap
                pairs.append((fives,m-gap,m,previous_gap,previous_stamp,stamp,
                              jdn(stamp)-jdn(previous_stamp),local-days['NASA'][a],
                              MOON[a]['type'],MOON[k]['type'],MOON[a]['umbral_magnitude'],
                              MOON[k]['umbral_magnitude'],int(a in active and k in active),
                              sum({a,k}<=s for s in hits.values())))
        previous_stamp,previous_gap=stamp,gap
    assert len(printed)==140 and m==6197 and len(endpoints)==139
    assert set(range(140))-endpoints.keys()=={82}
    freq=Counter(gap for _,gap in gaps)
    assert sum(freq.values())==138 and sum(gap*n for gap,n in freq.items())+6==6197
    save('endpoints_audit','n page side row printed_date interval printed_total correction months sixes fives '
         'k tt local_maximum local_minus_printed in_primary after600 is_connector_at_301',records)
    save('endpoints_intervals','gap table7 table8 difference',
         ((n,freq[n],TABLE8[n],freq[n]-TABLE8[n]) for n in sorted(freq.keys()|TABLE8.keys())))
    save('endpoints_23','fives first_lag second_lag prior_gap first_printed second_printed printed_days '
         'local_days first_type second_type first_magnitude second_magnitude both_in_primary settings_both',pairs)
    return gaps,endpoints


def screen(hits,days,points):
    sample=defaultdict(list)
    for row in sky.rows('copan_table6',OUT):
        m=int(row['lag'])
        sample[group(m)].append(m)
    save('endpoints_early','fives table6_lags table7_lag first last',
         ((n,text(v),points[n],int(points[n]==min(v)),int(points[n]==max(v)))
          for n,v in sorted(sample.items())))
    inventory,marks,counts=[],[],[]
    for key,events in sorted(hits.items()):
        groups=defaultdict(list)
        for k in sorted(events):
            groups[group(k-FIRST)].append(k-FIRST)
        if key==BASE:
            for n in sorted(groups.keys()|points.keys()):
                s=groups.get(n,[])
                q=points.get(n)
                inventory.append((n,text(s),q if q is not None else '',int(q in s),
                                  int(q==min(s)) if s else '',int(q==max(s)) if s else '',
                                  int(q in s and len(s)==1)))
        for which,func in (('first',min),('last',max)):
            selected={n:func(v) for n,v in groups.items()}
            correct=sum(selected.get(n)==m for n,m in points.items())
            both=[(m,selected[n+1]) for n,m in selected.items() if selected.get(n+1)==m+23]
            same_days=sum(days[key[0]][b+FIRST]-days[key[0]][a+FIRST]==679 for a,b in both)
            marks.append((*key,which,len(groups),len(points),sum(m in groups.get(n,[]) for n,m in points.items()),
                          correct,len(both),same_days,text(a for a,b in both)))
        # Include all complete 88-month links. The middle event need not be a group endpoint.
        pairs=sorted(k for k in events if k+88 in events)
        for m in (23,65):
            ok=[k for k in pairs if k+m in events]
            length=679 if m==23 else 1919
            interval=[(days[key[0]][k+m]-days[key[0]][k],days[key[0]][k+88]-days[key[0]][k+m])
                      for k in ok]
            counts.append((*key,m,88-m,len(pairs),len(ok),sum(x==length for x,y in interval),
                           sum(x+y==2599 for x,y in interval),
                           sum((x,y)==((679,1920) if m==23 else (1920,679)) for x,y in interval),
                           int(FIRST in ok),int(-14989 in ok)))
    save('endpoints_grouped','fives qualifying_months table7_month included first last sole',inventory)
    save('endpoints_choice','rotation samples horizon choice groups endpoints qualified matched gaps23 '
         'exact679 first_lags',marks)
    save('endpoints_split88','rotation samples horizon first_gap second_gap pairs with_middle first_exact '
         'outer2599 days679_and1920 from_301 from_788',counts)


def rotations(seq):
    return {tuple(seq[i:]+seq[:i]) for i in range(len(seq))}


def sequences(gaps):
    # A double five-month step crosses a missing group. Never split it by fitting an event.
    clean={n:gap for n,gap in gaps if gap!=88}
    windows={length:[tuple(clean[i+j] for j in range(length)) for i in sorted(clean)
                     if all(i+j in clean for j in range(length))] for length in (1,3,9)}
    report,parts=[],[]
    for name in FORMS:
        layout=list(runs(SELECT[name]))
        assert len(layout)==9
        for i,kind in [(0,'first'),(-1,'last')]:
            points=[run[i] for run in layout]
            seq=[(m-prev)%405 for prev,m in zip(points[-1:]+points[:-1],points)]
            assert sum(seq)==405
            for length,observed in windows.items():
                patterns={t[:length] for t in rotations(seq)}
                freq=Counter(observed)
                for p in sorted(patterns):
                    parts.append((name,kind,length,text(p),freq[p]))
                report.append((name,kind,text(points),text(seq),length,len(patterns),len(observed),
                               sum(w in patterns for w in observed),sum(freq[p]>0 for p in patterns),
                               sum(sum(w)==405 for w in observed) if length==9 else ''))
    save('endpoints_patterns','selection side representatives cyclic_gaps length distinct_patterns windows '
         'matched_windows patterns_found sums405',report)
    save('endpoints_motifs','selection side length gaps occurrences',parts)


def predictions(points,active):
    whole={FIRST+m for m in points.values() if FIRST+m>=LO}
    before=[FIRST+m for m in points.values() if FIRST+m+405<LO]
    anchors=[FIRST]+before
    assert len(whole)==56 and whole<=active
    outcomes,totals,details=[],[],[]
    for tag in FORMS:
        for a in anchors:
            scores=[]
            for rule in FIXED:
                step=int(rule)
                allowed={(a+m)%step for m in SELECT[tag]}
                alerts={k for k in range(LO,LAST+1) if k%step in allowed}
                present=alerts & whole
                scores.append(len(present))
                outcomes.append((tag,a,a-FIRST,rule,len(whole),len(present),len(alerts),
                                 len(whole-present),text(sorted(whole-present))))
                if a in (FIRST,before[0]):
                    for k in sorted(whole):
                        source=[m for m in sorted(SELECT['all69']) if (k-a-m)%step==0]
                        details.append((tag,a,rule,k,int(k in alerts),text(source),
                                        text(m for m in source if m in SELECT[tag])))
            if a==FIRST:
                hist=[]
            else:
                hist.append(scores)
        for i,j in combinations(range(3),2):
            totals.append((tag,FIXED[i],FIXED[j],len(hist),sum(w[i]>w[j] for w in hist),
                           sum(w[i]==w[j] for w in hist),sum(w[i]<w[j] for w in hist),
                           sum(w[i]==56 for w in hist),sum(w[j]==56 for w in hist)))
    save('endpoints_forecasts','selection origin lag model endpoints hits warnings missed missed_k',outcomes)
    save('endpoints_compare','selection a b origins more tied fewer perfect_a perfect_b',totals)
    save('endpoints_sources','selection origin model k hit possible active',details)


def chains(active):
    sequence=sky.rows('lunar',DATA)
    targets={'solar_world':set(r.ECLIPSES),'lunar_world':{int(w['k']) for w in sequence},
             'umbral_world':{int(w['k']) for w in sequence if w['type'][0] in 'PT'},
             'umbral_copan':active}
    out=[]
    for key,pool in targets.items():
        lo,hi=(FIRST,LAST) if key=='umbral_copan' else (min(r.MONTHS),max(r.MONTHS))
        sizes=Counter()
        for k in sorted(pool):
            if k-6 in pool or k-6<lo:
                continue
            end=k
            while end+6 in pool:
                end+=6
            if end+6<=hi:
                sizes[(end-k)//6+1]+=1
        for size,n in sorted(sizes.items()):
            out.append((key,lo,hi,size,n,sum(sizes.values())))
    save('endpoints_runs','sample lo hi length runs complete',out)


def run():
    hits,days,_=calculate()
    gaps,points=table7(hits,days)
    screen(hits,days,points)
    sequences(gaps)
    predictions(points,hits[BASE])
    chains(hits[BASE])
    print('Checked 140 printed rows, 138 group intervals and 56 later endpoints.')


if __name__=='__main__':
    run()

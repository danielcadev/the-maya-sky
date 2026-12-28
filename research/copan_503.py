"""Post-selection checks for the two overlapping Table 7 windows."""
from collections import Counter, defaultdict
from itertools import combinations

from calendar_evidence import maya_date, ordinal, sign_name
from copan_endpoints import FORMS
from copan_transfer import FIRST, LO, LAST, FIXED
from role_bands import names, phases, windows
from role_copan import BASE, MOON, calculate, julian
from role_design import runs
from role_evidence import BOUND, C, DAY, FULL, NODE, OUT, SELECT, save, sky, text

A=FIRST+2500
GROUPS=list(runs(FULL))
HEADS={f:{q[0] for q in runs(SELECT[f])} for f in FORMS}
TAILS={f:{q[-1] for q in runs(SELECT[f])} for f in FORMS}


def paper(active):
    endpoints={int(w['fives']):int(w['months']) for w in sky.rows('endpoints_audit',OUT)}
    candidates=[]
    for tag in FORMS:
        for side,ends in (('first',HEADS[tag]),('last',TAILS[tag])):
            for j in range(131):
                if not all(n in endpoints for n in range(j,j+10)):
                    continue
                sequence=[endpoints[n] for n in range(j,j+10)]
                if sequence[-1]-sequence[0]!=405:
                    continue
                for m in sorted(ends):
                    origin=sequence[0]-m
                    mapped=[(x-origin-1)%405+1 for x in sequence]
                    if not set(mapped)<=ends:
                        continue
                    a=FIRST+origin
                    local={k-a for k in active if 0<k-a<=405}
                    candidates.append((tag,side,j,j+9,origin,a,int(a in active),int(a+405 in active),
                                       text(sequence),text(mapped),len(local),len(local-SELECT[tag])))
    save('case503_windows','selection side from_group to_group lag origin origin_local next_local '
         'printed_lags cyclic_positions local_events missing',candidates)
    matches=[r[5] for r in candidates if r[0]!='all69']
    assert matches==[A,A]


def count_shapes(sizes, visible=None, side=0):
    # Count choices without enumerating the full Cartesian product.
    if visible is not None and not visible<=FULL:
        return 0
    ways=Counter({0:1})
    for group in GROUPS:
        options=Counter()
        for n in sizes:
            for start in range(len(group)+1-n):
                chosen=group[start:start+n]
                if visible is not None:
                    if chosen[side] not in visible or not (visible & set(group))<=set(chosen):
                        continue
                options[n]+=1
        more=Counter()
        for n,freq in options.items():
            for total,prior in ways.items():
                more[total+n]+=prior*freq
        ways=more
    return ways[55]


def control(active):
    # Only rows with no local eclipse outside the 69 can pass the joint test.
    layouts=[]
    for start,group in windows(phases('raw',NODE),2*BOUND):
        if len(group)<55:
            continue
        for subset in combinations(sorted(group-{start}),54):
            s=set(subset)|{start}
            size=[len(s.intersection(g)) for g in GROUPS]
            if 5<=min(size) and max(size)<=7 and len(list(runs(s)))==9:
                layouts.append(s)
    assert len(layouts)==158
    pools={name:[SELECT[name]] for name in FORMS}
    pools['raw_5to7']=layouts
    pools['restored']=[SELECT[name] for name in FORMS[:3]]
    choices={label:[(s,{g[0] for g in runs(s)},{g[-1] for g in runs(s)}) for s in sets]
             for label,sets in pools.items()}
    size={(6,7):'regular',(5,6,7):'flexible'}
    total={label:count_shapes(allowed) for allowed,label in size.items()}
    assert total['regular']==6960
    total.update({label:len(z) for label,z in pools.items()})
    entries=[]
    counts=defaultdict(Counter)
    for a in range(FIRST,LAST-405+1):
        obs={k-a for k in active if 0<k-a<=405}
        if not obs<=FULL:
            continue
        for side,index in [('first',0),('last',-1)]:
            scores={label:count_shapes(allowed,obs,index) for allowed,label in size.items()}
            for label,tests in choices.items():
                scores[label]=sum(obs<=s and (head if index==0 else tail)<=obs for s,head,tail in tests)
            for label,n in scores.items():
                if not n:
                    continue
                entries.append((side,label,a,a-FIRST,int(a in active),len(obs),n,total[label],
                                int(23 in obs),text(sorted(obs&set(C)))))
                for pool in ('all','lunar') if a in active else ('all',):
                    sums=counts[side,label,pool]
                    sums['assignments']+=n
                    sums['origins']+=1
                    sums['at23']+=23 in obs
                    sums['at503']+=n*(a==A)
    summary=[]
    for side in ('first','last'):
        for label,n in total.items():
            for pool in ('all','lunar'):
                den=sum(pool=='all' or k in active for k in range(FIRST,LAST-405+1))
                s=counts[side,label,pool]
                summary.append((side,label,n,pool,den,s['origins'],s['assignments'],s['at23'],s['at503']))
    save('case503_matches','side reading k lag origin_local events solutions layouts at23 connectors',entries)
    save('case503_control','side reading layouts pool origins matched_origins assignments origins_with23 '
         'layouts_at503',summary)


def sensitivity(hits):
    out=[]
    for key,events in sorted(hits.items()):
        # Cache each window as the membership of 69 positions and the outside count.
        obs={k:{q-k for q in events if 0<q-k<=405} for k in sorted(events|{A}) if k+405<=LAST}
        for name in FORMS:
            w=SELECT[name]
            for side,ends in (('first',HEADS[name]),('last',TAILS[name])):
                complete={k for k,v in obs.items() if k in events and v<=w}
                represented={k for k,v in obs.items() if k in events and ends<=v}
                both=complete & represented
                out.append((*key,name,side,len(obs.keys()&events),len(complete),len(represented),len(both),
                            text(sorted(k-FIRST for k in both)),int(A in events),len(obs[A]),
                            len(obs[A]-w),len(ends-obs[A]),int(A in both)))
    save('case503_settings','rotation samples horizon selection side eligible covered heads_or_tails both '
         'lags at503_eligible at503_events at503_missed at503_absent_ends at503_both',out)


def dates(hits,days,tracks):
    active=hits[BASE]
    local=days['NASA']
    pub={int(w['k']) for w in sky.rows('endpoints_audit',OUT)}
    names_edited=names('edited')
    report,spans=[],[]
    for k in range(A,A+482):
        if k not in MOON:
            continue
        m=k-A
        slot=(m-1)%405+1
        dt=local[k]-local[A]
        expected=DAY.get(slot)
        reported=names_edited.get(slot)
        series=sign_name(reported) if reported is not None else ''
        report.append((k,m,slot,MOON[k]['date_tt'],julian(local[k]),dt,expected if 0<m<=405 else '',
                       dt-expected if 0<m<=405 and expected else '',MOON[k]['umbral_magnitude'],
                       round(tracks['NASA',k][0],4),int(k in active),sum(k in v for v in hits.values()),
                       int(k in pub),int(slot in HEADS['band5']),*(int(slot in SELECT[t]) for t in FORMS[:3]),
                       series,*(maya_date(local[k],c)[1] for c in (584286,584285,584283))))
    save('case503_dates','k lag slot tt local_maximum days figure1 error magnitude altitude local settings '
         'in_table7 band5_head base55 band5 band6 edited_label at584286 at584285 at584283',report)
    for name in FORMS:
        for scope,selected in [('all',SELECT[name]),('first',HEADS[name])]:
            for clock in ('NASA','S5','S5-300','S5+300','JPL'):
                dates=days[clock]
                visible=hits[clock,'any',0]
                keep=sorted(m for m in selected if A+m in visible)
                errors=[dates[A+m]-dates[A]-DAY[m] for m in keep]
                exact=[]
                for gmt in (584286,584285,584283):
                    exact.append(sum((dates[A+m]-gmt+ordinal(4,'Ahau')-names_edited[m])%260<3 for m in keep))
                # A common integer shift with a three-day series is possible iff the span is <=2.
                shifts=list(range(max(errors)-2,min(errors)+1))
                spans.append((name,scope,clock,int(A in visible),len(keep),min(errors),max(errors),
                              errors.count(0),sum(abs(n)<=1 for n in errors),text(shifts),*exact))
    save('case503_days','selection scope rotation base_local local min_error max_error exact within1 '
         'common_three_day_starts names584286 names584285 names584283',spans)


def transfer(active):
    pub={int(r['k']) for r in sky.rows('endpoints_audit',OUT) if r['after600']=='1'}
    solar={int(r['k']) for r in sky.rows('copan_solar',OUT) if r['rotation']=='NASA' and r['horizon']=='0'}
    out=[]
    for t,goal in [('lunar',active),('solar',solar),('endpoints',pub)]:
        late={k for k in goal if LO<=k<=LAST}
        for tag in FORMS:
            for j in FIXED:
                alerts={base+m for base in range(A,LAST,int(j)) for m in SELECT[tag] if LO<=base+m<=LAST}
                n=len(alerts & late)
                out.append((t,tag,j,len(late),n,len(alerts),len(late)-n,round(n*100/len(alerts),5)))
    save('case503_transfer','target selection model events hits warnings missed hits_per100',out)


def run():
    h,d,t=calculate()
    paper(h[BASE])
    control(h[BASE])
    sensitivity(h)
    dates(h,d,t)
    transfer(h[BASE])
    print('Audited overlapping Table 7 windows, group choices and later transfer from June 503.')


if __name__=='__main__':
    run()

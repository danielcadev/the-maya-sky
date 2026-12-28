"""What could an additional dated warning resolve? No calendar or sky refitting."""
from collections import defaultdict
from itertools import combinations,product

import restarts as r
from calendar_evidence import G,GMTS,SLOTS,ordinal,read_raw,maya_date,sign_name,FIG,NAMES
from phase_evidence import POLICIES, text, residue_map, boundary, K1048, K790
from independent_sky import NORTH, rows, save

ALL=frozenset(range(1,6))


def compatible_patterns(drop):
    """Independent check using bitsets of matching dates, no cost function."""
    mask=(1<<260)-1
    paths={():mask}
    for i,w in enumerate(G,1):
        c,s=read_raw(w)
        allowed=mask if i in drop else sum(1<<t for t in range(260) if
               (c is None or t%13+1==c) and (s is None or t%20==s))
        layer={}
        for prefix,valid in paths.items():
            for gap,block in ((5,range(145,151)),(6,range(174,181))):
                bits=0
                for d in block:
                    bits|=(valid<<d)|(valid>>(260-d))
                bits&=allowed
                if bits:
                    layer[prefix+(gap,)]=bits
        paths=layer
        if not paths:
            break
    return set(paths)


def sign_checks():
    # A violation at an adjacent pair requires disregarding at least one of its endpoints.
    impossible=[]
    for index,(p,q) in enumerate(zip(G,G[1:]),1):
        a,b=read_raw(p)
        c,d=read_raw(q)
        if None in (a,b,c,d):
            continue
        step=(ordinal(c,NAMES[d])-ordinal(a,NAMES[b]))%260
        if not (145<=step<=150 or 174<=step<=180):
            impossible.append((index,index+1))
    assert impossible==[(10,11),(11,12)]
    sets=[]
    for n in (0,1,2):
        for drop in combinations(range(1,70),n):
            if any(not set(pair)&set(drop) for pair in impossible):
                continue
            paths=compatible_patterns(drop)
            valid={u for u in paths if sum(u)==405}
            sets.append((drop,paths,valid))
    out=[]
    for drop,paths,valid in sets:
        for q in sorted(valid):
            months=tuple(sum(q[:i]) for i in range(1,70))
            out.append((len(drop),text(drop),len(paths),len(valid),text(i+1 for i,g in enumerate(q) if g==5),
                        text(sorted(set(months)-set(SLOTS))),text(sorted(set(SLOTS)-set(months))),
                        int(18 in months),int(153 in months),int(288 in months),int(223 in months)))
    save('day_erasures','ignored columns any_total_patterns patterns_405 short_gaps added absent has18 has153 has288 has223',out)
    assert sum(len(valid) for drop,_,valid in sets if len(drop)==1)==1
    assert out[0][1]=='11' and not out[0][5]
    print('Fully specified local conflicts',impossible,'one ignored cell',out[0],flush=True)
    print('Distinct patterns at up to two ignored cells',len(set().union(*(s for _,_,s in sets))))


def sig(values):
    return text(sorted(values)) or 'none'


def identify(allowed,variable):
    """All outcomes from any subset of positive dated warnings in allowed."""
    possibilities={ALL:()}
    for d in sorted(allowed):
        vote=set(variable[d])
        for earlier,prior in list(possibilities.items()):
            new=earlier&vote
            if new not in possibilities or len(prior)+1<len(possibilities[new]):
                possibilities[new]=prior+(d,)
    return possibilities


def coverage():
    checks=rows('bessel_phase')
    assert not any(w['status']=='unresolved' for w in checks)
    selections=defaultdict(set)
    for w in checks:
        if w['status']=='yes':
            zone='north' if w['site'] in NORTH else w['site']
            selections[zone,w['criterion']].add(int(w['k']))
    catalog=rows('phase_catalog')
    summary,opportunities,single=[],[],[]
    for p in POLICIES:
        var=residue_map(FIG,p)
        for anchor in r.STARTS:
            pool=[w for w in catalog if w['anchor']==str(anchor) and w['policy']==p]
            for region,criterion in [('all','warnings')]+list(product(('north','rectangle','band'),('0.0','0.25','0.5','linear'))):
                events=[w for w in pool if region=='all' or int(w['k']) in selections[region,criterion]]
                obs={int(w['offset']) for w in events}
                represented={boundary(var[x]) for x in obs}
                possible=identify(obs,var)
                unique=[next(iter(q)) for q in possible if len(q)==1]
                codes=defaultdict(list)
                for j in range(1,6):
                    codes[tuple(sorted(d for d in obs if j in var[d]))].append(j)
                assert len(codes)==1+len(represented)
                summary.append((p,anchor,region,criterion,len(events),text(sorted(obs)),text(sorted(represented)),
                                len(codes),' / '.join(text(q) for q in codes.values()),sig(unique),
                                text(w['eclipse_tt']for w in events) if region!='all' else ''))
                for j in range(1,6):
                    evidence=possible.get(frozenset({j}))
                    single.append((p,anchor,region,criterion,j,int(evidence is not None),text(evidence or ())))
                if p=='retain' and region in ('north','rectangle'):
                    for d in sorted(var):
                        a=[w for w in events if int(w['offset'])==d]
                        opportunities.append((anchor,region,criterion,d,boundary(var[d]),text(var[d]),
                                              sum(int(w['offset'])==d for w in pool),len(a),
                                              text(w['eclipse_tt']for w in a)))
    save('information','policy anchor region criterion possible_months residues boundaries signatures equivalent_phases singleton_possible dates',summary)
    save('positive_witnesses','policy anchor region criterion phase identifiable minimum_example_offsets',single)
    save('eight','anchor region criterion offset boundary phases occurrences possible_events dates',opportunities)


def calibrate():
    # Calendar consistency test separate from the within-table day-error experiment.
    data=rows('picture_starts')
    out=[]
    for w in data:
        if not int(w['complete']):
            continue
        j=int(w['jdn'])
        initial=w['origin']=='base'
        allow={ordinal(13,'Muluc')+v for v in range(-2,2)} if initial else {ordinal(6,'Muluc')+v for v in range(3)}
        for gmt in GMTS:
            name=maya_date(j,gmt)[1]
            d=ordinal(*name.split())
            diff=min(((d-k+130)%260-130 for k in allow),key=abs)
            out.append((w['origin'],w['date_tt'],w['k'],j,gmt,name,diff,int(diff==0),w['additional_matches']))
    save('picture_calendar','origin date_tt k local_jdn gmt day nearest_signed_days compatible later_matches',out)
    placed=[]
    for y,a in r.STARTS.items():
        j=r.jdn(r.ECLIPSES[a])
        for gmt in GMTS:
            for shift in (-1,0,1):
                epoch=j+shift
                d=ordinal(*maya_date(epoch,gmt)[1].split())
                days=(d-ordinal(13,'Muluc')+130)%260-130
                # Stela LC 9.17.19.13.16 has an independently transmitted Calendar Round.
                count=9*144000+17*7200+19*360+13*20+16
                error=r.jdn(r.ECLIPSES[K790])+shift-(gmt+count)
                placed.append((y,gmt,shift,sign_name(d),days,int(-2<=days<=1),error,int(error==0)))
    save('anchor_calendar','anchor gmt common_day_shift tzolkin from_13_Muluc within_candidate_band stela_day_error stela_exact',placed)


def conditional_cases():
    cases=rows('assignments')
    out=[]
    for y,p in product(r.STARTS,POLICIES):
        for name in ('figure','all','as_listed','other_completion'):
            for ks in ((K790,),(K1048,),(K790,K1048),(K790,K1048,-12259),(K790,K1048,-13369)):
                records=[w for w in cases if w['anchor']==str(y) and w['policy']==p and int(w['k']) in ks]
                assert len(records)==len(r.RULES)*len(ks)
                survivors=[rule for rule in r.RULES if all(w[name]=='1' for w in records if w['rule']==rule)]
                out.append((y,p,name,text(r.ECLIPSES[k] for k in ks),len(survivors),text(survivors)))
    save('joint_cases','anchor policy mask required_dates surviving_rules rule_ids',out)


if __name__=='__main__':
    sign_checks()
    coverage()
    calibrate()
    conditional_cases()

"""Station readings, the eight residue classes and dated tests."""
from collections import defaultdict
from itertools import accumulate, product
from functools import lru_cache
from calendar_evidence import FIG, FULL, G, SLOTS, GMTS, ordinal, maya_date, sign_name
from independent_sky import DATA, NORTH, GRID, SCENARIOS, HORIZONS, RULES, rows, save
import restarts as r

PERIODS=('0356-1042','1043-1148','1149-1150','1151-1500','0356-1500')
FAMILIES=rows('families',DATA)
PRINTED=[tuple(map(int,w['listed_months'].split())) for w in FAMILIES]
MIX=tuple(r.MIX)
POLICIES=('retain','replace','through18')
GRACE={'retain':405,'through18':18,'replace':0}
K1048=-11766
K790=-14959


def text(items):
    return ' '.join(map(str,items))


def origins(rule):
    gaps=r.RULES[rule]
    return zip(accumulate(gaps,initial=0),gaps)


def forecast(rule,mask,policy):
    n=sum(r.RULES[rule])
    return {(b+m)%n for b,gap in origins(rule) for m in mask if m<=gap+GRACE[policy]}


def active(k,anchor,rule):
    n=sum(r.RULES[rule])
    out=[]
    for base,gap in origins(rule):
        m=(k-anchor-base-1)%n+1
        while m<=405:
            out.append((m,gap))
            m+=n
    return sorted(out)


def residue_map(mask,policy):
    sets=[forecast(rule,mask,policy) for rule in MIX]
    return {m:tuple(i+1 for i,s in enumerate(sets) if m in s)
            for m in sorted(set.union(*sets)-set.intersection(*sets))}


def active_label(k,anchor,rule,policy):
    return text(f"{m}{r.STATIONS.get(m,(0,0,'-'))[2]}" for m,gap in active(k,anchor,rule)
                if m<=gap+GRACE[policy])


def reference_masks():
    printed=set.union(*map(set,PRINTED))
    assert len(printed)==52
    models={'figure':FIG, 'as_listed':printed, 'all':FULL}
    fam=[]
    possibilities=[]
    for i,(w,seq) in enumerate(zip(FAMILIES,PRINTED),1):
        assert all((v-u)%405==88 for u,v in zip(seq,seq[1:]))
        assert len(seq)+1==int(w['stated_count'])
        left,right=(seq[0]-89)%405+1,(seq[-1]+87)%405+1
        choices=[m for m in (left,right) if m in FULL]
        possibilities.append(choices)
        fam.append((i,w['stated_count'],len(seq),left,right,int(left in FULL),int(right in FULL),
                    text(sorted(set((left,right))&FIG))))
    assert FIG-printed=={106,241,376}
    save('family_audit','family stated listed before after before_in_69 after_in_69 fig1_addition',fam)
    for additions in product(*possibilities):
        full=printed|set(additions)
        if full!=FIG:
            models['other_completion']=full
    # Diagnostic changes to gap placement. I/C labels are attached to columns.
    for flags in product((0,1),repeat=3):
        if not any(flags):
            continue
        moves={m for m,s in zip((17,152,287),flags) if s}
        models['shift_'+'_'.join(map(str,sorted(moves)))]=FULL-moves|{m+1 for m in moves}
    alt=[(int(w['column']),int(w['optimal_months'])) for w in rows('admissible_columns')
         if w['evidence']=='lower']
    assert len(alt)==69
    models['lower_only']={m for col,m in alt}
    models['lower_I_columns']={m for col,m in alt if SLOTS[col-1] in FIG}
    return models


def station_variation():
    models=reference_masks()
    summary=[]
    for name,mask in models.items():
        for policy in POLICIES:
            f=[forecast(rule,mask,policy) for rule in MIX]
            variable=residue_map(mask,policy)
            for y,a in r.STARTS.items():
                ok=[rule for rule,s in zip(MIX,f) if (K1048-a)%1655 in s]
                summary.append((name,len(mask),policy,y,int(223 in mask),int(358 in mask),int(405 in mask),
                                text(sorted(mask-FIG)),text(sorted(FIG-mask)),len(set.intersection(*f)),
                                len(variable),text(variable),text(ok)))
    save('station_variants','reading months policy anchor has223 has358 has405 additions omissions common varying residues phases_1048',summary)
    profiles=[]
    for k in (K790,-14554,-13369,-13198,-12435,-12259,-11937,-11772,K1048,-11097):
        for y,a in r.STARTS.items():
            for rule in r.RULES:
                for policy in POLICIES:
                    w=active(k,a,rule)
                    used=[m for m,gap in w if m<=gap+GRACE[policy]]
                    status=[int(bool(set(used)&models[n])) for n in ('figure','all','as_listed','other_completion')]
                    profiles.append((r.ECLIPSES[k],k,y,k-a,rule,policy,active_label(k,a,rule,policy),
                                     int(any(m==g for m,g in w)),*status))
    save('assignments','date k anchor distance rule policy active_months is_restart figure all as_listed other_completion',profiles)


def sources():
    return {col:{int(w['k']) for w in rows('source_delta',r.OUT) if w[col]=='1'} for col in ('fig2','fig9')}


@lru_cache(maxsize=1)
def targets():
    out=defaultdict(set)
    for w in rows('sky'):
        k=int(w['k'])
        region='north' if w['site'] in NORTH else 'grid' if w['site'] in GRID else w['site']
        for criterion in RULES:
            if w[criterion]=='1':
                out[(region,w['curve'],int(w['horizon']),criterion)].add(k)
    return out


def period_for(k):
    return next(label for label in PERIODS[:-1] if label[:4]<=r.MONTHS[k][:4]<=label[-4:])


def boundary(phases):
    points=[j for j in range(1,5) if (j in phases)!=((j+1) in phases)]
    assert len(points)==1
    return points[0]


def phase_tests():
    targets_by=targets()
    ref=sources()
    sky=rows('sky')
    high=defaultdict(list)
    for w in sky:
        if w['site'] in NORTH and w['curve']=='S5' and w['horizon']=='3':
            high[int(w['k'])].append(w)
    phases,events,bounds=[],[],[]
    trackset={int(w['k']) for w in rows('lunations',DATA) if 'phase' in w['reason'].split()}
    seen=set()
    checked={int(w['k']) for w in rows('lunations',DATA)}
    for policy in POLICIES:
        var=residue_map(FIG,policy)
        f=[forecast(rule,FIG,policy) for rule in MIX]
        for y,a in r.STARTS.items():
            monthly={k:v for k,d in r.MONTHS.items() if '0356'<=d[:4]<='1500' and (v:=var.get((k-a)%1655))}
            assert monthly.keys()<=checked
            if policy!='through18':
                assert monthly.keys()<=trackset
            seen.update(monthly)
            for k,v in sorted(monthly.items()):
                best=max(high[k],key=lambda w:float(w['area']),default={})
                checks=[sum(k in targets_by['north',c,h,rule] for c in SCENARIOS for h in HORIZONS) for rule in RULES]
                assert all(x<=18 for x in checks)
                events.append((policy,y,period_for(k),k,(k-a)%1655,boundary(v),text(v),r.MONTHS[k],r.ECLIPSES.get(k,''),
                               int(k in ref['fig2']),int(k in ref['fig9']),best.get('site',''),best.get('area',''),
                               best.get('altitude',''),best.get('minutes',''),*checks,
                               *(active_label(k,a,rule,policy) for rule in MIX)))
            for period in PERIODS:
                lo,hi=r.window(period)
                masks=[{k for k in range(lo,hi+1) if (k-a)%1655 in mask} for mask in f]
                eligible={k for k in monthly if lo<=k<=hi}
                assert eligible==set.union(*masks)-set.intersection(*masks)
                conditions=[(key,s) for key,s in targets_by.items() if key[0] in ('north','grid','USAC','PocoUinic')]
                conditions+=[(('catalog','NA','NA','global'),set(r.ECLIPSES)),
                             (('study','NA','NA','fig2'),ref['fig2']),(('study','NA','NA','fig9'),ref['fig9'])]
                for (region,curve,h,criterion),s in sorted(conditions):
                    T={k for k in s if lo<=k<=hi and k!=a}
                    variable=T&eligible
                    captures=[frozenset(m&T) for m in masks]
                    misses=T-set.union(*masks)
                    observed=sorted({boundary(monthly[k]) for k in variable})
                    survivors=[i for i,captured in enumerate(captures,1) if variable<=captured]
                    possible=[] if misses else survivors
                    assert len(set(captures))==len(observed)+1
                    phases.append((period,policy,y,region,curve,h,criterion,len(T),len(eligible),len(variable),
                                   text(observed),len(set(captures)),len(misses),text(survivors),text(possible),
                                   *(len(c) for c in captures),text(sorted(variable)),text(sorted(misses))))
                    if region in ('north','grid','USAC','study') and curve in ('NA','S5') and h in ('NA',3) and period==PERIODS[-1]:
                        for j in range(1,5):
                            first,second=captures[j-1:j+1]
                            bounds.append((policy,y,region,criterion,j,len(first-second),len(second-first),
                                           text(r.ECLIPSES[k] for k in sorted(first-second)),
                                           text(r.ECLIPSES[k] for k in sorted(second-first))))
    assert trackset<=seen and len(trackset)==335
    save('phase_catalog','policy anchor period k offset boundary phases new_moon_ut eclipse_tt fig2 fig9 best_site_s5_3 area altitude minutes '+' '.join('runs_'+c for c in RULES)+' '+' '.join(MIX),events)
    save('phase_scores','period policy anchor region curve horizon criterion targets variable_months variable_events boundaries capture_sets common_misses covers_variable covers_all '+' '.join(MIX)+' variable_k missed_by_all_k',phases)
    save('phase_pairs','policy anchor region criterion boundary earlier_only later_only earlier_dates later_dates',bounds)
    print('Phase tests',len(seen),'distinct months',len(events),'memberships',len(phases),'scores')


def calendar_dates():
    dates=[]
    tests=[]
    anchor_day=ordinal(13,'Muluc')
    stela_day=ordinal(5,'Cib')
    for k in sorted(set(r.STARTS.values())|{K790,K1048,-11772,-12435,-11097,-12259,-11937,-14554}):
        dt=r.ECLIPSES[k]
        j=r.jdn(dt)
        for gmt in GMTS:
            lcount,sign,haab=maya_date(j,gmt)
            d=ordinal(*sign.split())
            stela_relative=(stela_day+j-r.jdn(r.ECLIPSES[K790]))%260
            dates.append((k,dt,j,gmt,lcount,sign,haab,sign_name(stela_relative),
                          (d-anchor_day+130)%260-130,(d-(anchor_day-1)+130)%260-130))
        for col in (3,11):
            w=G[col-1]
            m=SLOTS[col-1]
            raw=ordinal(w['coefficient_raw'],w['sign_raw'])
            edited=ordinal(w['coefficient_edited'],w['sign_edited'])
            for gmt in GMTS:
                d=ordinal(*maya_date(j,gmt)[1].split())
                for label,first in (('raw',raw),('edited',edited)):
                    error=min(((d-first-v+130)%260-130 for v in range(3)),key=abs)
                    tests.append((k,dt,gmt,sign_name(d),col,m,label,' / '.join(sign_name(first+v) for v in range(3)),error))
    save('calendar_dates','k date_tt jdn gmt long_count tzolkin haab from_790 days_from_13_Muluc days_from_12_Lamat',dates)
    save('calendar_triplets','k date_tt gmt tzolkin column month reading triplet nearest_signed_days',tests)


if __name__=='__main__':
    station_variation()
    calendar_dates()
    phase_tests()

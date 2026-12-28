"""Locate the extra day, the missing endpoints and the dependence on the clock."""
from collections import Counter
from itertools import product, pairwise
from five_core import (COL, DAY, FIG, FIXED, FULL, GRACE, NODE, RULES, SCALE, SLOTS, WIDTH, YEARS,
                       forecast, forms, issuers, names, r, save, sign_name, signature, text)
from five_calendar import G, calendars, phase
from five_layouts import OPTIONS
from role_design import pairs_at_17, split
from phase_evidence import PRINTED, K1048, K790


def titles():
    calendar = calendars()
    rec = []
    for i,(m,w) in enumerate(zip(SLOTS,G)):
        last = SLOTS[i-1] if i else 0
        d = calendar['labels']
        u = calendar['guthe']
        rec.append((m,COL[m],w['page'],w['upper_raw'],u[m],w['lower_raw'],
                    u[m]-u[last],w['coefficient_raw']+' '+w['sign_raw'],
                    sign_name(names('edited')[m]),d[m],d[m]-d[last],d[m]-u[m],
                    DAY[m],int(m in names('raw'))))
    save('clocks','month column page upper_raw upper_edit lower_raw upper_step first_raw '
         'first_edit lifted_day lifted_step lifted_minus_upper fig1 known_raw',rec)
    printed = set.union(*map(set,PRINTED))
    controls = []
    for tag,s in forms().items():
        for name,d in calendar.items():
            v = phase(d,NODE)
            spread = max(v[m] for m in s)-min(v[m] for m in s)
            pair = pairs_at_17(d,s)
            links = {m for m in s if (m-1+88)%405+1 in s}
            controls.append((tag,name,spread/SCALE,int(spread<=WIDTH),len(split(s)),pair[502],pair[503],
                             len(links),len(s-links),signature(printed-s),signature(s-printed),
                             signature(m for m in s if (m+6-1)%405+1 not in s)))
    save('structures','list clock spread fits split_triples pairs502 pairs503 links88 chains88 '
         'prose_missing beyond_prose endpoints',controls)


def selections(v):
    # Every qualifying list has an earliest point among its adjusted columns.
    seen = set()
    for start in sorted(set(v.values())):
        pool = {m for m in SLOTS if 0<=v[m]-start<=WIDTH}
        if len(pool)<55:
            continue
        options = [[g for g in groups if set(g)<=pool] for groups in OPTIONS]
        for pick in product(*options):
            if sum(map(len,pick))!=55:
                continue
            s = frozenset(m for run in pick for m in run)
            if s in seen:
                continue
            seen.add(s)
            yield s,pick


def sliding():
    ref = calendars()['guthe']
    records,lists = [], []
    lookup = {frozenset(s):tag for tag,s in forms().items()}
    for cut in range(1,len(SLOTS)+2):
        # Cut 70 means no change.
        d = {0:0, **{m:ref[m]+int(COL[m]>=cut) for m in SLOTS}}
        allowed = all(d[b]-d[a] in ((147,148) if b-a==5 else (177,178)) for a,b in pairwise(d))
        v = phase(d,NODE)
        steps = [(m,d[m]-ref[m]) for m in SLOTS if d[m]!=ref[m]]
        result = Counter()
        for s,groups in selections(v):
            known = lookup.get(s,'other')
            five = [g[0] for g in groups if len(g)==5]
            gaps = [(b[0]-a[-1])%405 for a,b in zip(groups,groups[1:]+groups[:1])]
            regular = int(set(gaps)<={11,17})
            lists.append((cut,int(allowed),known,int(23 in s),text(five),text(gaps),regular,
                          signature(s-FIG),signature(FIG-s)))
            result.update(['all',known])
            if 23 in s:
                result.update(['with23'])
                if regular:
                    result.update(['gaps'])
                if len(five)<2:
                    result.update(['fewer'])
        records.append((cut,steps[0][0] if steps else '',d[405],int(allowed),
                        abs(v[23]-v[106])/SCALE,abs(v[23]-v[194])/SCALE,abs(v[23]-v[241])/SCALE,
                        *(result[x] for x in ['all','with23','gaps','fewer',*forms(),'other'])))
    save('sliding_day','first_changed_column month terminal standard_intervals spread106 spread194 '
         'spread241 total with23 with23_and_regular_gaps with23_under_two_fives '
         'base55 band5 band6 upper3 other',records)
    save('sliding_lists','first_changed_column standard_intervals list includes23 five_starts '
         'gaps regular_gaps added removed',lists)


def diagnostics():
    mixed, histories, chains, spans = [],[],[],[]
    baseline = [forecast(q,FIG,'retain') for q in r.MIX]
    eight = set.union(*baseline)-set.intersection(*baseline)
    assert len(eight)==8
    targets = [(K790,'PocoUinic'),(K1048,'September'),(r.LOOKUP['1194-04-22'],'April'),
               (r.LOOKUP['1494-03-07'],'March')]
    for tag,s in forms().items():
        for policy in GRACE:
            groups = [forecast(q,s,policy) for q in r.MIX]
            common = set.intersection(*groups)
            variable = set.union(*groups)-common
            mixed.append((tag,policy,len(common),len(variable),len(eight&variable),
                          signature(eight-variable),signature(variable-eight),signature(variable)))
            for year in (931,*YEARS):
                origin = K1048-1450 if year==931 else r.STARTS[year]
                for rule in RULES:
                    for k,code in targets:
                        if year==931 and k!=K1048:
                            continue
                        m = issuers(k,origin,rule,policy,s)
                        histories.append((tag,year,rule,policy,code,r.ECLIPSES[k],k,k-origin,
                                          (k-origin)%sum(r.RULES[rule]),int(k<origin),int(bool(m)),text(m)))
        for l in range(5):
            for h in range(7):
                m = 1450-358*l-223*h
                if m in FULL:
                    chains.append((tag,l,h,m,int(m in s),DAY[m]))
        for group in (76,211):
            for q,policy in product(RULES,GRACE):
                origins = [0]
                for step in r.RULES[q][:-1]:
                    origins.append(origins[-1]+step)
                period = sum(r.RULES[q])
                active = forecast(q,s,policy)
                for n,origin in enumerate(origins):
                    core = origin+group
                    assert all((core+i*6)%period in active for i in range(5))
                    a,b = core,core+24
                    while (a-6)%period in active:
                        a-=6
                    while (b+6)%period in active:
                        b+=6
                    spans.append((tag,q,policy,n+1,r.RULES[q][n],group,a-origin,b-origin,
                                  (b-a)//6+1,int(b-a==24),text(issuers(core-6,0,q,policy,s)),
                                  text(issuers(core+30,0,q,policy,s))))
    save('phase_change','list retention common variable old_eight_kept dropped new all_variable',mixed)
    save('history','list anchor rule retention event julian k elapsed residue backcast covered issuers',histories)
    save('paths_931','list steps358 steps223 month selected day',chains)
    save('run_boundaries','list rule retention passage step proposed_start actual_start actual_end '
         'run_length exact5 prior_issuers following_issuers',spans)


if __name__=='__main__':
    titles()
    sliding()
    diagnostics()
    print('All 70 clock edits, 931 paths, early projections and restart boundaries checked.')

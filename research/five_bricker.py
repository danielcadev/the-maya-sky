"""A five-event proposal spanning 23 lunations and a six-month cadence spanning 24."""
from collections import Counter, defaultdict
from datetime import date
from functools import lru_cache
from itertools import accumulate, pairwise, product
from five_core import (BASE, COL, DATA, FIG, FIXED, FULL, GRACE, NODE, RULES, SCALE, SLOTS, YEARS,
                       forecast, forms, issued, measures, names, ordinal, r, rows, save, scores,
                       sign_name, signature, sky, text)
from five_madrid import GMTS, NAMES, PAGE, in_cycle, maya_date, jdn, site_table
from five_calendar import calendars
from role_evidence import G

FIVE = rows('madrid_five',DATA)
B = tuple(int(x['assigned_page']) for x in FIVE)
LABELS = tuple(ordinal(w['number'],NAMES[int(w['sign_1_imix'])-1]) for w in FIVE)
ROW = tuple(int(w['reported_row']) for w in FIVE)
HOPS = (6,6,5,6)
OFFSETS = tuple(accumulate(HOPS,initial=0))
ORIGIN = -13298
CONTROL = (6,6,6,6)
FOUR = (*GMTS,584284)


@lru_cache(None)
def sources():
    d = rows('new_moons',DATA.parent/'restarts')
    tables = defaultdict(dict)
    for w in d:
        k = int(w['k'])
        if k not in r.ECLIPSES:
            continue
        minute = int(w['ut'][:2])*60+int(w['ut'][3:])
        tables['catalog'][k] = jdn(r.ECLIPSES[k])
        tables['ut'][k] = jdn(w['date'])
        for site,(_,lon) in sky.NORTH.items():
            tables[site][k] = jdn(w['date'])+int((minute+lon*4)//1440)
    return tables


def gregorian(day):
    return date.fromordinal(day-1721425).isoformat()


def row_index(day):
    # The missing trecena on 12b is assigned to the beginning of the next row.
    return ((day+13)//65)%4+1


def examine():
    report = []
    for i,w in enumerate(FIVE):
        day = date.fromisoformat(w['gregorian_reported']).toordinal()+1721425
        k = ORIGIN+OFFSETS[i]
        a,v = sources()['catalog'][k],sources()['Uxmal'][k]
        n = in_cycle(day)
        assert LABELS[i]==n and row_index(n)==ROW[i] and v==day
        calc = maya_date(day,584283)
        assert calc[2]==str(int(w['haab_number'])+1)+' '+w['haab_month']
        report.append((i+1,k,r.ECLIPSES[k],gregorian(a),gregorian(v),v-a,sign_name(n),
                       w['haab_number']+' '+w['haab_month'],calc[2],row_index(n),n%65,B[i],PAGE[n%65],
                       PAGE[n%65//13*13],v-prior if i else '',HOPS[i-1] if i else '',
                       int(k in measures()['solar_north']),int(k in measures()['solar_area25'])))
        prior = v
    save('bricker_dates','order k catalog_julian catalog_gregorian uxmal_gregorian day_change name '
         'haab_reported haab_project row offset65 assignment page trecena_page days months north area25',report)


def rules(days):
    pages = tuple(PAGE[x%65] for x in days)
    starts = tuple(PAGE[x%65//13*13] for x in days)
    exact = pages==B
    all_t = starts==B
    either = all(z in (p,s) for z,p,s in zip(B,pages,starts))
    ordered = starts[0]==B[0] and pages[1:]==B[1:]
    rows_ok = tuple(map(row_index,days))==ROW
    return exact,all_t,either,ordered,ordered and rows_ok,days==LABELS


def chronological():
    catalog = sorted(k for k,d in r.ECLIPSES.items() if 301<=int(d[:4])<=1500)
    counts, examples, baseline = Counter(), [], Counter()
    for i in range(len(catalog)-4):
        ks = catalog[i:i+5]
        hops = tuple(b-a for a,b in pairwise(ks))
        key = text(hops)
        loc = [k in site_table() for k in ks]
        baseline[key,sum(loc)]+=1
        if hops!=CONTROL and sorted(hops)!=[5,6,6,6]:
            continue
        for clock in sources():
            dates = [sources()[clock][k] for k in ks]
            for gmt in FOUR:
                vals = tuple(in_cycle(u,gmt) for u in dates)
                checks = rules(vals)
                head = clock,gmt,key
                for j,x in enumerate((1,dates[-1]-dates[0]==679,*checks,not any(loc),all(loc),
                                      checks[4] and dates[-1]-dates[0]==679,
                                      checks[4] and not any(loc),
                                      checks[5] and not any(loc))):
                    counts[head,j]+=int(x)
                if checks[4] or checks[5] or ks[0]==ORIGIN:
                    examples.append((*head,ks[0],r.ECLIPSES[ks[0]],r.ECLIPSES[ks[-1]],
                                     text(dates[j+1]-dates[j] for j in range(4)),
                                     text(vals),text(row_index(t) for t in vals),sum(loc),*map(int,checks)))
    fields = 'pages trecenas either ordered rows_and_ordered names'
    save('bricker_windows','hops locally_visible windows',((*key,n) for key,n in sorted(baseline.items())))
    save('bricker_scans','clock correlation hops windows span679 '+fields+' none_visible all_visible '
         'ordered_rows_span679 ordered_rows_none names_none',
         ((*key,*(counts[key,j] for j in range(13))) for key in sorted({k for k,j in counts})))
    save('bricker_cases','clock correlation hops k1 date1 date5 steps ordinals row_order visible '+fields,examples)
    rotations=[]
    for gaps in ((177,178,147,177),(177,177,148,177),(178,177,177,177)):
        for delta in (0,1,2):
            cols = Counter()
            for first in range(260):
                xx = list(accumulate(gaps,initial=first))
                # Count a phase once if any of its independent day choices work.
                c = [False]*6
                for offset in product(range(delta+1),repeat=5):
                    ans = rules(tuple((x+t)%260 for x,t in zip(xx,offset)))
                    c = [old or new for old,new in zip(c,ans)]
                    if c[4] and delta==0:
                        assert all(0<=x%260<260 for x in xx)
                cols.update(j for j,z in enumerate(c) if z)
            rotations.append((text(gaps),delta+1,260,*(cols[j] for j in range(6))))
    save('bricker_rotations','days day_choices starts '+fields,rotations)


def dresden():
    templates,stream,forecasts = [],[],[]
    slots = (0,)+SLOTS
    # The first window uses the proposed base, avoiding an artificial day jump at 405.
    for j in range(len(slots)-4):
        seg = slots[j:j+5]
        if tuple(m-seg[0] for m in seg)!=OFFSETS:
            continue
        t = {m or 405 for m in seg}
        raw = [int(G[COL[m]-1]['lower_raw']) for m in seg[1:]]
        for clock,d in calendars().items():
            increments = [d[b]-d[a] for a,b in pairwise(seg)]
            observed = [0]+list(accumulate(increments))
            v = [s*SCALE-i*NODE for i,s in enumerate(observed)]
            start = names('edited')[seg[0]] if seg[0] else BASE
            vals = tuple((start+x)%260 for x in observed)
            templates.append((clock,text(seg),seg[-1],text(raw),text(increments),sum(increments),
                              (max(v)-min(v))/SCALE,text(vals),sum(x==y for x,y in zip(vals,LABELS)),
                              *(len(t&s) for s in forms().values())))
    assert len(templates)==27
    save('bricker_dresden','clock months last lower days span minimum_width labels name_matches '
         'base55 band5 band6 upper3',templates)
    for tag,s in {**forms(),'all69':FULL,**{label+'_opening':t|{405,6,12,17,23}
                                             for label,t in forms().items()}}.items():
        for policy,rule in product(GRACE,RULES):
            a = forecast(rule,s,policy)
            p = sum(r.RULES[rule])
            for signal,pattern in [('mixed23',OFFSETS),('equal24',(0,6,12,18,24))]:
                z = [u for u in sorted(a) if all((u+n)%p in a for n in pattern)]
                exact = [u for u in z if all((u+n)%p not in a for n in range(pattern[-1])
                                              if n not in pattern)]
                unextended = [u for u in exact if all((u+n)%p not in a
                              for n in (-6,-5,pattern[-1]+5,pattern[-1]+6))]
                stream.append((tag,rule,policy,signal,p,len(z),len(exact),len(unextended),
                               signature(z),*(sum((ORIGIN+h-r.STARTS[y])%p in a for h in OFFSETS)
                                              for y in YEARS)))
            if policy!='retain' or rule not in FIXED:
                continue
            lo,hi = r.window(r.MAIN)
            goals = {k for k in measures()['solar_north'] if lo<=k<=hi}
            for year in YEARS:
                alerts = issued(s,rule,policy,r.STARTS[year],lo,hi)
                base = forms().get(tag.split('_')[0],FIG)
                add = alerts-issued(base,rule,policy,r.STARTS[year],lo,hi)
                forecasts.append((tag,rule,year,len(s),*scores(alerts,goals),len(add),len(add&goals)))
    save('bricker_streams','list rule retention signal period all_five consecutive isolated phases '
         'backcast_mixed1083 backcast_mixed1116',stream)
    save('bricker_models','list rule anchor positions opportunities hits warnings misses unmatched '
         'hits_per100 added_warnings added_hits',forecasts)


if __name__=='__main__':
    examine()
    chronological()
    dresden()
    print('Compared the Madrid 23-month pattern with the distinct 24-month pattern.')

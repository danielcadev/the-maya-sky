"""Test the targets in Bricker, Bricker and Wulfing (1997), Tables 3–5."""
from bisect import bisect_left
from collections import Counter
from datetime import date
from itertools import accumulate, pairwise, product
from five_bricker import (B, FIVE, FOUR, HOPS, ORIGIN, CONTROL, OFFSETS, gregorian,
                          in_cycle, NAMES, ordinal, r, sign_name, sources, maya_date)
from five_core import ROOT, rows, save, text

INPUT = ROOT/'data/madrid1997'
TARGETS = rows('targets',INPUT)
SEASON = rows('almanacs',INPUT)
MANIK = ordinal(13,'Manik')
G = 584283
START = date(924,10,13).toordinal()+1721425
ECLIPSES = sorted(sources()['Uxmal'])
BANDS = ('0301-0899','0900-1500')
SIGNS = ('glyphs','row_intervals','pages')
TOLS = range(4)


def mayapan(n):
    # Fit the two explicit 1 Pop and 1 Yax examples in Table 5.
    a = (n+346)%365
    return a%20+1, a//20+1


def decode(w):
    a,b,c,d,e = map(int,w['lc_printed'].split('.'))
    return (((20*a+b)*20+c)*18+d)*20+e


def audit():
    out=[]
    for w in SEASON:
        d=date.fromisoformat(w['gregorian']).toordinal()+1721425
        n=d-G
        lc,tz,hab=maya_date(d,G)
        expected=ordinal(int(w['coefficient']),NAMES[int(w['sign_1_imix'])-1])
        h,m=mayapan(n)
        valid=int(w['lc_printed'].split('.')[3])<18
        out.append((w['id'],w['gregorian'],d-START,w['lc_printed'],int(valid),decode(w)-n,
                    lc,tz,int(in_cycle(d)==expected),hab,h,m,
                    int(h==int(w['haab_number']) and m==int(w['haab_month_1_pop']))))
    save('bbw_table5','id gregorian relative printed_lc canonical difference_days normalized_lc '
         'tzolkin sign_agrees classic_haab mayapan_day mayapan_month haab_agrees',out)
    assert in_cycle(START)==MANIK
    data=[]
    for i,(q,v) in enumerate(zip(TARGETS,FIVE,strict=True)):
        k=ORIGIN+OFFSETS[i]
        d=sources()['Uxmal'][k]
        old=target_location(q,3)
        new=target_location(q,4)
        assert d==START+new and gregorian(d)==v['gregorian_reported']
        assert in_cycle(START+old)+1==int(q['table3_tzolkin'])
        assert B[i]==int(q['marker_page'])
        assert mayapan(d-G)==(int(v['haab_number']),
            'Pop Uo Zip Zotz Tzec Xul Yaxkin Mol Chen Yax Zac Ceh Mac Kankin Muan Pax Kayab Cumku Uayeb'.split().index(v['haab_month'])+1)
        assert (not i) or old-prior==int(q['table3_gap'])
        a,b=places(i)
        data.append((i+1,k,a,b,old,signed(old,a,b),sign_name((MANIK+old)%260),q['table3_gap'],
                     new,signed(new,a,b),sign_name(in_cycle(d)),gregorian(d),q['table4_gap'],
                     new-preceding if i else '',new-old))
        prior,preceding=old,new
    save('bbw_targets','order k target_min target_max hypothetical distance3 hypothetical_name '
         'gap3 actual distance4 actual_name gregorian gap4_printed gap4_computed shift_days',data)


def target_location(w,t):
    start=(int(w['pass'])-1)*260+(int(w['row'])-1)*65
    page=int(w['table'+str(t)+'_page'])
    if page==12:
        mod=int(w['table3_tzolkin'])-1 if t==3 else in_cycle(
            date.fromisoformat(FIVE[int(w['event'])-1]['gregorian_reported']).toordinal()+1721425)
        value=(mod-MANIK-start)%260
        assert 1<=value<=13
        return start+value
    return start+13+{13:0,14:8,16:27,17:37}[page]+int(w['table'+str(t)+'_col'])


def places(i):
    w=TARGETS[i]
    start=(int(w['pass'])-1)*260+(int(w['row'])-1)*65
    if w['marker_page']=='12':
        return start+1,start+13
    first=start+13+{13:0,17:37}[int(w['marker_page'])]
    return first+int(w['marker_col_min']),first+int(w['marker_col_max'])


def signed(x,a,b):
    return x-a if x<a else x-b if x>b else 0


GOALS=tuple(map(places,range(5)))
MARKS={d%65 for a,b in GOALS for d in range(a,b+1)}


def distance(d):
    return min(abs((d-m+32)%65-32) for m in MARKS)


DIST=tuple(distance(m) for m in range(65))


def assign(days):
    # Set day zero to the nearest 13 Manik to the first event minus 20.
    base=days[0]-20
    base-=(base+130)%260-130
    return base,tuple(signed(day-base,a,b) for day,(a,b) in zip(days,GOALS,strict=True))


def flanks():
    data=[]
    i=ECLIPSES.index(ORIGIN)
    for label,events in [('hypothetical',[target_location(w,3) for w in TARGETS]),
                         ('actual',[target_location(w,4) for w in TARGETS])]:
        for side in ('before','after'):
            first=side=='before'
            edge=events[0 if first else -1]
            for step in (147,148,177,178,'catalog'):
                if step=='catalog':
                    other=sources()['Uxmal'][ECLIPSES[i-1 if first else i+5]]-START
                else:
                    other=edge+(-step if first else step)
                data.append((label,side,step,other,other%65,DIST[other%65],abs(other-edge),
                             int(0<=other<780),sign_name((other+MANIK)%260)))
    save('bbw_flanks','series side extension offset within_row distance actual_gap '
         'in_three_passes name',data)


def rotational():
    tests=[('table3',tuple(int(w['table3_gap']) for w in TARGETS[1:])),
           ('table4_dates',tuple(b-a for a,b in pairwise([target_location(w,4) for w in TARGETS]))),
           ('table4_intervals',tuple(int(w['table4_gap']) for w in TARGETS[1:])),
           ('equal_709',(178,177,177,177))]
    summary,alignments=[],[]
    for w in rows('bricker_dresden'):
        if w['clock']!='labels':
            continue
        days=tuple(accumulate(map(int,w['days'].split()),initial=(int(w['labels'].split()[0])-MANIK)%260))
        b,dev=assign(days)
        diff=[DIST[d%65] for d in days]
        alignments.append((w['months'],w['days'],text(days),text(diff),max(diff),text(dev),max(map(abs,dev)),
                           *(sum(d<=tol for d in diff) for tol in TOLS)))
    save('bbw_dresden','months steps start_relative marker_distances max_distance '
         'row_errors max_row_error hits0 hits1 hits2 hits3',alignments)
    for name,gaps in tests:
        for tol in TOLS:
            counts=Counter()
            for shift in range(260):
                dates=list(accumulate(gaps,initial=shift))
                marks=[DIST[d%65]<=tol for d in dates]
                if not all(marks):
                    continue
                counts['all']+=1
                base,dev=assign(dates)
                if max(map(abs,dev))<=tol:
                    counts['exact']+=1
                for label,ext in [('long',(177,178)),('any',(147,148,177,178))]:
                    left=sum(DIST[(shift-t)%65]>tol for t in ext)
                    right=sum(DIST[(dates[-1]+t)%65]>tol for t in ext)
                    counts[label+'_some']+=int(bool(left and right))
                    counts[label+'_all']+=int(left==right==len(ext))
            summary.append((name,text(gaps),tol,260,*(counts[k] for k in ('all','exact','long_some','long_all',
                                                                   'any_some','any_all'))))
    save('bbw_rotations','model gaps tolerance phases locked_to_marks locked_to_rows '
         'some_long_flanks all_long_flanks some_flanks all_flanks',summary)


def season(d,gmt):
    pop=(-(d-gmt+346))%365
    # 17b cols 5–6 lie over elapsed 250–251 on row 4. T5 assigns col 7.
    half=pop+180
    return pop,half,66<=pop<=78,abs(signed(half,250,251))


def calendar():
    data=[]
    for gmt in FOUR:
        d=START+gmt-G
        for t in range(-900,900):
            origin=d+260*t
            if not 301<=int(gregorian(origin)[:4])<=1500: continue
            assert in_cycle(origin,gmt)==MANIK
            pop,half,ok,delta=season(origin,gmt)
            if not ok: continue
            data.append((gmt,gregorian(origin),pop,half,half-245,delta,gregorian(origin+pop),
                         gregorian(origin+half),int(delta==0),int(delta<=1)))
    save('bbw_seasons','gmt start pop_offset yax_offset column_if_17b gap_to_5_6 '
         'first_pop first_yax strict widened',data)

def windows():
    for i,k in enumerate(ECLIPSES[:-4]):
        k5=ECLIPSES[i:i+5]
        year=int(r.ECLIPSES[k][:4])
        if not (301<=year and int(r.ECLIPSES[k5[-1]][:4])<=1500): continue
        band=BANDS[year>=900]
        gaps=tuple(b-a for a,b in pairwise(k5))
        case='mixed' if gaps==HOPS else ('even' if gaps==CONTROL else 'other')
        yield band,case,tuple(k5)
        mixed=tuple(k+j for j in OFFSETS)
        if all(u in r.ECLIPSES for u in mixed) and int(r.ECLIPSES[mixed[-1]][:4])<=1500:
            yield band,'mixed_allow_extra',mixed


def scan():
    counts,details=[],[]
    by_year=list(windows())
    order=tuple(dict.fromkeys((band,label) for band,label,ks in by_year))
    for (clock,dates),gmt in product(sources().items(),FOUR):
        stats=Counter()
        all_days=[dates[k] for k in ECLIPSES]
        assert all(a<b for a,b in pairwise(all_days))
        for band,label,ks in by_year:
            days=[dates[k] for k in ks]
            since=(in_cycle(days[0],gmt)-MANIK)%260
            guess,dev=assign([d-days[0]+since for d in days])
            origin=days[0]-since+guess
            assert in_cycle(origin,gmt)==MANIK
            error=max(map(abs,dev))
            free=max(DIST[(d-origin)%65] for d in days)
            pop,half,ny,off=season(origin,gmt)
            window=bisect_left(all_days,origin+780)-bisect_left(all_days,origin)
            seasonal=ny and off<=1
            if error<=3 or (free<=3 and clock=='Uxmal' and gmt==G):
                details.append((clock,gmt,band,label,ks[0],gregorian(days[0]),gregorian(origin),
                                text(b-a for a,b in pairwise(days)),text(dev),error,free,pop,half,off,window,
                                int(seasonal),int(error<=2 and seasonal)))
            for tol in TOLS:
                stem=(clock,gmt,band,label,tol)
                stats[stem,0]+=1
                if free<=tol:
                    stats[stem,1]+=1
                if error<=tol:
                    assert free<=tol
                    stats[stem,2]+=1
                    stats[stem,3]+=int(ny)
                    stats[stem,4]+=int(ny and off==0)
                    stats[stem,5]+=int(seasonal)
                    stats[stem,6]+=int(seasonal and window==5)
                    stats[stem,7]+=int(ks[0]==ORIGIN)
        for (band,label),tol in product(order,TOLS):
            stem=(clock,gmt,band,label,tol)
            counts.append((*stem,*(stats[stem,j] for j in range(8))))
    save('bbw_scan','clock gmt first_year pattern tolerance windows any_rows assigned '
         'with_new_year strict_both wide_both wide_only_five contains_924',counts)
    save('bbw_cases','clock gmt first_year pattern k1 first start gaps errors max_error '
         'any_rows_distance first_pop first_yax distance_yax eclipses_in_three_passes '
         'seasonal_wide within_two_and_seasonal',details)


def extra_calendar():
    cases=[]
    for gmt in FOUR:
        for w in rows('bbw_seasons'):
            if int(w['gmt'])!=gmt or not int(w['widened']): continue
            d=date.fromisoformat(w['start']).toordinal()+1721425
            for clock,dates in sources().items():
                ks=[k for k,v in dates.items() if d<=v<d+780]
                days=[dates[k]-d for k in ks]
                assert days==sorted(days)
                near=[min(abs(signed(q,a,b)) for q in days) for a,b in GOALS]
                hits=[sum(x<=tol for x in near) for tol in TOLS]
                # The five target sets are disjoint even with three days on each side.
                cases.append((clock,gmt,w['start'],len(ks),text(ks),text(days),text(near),*hits))
    save('bbw_calendar','clock gmt start events indices days nearest hits0 hits1 hits2 hits3',cases)


if __name__=='__main__':
    audit()
    flanks()
    rotational()
    calendar()
    scan()
    extra_calendar()
    print('Audited the three printed 1997 tables and repeated the test from calendar dates.')

"""Conditional transfer from the last Madrid date to a fresh table in 926."""
from collections import defaultdict
from itertools import product
from math import floor

from five_bricker import OFFSETS, ORIGIN, gregorian
from five_core import (BASE, COL, DAY, FIXED, FULL, GRACE, ROOT, forms, issued, measures, ordinal,
                       r, rows, save, scores, sign_name, signature, sky)
from five_lunar_dates import (ALT, CLOCKS, CORR, EVENTS, FIVE, FULLDAY, LIMITS, MAG, MONTHS,
                             NAMES, NEW, SITES, SRC, WINDOWS, altitude, delta, in_cycle, julian, named)
from five_schedules import PLACES, METRICS

A = ORIGIN+OFFSETS[-1]
G = 584283
BLOCKS = (76,211)
PHASES = (14,15,16)
KEYS = (0,23,29,158,293,405,*(v+h for v in BLOCKS for h in (-6,*FIVE,30)))
NINE = tuple(int(w['k']) for w in rows('gap_nine'))
END = {k+23 for k in NINE}
ALL = {k+h for k in NINE for h in OFFSETS}
assert len(ALL)==45 and A in END
TARGET = -11766


def civil(day):
    return julian(day) if day<2299161 else gregorian(day)


def isolated(a,v,s):
    return (a+v-6 not in s and a+v+30 not in s
            and all(a+v+j in s for j in FIVE))


def placement(a,v,g,shift):
    pairs = [named(a+v+j,v+j,g,shift) for j in FIVE]
    return (sum(x<3 for x,y in pairs),sum(y<3 for x,y in pairs),
            sum(max(x,y)<3 for x,y in pairs),sum(x==y<3 for x,y in pairs))


def screen():
    tests,origins,cases = [],[],[]
    exact = {int(w['k_begin']) for w in rows('lunar_five_examples') if w['cut']=='0'}
    assert len(exact)==31
    for v in BLOCKS:
        for first,g,shift in product(sorted(exact),CORR,PHASES):
            a = first-v
            if a not in NEW: continue
            assert isolated(a,v,EVENTS)
            x=sign_name(in_cycle(NEW[a],g))
            y=sign_name(in_cycle(NEW[a+23],g))
            cases.append((first,v,g,shift,a,civil(NEW[a]),x,y,int(a in r.ECLIPSES),
                          int(a in EVENTS),int(a+23 in EVENTS),int(a in ALL),int(a in END),
                          int(a+405<max(NEW)),*placement(a,v,g,shift)))
    for last in (1500,1900):
        lo,hi = r.window('0301-'+str(last))
        if last==1900: hi-=1
        pool = set(range(lo,hi-405+1))
        first,second = [{a for a in pool if isolated(a,v,EVENTS)} for v in BLOCKS]
        assert not first&second
        group = first|second
        solar = pool & r.ECLIPSES.keys()
        local = {a for a in pool if a in EVENTS and a+23 in EVENTS}
        for g in CORR:
            lamat = {a for a in pool if in_cycle(NEW[a],g)==ordinal(12,'Lamat')}
            manik = {a for a in pool if in_cycle(NEW[a+23],g)==ordinal(2,'Manik')}
            both = lamat & manik
            frames = {'all':pool,'solar':solar,'lamat':lamat,'lamat_manik':both,
                      'solar_lamat':solar&lamat,'solar_lamat_manik':solar&both,
                      'solar_lamat_manik_lunar':solar&both&local,
                      'nine_final':END,'all45':ALL}
            assert ALL<=solar and END<=ALL
            for shift in PHASES:
                same = {a:placement(a,76 if a in first else 211,g,shift) for a in group}
                for label,z in frames.items():
                    ok = z&group
                    fits = {a for a in ok if same[a][2]==5}
                    tests.append((last,g,shift,label,len(z),len(z&first),len(z&second),
                                  len(z&local),len(ok&local),len(fits),len(fits&local),
                                  sum(same[a][3]==5 for a in fits),signature(fits)))
            if last==1900:
                for a in sorted((solar&both)|ALL|group):
                    origins.append((g,a,civil(NEW[a]),int(a in solar),int(a in END),int(a in ALL),
                                    sign_name(in_cycle(NEW[a],g)),sign_name(in_cycle(NEW[a+23],g)),
                                    int(a in EVENTS),int(a+23 in EVENTS),MAG.get(a+23,''),
                                    int(a in first),int(a in second),int(a in both)))
    save('handoff_controls','through gmt shift filter origins first5 second5 umbral0_and23 '
         'either5_umbral0_and23 both_names names_umbral0_and23 same_row matching_origins',tests)
    save('handoff_origins','gmt origin civil global_solar in_last9 in_all45 day0 day23 lunar0 lunar23 '
         'magnitude23 first5 second5 both_central',origins)
    save('handoff_align','first station gmt shift origin civil day0 day23 global_solar lunar0 '
         'lunar23 in_all45 in_last9 full_followup new_names full_names both_names same_row',cases)


def pages():
    dates,checks,samples = [],[],[]
    for j in range(406):
        k=A+j
        x=NAMES.get(j,BASE if j==0 else None)
        u=(in_cycle(NEW[k],G)-x)%260+1 if x is not None else 0
        y=FULLDAY.get(k)
        t=(in_cycle(y,G)-15-x)%260+1 if y and x is not None else 0
        dates.append((j,k,COL.get(j,''),int(j in KEYS),DAY.get(j,''),sign_name(x) if x is not None else '',
                      *(int(j in s) for s in forms().values()),julian(NEW[k]),NEW[k]-NEW[A],
                      sign_name(in_cycle(NEW[k])),u if 1<=u<=3 else '',r.ECLIPSES.get(k,''),
                      int(k in measures()['solar_north']),MONTHS[k]['number'] if y else '',
                      julian(y) if y else '',y-FULLDAY[A] if y else '',y-NEW[k] if y else '',
                      sign_name(in_cycle(y)) if y else '',t if 1<=t<=3 else '',MAG.get(k,''),int(k in EVENTS)))
    save('handoff_days','month k column selected written_days first_name base55 band5 band6 upper3 '
         'conjunction elapsed_name_days name new_row solar_td solar_north lunar_id local_umbral_day '
         'elapsed_umbral_days since_new umbral_name shifted_row magnitude lunar_Copan',dates)
    data=defaultdict(list)
    for w in rows('late_moon',SRC):
        k=int(w['k'])
        if k-A in KEYS: data[k].append(w)
    assert set(data)=={A+j for j in KEYS if A+j in MONTHS}
    for site,pos in SITES.items():
        tracks=defaultdict(dict)
        for k,pts in sorted(data.items()):
            assert [int(p['point']) for p in pts]==[-2,-1,0,1,2]
            e=MONTHS[k]
            base=float(pts[2]['tdb_minus_ut'])
            s5=delta(e['date_tt'])
            for clock,dt in zip(CLOCKS,[float(e['delta_t']),s5,s5-300,s5+300,base]):
                vv=[altitude(q,dt-float(q['tdb_minus_ut']),pos) for q in pts]
                tracks[clock][k]=vv
                if clock!='NASA':continue
                d=floor(float(pts[2]['jd_tt'])-dt/86400+pos[1]/360+.5)
                if site=='Copan': assert d==FULLDAY[k]
                samples.append((site,k-A,k,e['number'],e['date_tt'],julian(d),sign_name(in_cycle(d,G)),
                                MAG[k],pts[2]['umbral_minutes'],*(round(v,5) for v in vv),int(max(vv)>0)))
        for clock,style,h,cut in product(CLOCKS,WINDOWS,ALT,LIMITS):
            s={k for k,v in tracks[clock].items() if max(v[2+i] for i in WINDOWS[style])>h and MAG[k]>=cut}
            if (clock,style,h,cut)==('NASA','any',0,0):
                assert s==set(data)&measures()['lunar_'+site]
            checks.append((site,clock,style,h,cut,int(A in s),int(A+23 in s),int(A+158 in s),int(A+293 in s),
                           *(int(isolated(A,v,s)) for v in BLOCKS),
                           *(sum(A+v+j in s for j in FIVE) for v in BLOCKS),signature({k-A for k in s})))
    save('handoff_samples','site month k nasa td local_julian day magnitude minutes '
         'start early greatest late end above',samples)
    save('handoff_checks','site rotation sample horizon magnitude at0 at23 at158 at293 '
         'first5 second5 count1 count2 selected_present',checks)

def forecasts():
    lo,hi=r.window(r.MAIN)
    goals={t:{k for k in measures()[t] if lo<=k<=hi} for t in PLACES}
    results,extra,choices,after=[],[],[],[]
    for v,s in forms().items():
        for rule,p in product(FIXED,GRACE):
            on=issued(s,rule,p,A,lo,hi)
            for t,goal in goals.items():
                results.append((r.MAIN,926,rule,p,v,len(s),t,*scores(on,goal)))
            diff=issued(s|{23},rule,p,A,lo,hi)-issued(s-{23},rule,p,A,lo,hi)
            extra.append((v,926,rule,p,int(23 in s),len(diff),len(diff&goals['solar_north']),
                          len(diff&goals['lunar_Copan']),len(diff&goals['solar_world']),signature(diff)))
            if p!='retain':continue
            for j in (0,405,810):
                left,right=A+j+1,A+j+405
                # No warnings from launches before month zero in the first block.
                active={A+b+m for b in range(0,j+405,int(rule)) for m in s if left<=A+b+m<=right}
                for t in ('solar_north','solar_world','lunar_Copan','lunar_world'):
                    z={k for k in measures()[t] if left<=k<=right}
                    after.append((j+1,j+405,v,rule,t,*scores(active,z)))
        for k,m in product(NINE,OFFSETS):
            a=k+m
            assert lo>a+405
            table={rule:scores(issued(s,rule,'retain',a,lo,hi),goals['solar_north']) for rule in FIXED}
            top=max(t[1] for t in table.values())
            rate=max(t[5] for t in table.values())
            for rule,t in table.items():
                choices.append((k,m,a,gregorian(NEW[a]),int(a in END),int(a==A),v,rule,*t,
                                int(t[1]==top),int(t[5]==rate),int(t[1]==top and t[5]==rate)))
    save('handoff_scores','period anchor rule retention list positions target '+METRICS,results)
    save('handoff_marginal','list anchor rule retention active23 changed_warnings hits_north '
         'hits_lunar_copan hits_world k_changed',extra)
    save('handoff_choices','start offset origin gregorian_copan final selected list rule '+METRICS+
         ' best_hits best_rate best_both',choices)
    save('handoff_followup','first_month last_month list rule target '+METRICS,after)


def september():
    paths=[]
    maps={'written':sorted(FULL),'lower':[int(w['optimal_months'])
          for w in sky.rows('admissible_columns') if w['evidence']=='lower']}
    for mapping,months in maps.items():
        relabel=dict(zip(months,sorted(FULL),strict=True))
        for delta0 in (-1,0,1,59):
            # Changing the month-zero convention or moving to the later 931 hypothesis.
            d=TARGET-A-delta0
            for a,b,c in product(range(d//223+1),range(d//358+1),range(d//405+1)):
                left=d-a*223-b*358-c*405
                if not 1<=left<=405:continue
                supports=all(n==0 or gap in months for gap,n in [(223,a),(358,b),(405,c)])
                source=relabel.get(left)
                paths.append((mapping,delta0,d,a,b,c,left,int(left in months),int(left-1 in months),
                              int(supports),source or '',*(int(source in s) for s in forms().values())))
    save('handoff_1048','mapping origin_shift elapsed n223 n358 n405 residual listed previous_listed '
         'all_launches_written corresponding_column_month base55 band5 band6 upper3',paths)


if __name__=='__main__':
    screen()
    pages()
    forecasts()
    september()
    print('Tested 926, 45 catalog choices, two Copán placements and the September 1048 constraint.')

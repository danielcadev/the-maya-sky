"""Conditional alignment of the Long Count, the lunar runs at Copán and the 761 solar eclipse."""
from collections import defaultdict
from itertools import product
from math import floor
from five_926 import isolated
from five_calendar import calendars,phase
from five_core import (COL,FIXED,FULL,GRACE,SCALE,TICKS,WIDTH,actual_runs,forms,
                       issued,measures,r,rows,save,scores,sign_name,signature,sky,text)
from five_lunar_dates import (ALT,CLOCKS,CORR,EVENTS,FIVE,FULLDAY,LIMITS,MAG,MONTHS,NAMES,NEW,
                              SITES,SRC,WINDOWS,altitude,delta,in_cycle,julian,named)
from five_schedules import PLACES,METRICS
from five_stelae import EPOCH,PHASE as A

BLOCKS=(76,211,299)
INTERIOR={q+h for q in (211,299) for h in FIVE}
ENDS={205,241,293,329}
SAMPLE={**forms(),'all69':FULL}


def lunar_check():
    raw=defaultdict(dict)
    for w in rows('moon',SRC):
        k=int(w['k'])
        if 0<=k-A<=405:raw[k][int(w['point'])]=w
    assert set(raw)=={k for k in MONTHS if 0<=k-A<=405}
    targets,geometry,screen=[],[],[]
    for site,pos in SITES.items():
        tracks=defaultdict(dict)
        for k,points in sorted(raw.items()):
            e=MONTHS[k]
            z=points[0]
            s5=delta(e['date_tt'])
            for clock,dt in zip(CLOCKS,[float(e['delta_t']),s5,s5-300,s5+300,float(z['tdb_minus_ut'])]):
                v={q:altitude(w,dt-float(w['tdb_minus_ut']),pos) for q,w in points.items()}
                tracks[clock][k]=v
                if clock!='NASA':continue
                d=floor(float(z['jd_tt'])-dt/86400+pos[1]/360+.5)
                if site=='Copan':assert d==FULLDAY[k]
                geometry.append((site,k-A,k,e['number'],e['date_tt'],julian(d),MAG[k],z['umbral_minutes'],
                                 *(round(v[j],5) for j in range(-2,3)),int(max(v.values())>0)))
        for clock,style,h,cut in product(CLOCKS,WINDOWS,ALT,LIMITS):
            active={k for k,v in tracks[clock].items() if max(v[j] for j in WINDOWS[style])>h and MAG[k]>=cut}
            if (clock,style,h,cut)==('NASA','any',0,0):
                assert active==set(raw)&measures()['lunar_'+site]
            if cut==0:
                opportunities={k-A for k in active if k>A}
                for tag,selected in SAMPLE.items():
                    screen.append((site,clock,style,h,tag,*scores(selected,opportunities),
                                   *(int(m in opportunities) for m in (59,106,194,241,329,376)),
                                   signature(opportunities-selected)))
            cases=[int(isolated(A,q,active)) for q in BLOCKS]
            targets.append((site,clock,style,h,cut,*cases,int(all(cases[1:])),int(all(cases[:2])),
                            *(sum(A+v+j in active for j in FIVE) for v in BLOCKS),signature({k-A for k in active})))
    save('epoch_sensitivity','site rotation sample horizon list '+METRICS+
         ' at59 at106 at194 at241 at329 at376 missed_months',screen)
    save('epoch_sky','site month k nasa td local_julian magnitude minutes start early greatest late end above',geometry)
    save('epoch_checks','site rotation sample horizon magnitude at76 at211 at299 pair88 pair135 '
         'hits76 hits211 hits299 present',targets)


def dates():
    check,local,chains=[],[],[]
    # Table 7 is a modern grouping. Rebuild its indices from raw gaps, without cumulative totals.
    iwa={}
    k=-21010
    for n,w in enumerate(rows('table7',SRC),1):
        k+=int(w['interval'])
        iwa[k]=n,w['printed_date']
    for j in range(406):
        k=A+j
        pair=iwa.get(k,('',''))
        y=FULLDAY.get(k)
        local.append((j,k,COL.get(j,''),int(j in INTERIOR),int(j in ENDS),*pair,julian(NEW[k]),
                      sign_name(in_cycle(NEW[k],584285)),sign_name(NAMES[j]) if j in NAMES else '',
                      r.ECLIPSES.get(k,''),int(k in measures()['solar_north']),julian(y) if y else '',
                      sign_name(in_cycle(y,584285)) if y else '',int(k in EVENTS),MAG.get(k,'')))
    for g,t in product(CORR,(0,14,15,16)):
        for q in BLOCKS:
            z=[named(A+q+h,q+h,g,t) for h in FIVE]
            check.append((q,g,t,julian(EPOCH+g),NEW[A]-EPOCH-g,sign_name(in_cycle(NEW[A],g)),
                          sign_name(in_cycle(NEW[A+23],g)),sum(u<3 for u,v in z),sum(v<3 for u,v in z),
                          sum(max(u,v)<3 for u,v in z),sum(u==v<3 for u,v in z),
                          text(u+1 if u<3 else '-' for u,v in z),text(v+1 if v<3 else '-' for u,v in z)))
    for cut in LIMITS:
        s={k for k in EVENTS if MAG[k]>=cut}
        exact={g[0] for g in actual_runs(s,min(NEW),max(NEW)-1) if len(g)==5}
        for gap in (29,88,135,223,358,405,669):
            ready={k for k in exact if k+gap+30<=max(NEW)-1}
            matches={k for k in ready if k+gap in exact}
            chains.append((cut,gap,len(exact),len(ready),len(matches),int(A+211 in matches),signature(matches)))
    save('epoch_months','month k column core88 edge88 table7_order table7_printed local_new '
         'name_gmt285 first_name solar_td north local_umbral umbral_gmt285 copan magnitude',local)
    save('epoch_dates','first gmt shift d52_date actual_minus_lc new_name month23 new full both '
         'same_row rows_new rows_full',check)
    save('epoch_pairs','cut gap fives eligible repeated starts211 k',chains)


def solar():
    key=A+65
    assert r.ECLIPSES[key]=='0761-02-09'
    # Store the same coordinate as in the lunar control for this process.
    sky.SITES['Copan']=SITES['Copan']
    data,verify=[],[]
    for k in (key,-11766):
        track=sky.tracks()[k]
        _,_,grid=sky.scan(track)
        for site,(curve,dt) in product(('Copan',*sky.NORTH),sky.clocks(k).items()):
            obs=sky.Observer(track,site,dt)
            contacts=sky.interval(obs,grid)
            e=sky.ELEMENTS[k]
            peer=dict(r.p.peaks(e,site,dt-e[5],5,sites=sky.SITES))
            for h in sky.HORIZONS:
                window=sky.limits(obs,contacts,h) if contacts else None
                values=['']*6
                if window:
                    a,p,b=window
                    disk=obs.disk(p)
                    values=[julian(floor(obs.local(p)+.5)),sky.time_text(obs.local(p)),
                            round(disk.altitude,5),round(disk.magnitude,7),round(disk.area,7),round(60*(b-a),4)]
                ref=peer.get(h)
                diff=(round(ref[0]-disk.magnitude,7),round(ref[1]-disk.area,7)) if ref and window else ('','')
                verify.append((k,site,curve,h,int(bool(window)),int(bool(ref)),
                               round(ref[0],7) if ref else '',round(ref[1],7) if ref else '',*diff))
                data.append((k,r.ECLIPSES[k],site,curve,round(dt,4),h,int(bool(window)),*values))
    save('epoch_solar_check','k site clock horizon jpl nasa bessel_mag bessel_area '
         'bessel_minus_jpl_mag bessel_minus_jpl_area',verify)
    save('epoch_solar','k catalog site clock delta_t horizon above julian mean_time altitude '
         'magnitude area minutes',data)


def intervals():
    opts,members=[],[]
    for (label,d),step,width in product(calendars().items(),TICKS,(2200000,2300000,WIDTH,2455000,2555000)):
        v=phase(d,step)
        # Probe all possible intersections, including exact endpoints, on a doubled scale.
        edges=sorted({z*2+sgn*width for z in v.values() for sgn in (-1,1)})
        centers=set(edges)|{(x+y)//2 for x,y in zip(edges,edges[1:])}
        sets={frozenset(j for j,z in v.items() if abs(2*z-c)<=width) for c in centers}
        for need in (0,1):
            target=INTERIOR|({23} if need else set())
            within={s for s in sets if target<=s}
            exact={s for s in within if not s&ENDS}
            upper=max((len(s-ENDS) for s in within),default=0)
            opts.append((label,step/SCALE,width/SCALE,need,len(within),len(exact),upper,
                         min((len(s&ENDS) for s in within),default=''),
                         (v[329]-v[293])/SCALE,(v[293]-v[23])/SCALE,
                         (v[299]-v[23])/SCALE,signature(set.intersection(*(set(s) for s in within))&ENDS)
                         if within else ''))
            if width==WIDTH and step==TICKS[0] and need:
                for s in sorted(within,key=lambda it:tuple(sorted(it))):
                    members.append((label,len(s),len(s-ENDS),signature(s&ENDS),signature(FULL-s)))
    save('epoch_windows','clock node width need23 distinct_cover exact_cover max_omitting_edges '
         'min_edges spread293_329 delta293_23 delta299_23 forced_edges',opts)
    save('epoch_options','clock positions after_omitting_edges included_edges excluded',members)


def forecasts():
    table,deltas,groups=[],[],[]
    lo,hi=r.window(r.MAIN)
    samples={t:{k for k in measures()[t] if lo<=k<=hi} for t in PLACES}
    for (tag,s),rule,policy in product(SAMPLE.items(),FIXED,GRACE):
        z=issued(s,rule,policy,A,lo,hi)
        changed=issued(s|{23},rule,policy,A,lo,hi)-issued(s-{23},rule,policy,A,lo,hi)
        deltas.append((tag,755,rule,policy,int(23 in s),len(changed),len(changed&samples['solar_north']),
                       len(changed&samples['lunar_Copan']),len(changed&samples['solar_world']),signature(changed)))
        for name,sample in samples.items():
            table.append((r.MAIN,755,rule,policy,tag,len(s),name,*scores(z,sample)))
        for start,stop in [(1,405),(406,810),(811,1215)]:
            active={i+m for i in range(0,stop,int(rule)) for m in s
                    if m<=int(rule)+GRACE[policy] and start<=i+m<=stop}
            for target in ('solar_north','lunar_Copan','lunar_world'):
                relevant={k-A for k in measures()[target] if start<=k-A<=stop}
                groups.append((start,stop,tag,rule,policy,target,*scores(active,relevant),
                               signature(active&INTERIOR),signature(active&ENDS),
                               int(23 in active),int(65 in active),int(76 in active),
                               int(211 in active),int(299 in active)))
    save('epoch_scores','period anchor rule retention list positions target '+METRICS,table)
    save('epoch_marginal','list anchor rule retention active23 changed_warnings hits_north '
         'hits_lunar_copan hits_world k_changed',deltas)
    save('epoch_followup','first last list rule retention target '+METRICS+' interior88 flanks88 '
         'at23 at65 at76 at211 at299',groups)
    paths=[]
    for k in (A+65,-11766):
        d=k-A
        for label,gaps in [('223',(223,)),('358',(358,)),('405',(405,)),('223_358',(223,358)),
                           ('all',(223,358,405))]:
            origins={0}
            for n in range(d):
                if n in origins: origins.update(n+q for q in gaps if n+q<d)
            left={d-n for n in origins if d-n<=405}
            paths.append((k,d,label,signature(left),signature(left&FULL),*(signature(left&s) for s in forms().values())))
    save('epoch_issuers','k months rule residuals written base55 band5 band6 upper3',paths)


if __name__=='__main__':
    lunar_check()
    dates()
    solar()
    intervals()
    forecasts()
    print('Tested the 755 phase, the two 88-month neighbors and the solar case at Copán.')

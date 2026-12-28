"""Cross-check DE441 interpolation, local geometry, sampling and published events."""
from collections import defaultdict
from math import hypot, remainder
from statistics import median
from independent_sky import (AU, DATA, ELEMENTS, CASES, NORTH, HORIZONS, Observer, SPIN, rows,
                             save, scan, interval, limits, tracks, clocks, maximum, time_text)
import pilot as p
import restarts as r


def checks():
    track=tracks()
    results=[]
    samples=defaultdict(list)
    for tr in track.values():
        for h,expected in tr.validation.items():
            actual=tr.sample(h)
            actual[8]=(actual[8]-SPIN*expected[9]/86400)/15
            for i,(a,b) in enumerate(zip(actual,expected)):
                scale=(3600,3600,1,AU,3600,3600,1,AU,54000,1)[i]
                samples[i].append(abs(remainder(a-b,24 if i==8 else 360))*scale)
    for i,name in enumerate('sun_ra sun_dec sun_diameter sun_range moon_ra moon_dec moon_diameter moon_range gast tdb_minus_ut'.split()):
        vals=samples[i]
        assert len(vals)==140
        unit='km' if i in (3,7) else 's' if i==9 else 'arcsec'
        results.append(('interpolation','geocenter',name,len(vals),unit,round(median(vals),9),round(max(vals),9)))
        assert max(vals)<.004
    direct=defaultdict(list)
    for w in rows('jpl_sites',DATA):
        k=-11766 if w['site']=='Chichen' else -14959
        obj=track[k]
        h=(float(w['jd_tt'])-obj.t0)*24
        calc=Observer(obj,w['site'],float(w['tdb_minus_ut'])).direct(h,int(w['body']))
        fields='RA dec azimuth altitude last_hours diam_arcsec au'.split()
        measured=[float(w[c]) for c in fields]
        measured[4]*=15
        for i,(d,v) in enumerate(zip(calc,measured)):
            error=abs(remainder(d-v,360))*(3600 if i<5 else AU if i==6 else 1)
            direct[w['site'],w['body'],fields[i]].append(error)
    for (site,body,name),v in sorted(direct.items()):
        results.append((site,body,name,len(v),'km' if name=='au' else 'arcsec',round(median(v),9),round(max(v),9)))
        assert len(v)==60
        assert max(v)<{'azimuth':5,'au':1,'diam_arcsec':.005}.get(name,.4)
    save('horizons_checks','test body quantity samples unit median_abs_error max_abs_error',results)

    predictions=[]
    for k in (-14959,-11766):
        tr=track[k]
        def axis(h):
            (x,y,z,_),(a,b,c,_),_=tr.position(h)
            return hypot(b*z-c*y,c*x-a*z,a*y-b*x)/(6378.137*hypot(x-a,y-b,z-c))
        peak=maximum(lambda v:-axis(v),-22,22,40)
        tt=tr.t0+peak/24
        delta=(tt-ELEMENTS[k][0])*86400
        assert abs(delta)<3
        predictions.append((k,r.ECLIPSES[k],time_text(tt),round(axis(peak),7),time_text(ELEMENTS[k][0]),round(delta,4)))
    save('axis_check','k date model_tt absolute_gamma nasa_tt difference_seconds',predictions)

    tr=track[-14959]
    obs=Observer(tr,'PocoUinic',2900.)
    c=interval(obs,scan(tr)[2])
    disk=obs.disk(c[1])
    assert round(disk.magnitude,3)==.946 and disk.magnitude<1
    save('stela_check','k day site delta_T magnitude area altitude local_mean_time published_magnitude',
         [(-14959,r.ECLIPSES[-14959],obs.site,2900,round(disk.magnitude,7),round(disk.area,7),
           round(disk.altitude,6),time_text(obs.local(c[1])),.946)])
    print('Horizons validation passed for 140 intermediate epochs and 240 topocentric rows')


def compare():
    T=tracks()
    selected=set(CASES)|{int(w['k']) for w in rows('phase_catalog')}|{int(w['k']) for w in rows('order_cells')}
    actual={(int(w['k']),w['site'],w['curve'],int(w['horizon'])):w for w in rows('sky')
            if w['site'] in NORTH and int(w['k']) in selected}
    resolution=[]
    matched=set()
    for k in sorted(selected):
        tr=T[k]
        grid=scan(tr,minutes=1)[2]
        for curve,dt in clocks(k).items():
            for site in NORTH:
                obs=Observer(tr,site,dt)
                c=interval(obs,grid)
                if not c:
                    continue
                for h in HORIZONS:
                    win=limits(obs,c,h)
                    if not win:
                        continue
                    d=obs.disk(win[1])
                    if d.magnitude<=0:
                        continue
                    key=k,site,curve,h
                    w=actual[key]
                    matched.add(key)
                    resolution.append(abs(d.area-float(w['area'])))
    assert matched==actual.keys() and max(resolution)<1e-6
    print('One-minute search recovered all',len(matched),'positive site settings in',len(selected),'selected months')
    # NASA Besselian polynomials have their own shadow geometry and radius convention.
    # Use the same Earth rotation at a given date and compare only like cutoffs.
    comparison=[]
    nasa={}
    for k in sorted(selected&ELEMENTS.keys()):
        e=ELEMENTS[k]
        for curve,dt in clocks(k).items():
            for site in NORTH:
                for h,(mag,area,alt,local,flags) in p.peaks(e,site,dt-e[5],60):
                    nasa[k,site,curve,h]=(mag,area,alt)
    for key in sorted(matched|nasa.keys()):
        k,site,curve,h=key
        w=actual.get(key)
        jmag,jarea,jalt=[float(w[v]) for v in ('magnitude','area','altitude')] if w else ('','','')
        mag,area,alt=nasa.get(key,('','',''))
        error=jarea-area if w and key in nasa else ''
        comparison.append((k,r.ECLIPSES.get(k,''),curve,h,site,jmag,jarea,jalt,
                           *[round(x,7) if x!='' else '' for x in (mag,area,alt,error)]))
    save('sky_comparison','k date curve horizon site de441_magnitude de441_area de441_altitude nasa_magnitude nasa_area nasa_altitude area_change',comparison)
    audit=[]
    for label,months in [('1048_September',{-11766}),('all_selected',selected)]:
        for curve in ('S5','NASA','all'):
            accept=lambda key:key[0] in months and (curve=='all' or key[2]==curve)
            aa={key for key in matched if accept(key)}
            bb={key for key in nasa if accept(key)}
            errors=[abs(nasa[key][1]-float(actual[key]['area'])) for key in aa&bb]
            audit.append((label,curve,len(months),len(aa),len(bb),len(aa-bb),len(bb-aa),
                          round(max(errors),7),round(median(errors),7)))
    save('sky_validation','sample scenario months de441_positive nasa_positive de441_only nasa_only max_area_gap median_area_gap',audit)
    print('Same-clock comparison',audit[2],audit[5])


if __name__=='__main__':
    checks()
    compare()

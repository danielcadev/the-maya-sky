"""Optional network refresh for the 92 sunset-series controls. Not used offline."""
from itertools import accumulate
import re
import csv
from hashlib import sha256
from prepare import NASA,fetch
import restarts as r
from prepare_evidence import center,save,extract,CACHE

def endpoints():
    ks={k for y in (1083,1116) for gaps in r.MIX.values()
        for k in accumulate(gaps*5,initial=r.STARTS[y]-8275)}
    assert len(ks)==92 and ks<=set(r.ECLIPSES)
    return sorted(ks)


def annual_clocks(ks):
    years={int(r.MONTHS[k][:4]) for k in ks}
    values={}
    with (r.DATA/'sources.csv').open() as file:
        expected={w['url']:w['sha256'] for w in csv.DictReader(file)}
    for century in range(401,1200,100):
        name=f'phases{century:04}.html'
        url=NASA+'phase/'+name
        raw=fetch(url,name)
        assert sha256(raw).hexdigest()==expected[url]
        for line in raw.decode('latin1').splitlines():
            m=re.match(r'^ +(\d{3,4}) +.*?([0-9]{2})h([0-9]{2})m *$',line)
            if m and int(m[1]) in years:
                values[int(m[1])]=3600*int(m[2])+60*int(m[3])
    assert set(values)==years,years-set(values)
    save('phase_clocks','year phase_table_delta_T',sorted(values.items()))


def run():
    CACHE.mkdir(exist_ok=True,parents=True)
    ks=endpoints()
    annual_clocks(ks)
    samples=sorted((k,h,center(k)+h/24) for k in ks for h in
                   [*range(36,109,6),39,51,63,75])
    times=[x[2] for x in samples]
    log=[]
    s=extract(10,'geo',times,log,2200)
    m=extract(301,'geo',times,log,2200)
    rot=extract(10,'rotation',times,log,2200)
    assert all(len(a)==len(b)==5 and len(c)==2 for a,b,c in zip(s,m,rot))
    save('de441_twilight','k offset_hours jd_tt sun_RA sun_dec sun_diam_arcsec sun_au moon_RA moon_dec moon_diam_arcsec moon_au gast_hours tdb_minus_ut',
         [(k,h,f'{t:.9f}',*a[:4],*b[:4],*c) for (k,h,t),a,b,c in zip(samples,s,m,rot)])
    qs=[(k,h,center(k)+h/24) for k in ks for h in range(-30,31,6)]
    jd=[v[2] for v in qs]
    sol=extract(10,'geo',jd,log,2200,longitude=True)
    lun=extract(301,'geo',jd,log,2200,longitude=True)
    assert all(len(a)==len(b)==2 for a,b in zip(sol,lun))
    save('conjunctions','k offset_hours jd_tt sun_lon sun_lat moon_lon moon_lat',
         [(k,h,f'{t:.9f}',*a,*b) for (k,h,t),a,b in zip(qs,sol,lun)])
    dawn=sorted((k,-h,center(k)-h/24) for k,h,t in samples)
    jd=[t for k,h,t in dawn]
    sd=extract(10,'geo',jd,log,2200)
    md=extract(301,'geo',jd,log,2200)
    rot=extract(10,'rotation',jd,log,2200)
    assert all(len(a)==len(b)==5 and len(c)==2 for a,b,c in zip(sd,md,rot))
    save('de441_dawn','k offset_hours jd_tt sun_RA sun_dec sun_diam_arcsec sun_au moon_RA moon_dec moon_diam_arcsec moon_au gast_hours tdb_minus_ut',
         [(k,h,f'{t:.9f}',*a[:4],*b[:4],*c) for (k,h,t),a,b,c in zip(dawn,sd,md,rot)])
    save('twilight_requests','body position rows first_tt last_tt request_sha256 table_sha256',log)


if __name__=='__main__':
    run()


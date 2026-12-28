"""Optional JPL refresh of five short conjunction series for the 931 path."""
from prepare_evidence import CACHE, center, extract, save

ROUTE=(-13216,-12858,-12500,-12142,-11766)


def run():
    CACHE.mkdir(exist_ok=True,parents=True)
    samples=[(k,h,center(k)+h/24) for k in ROUTE for h in range(-30,31,6)]
    times=[t for k,h,t in samples]
    log=[]
    sun=extract(10,'geo',times,log,longitude=True)
    moon=extract(301,'geo',times,log,longitude=True)
    assert all(len(a)==len(b)==2 for a,b in zip(sun,moon))
    save('route_longitudes','k offset_hours jd_tt sun_lon sun_lat moon_lon moon_lat',
         [(k,h,f'{t:.9f}',*a,*b) for (k,h,t),a,b in zip(samples,sun,moon)])
    save('route_requests','body position rows first_tt last_tt request_sha256 table_sha256',log)


if __name__=='__main__':
    run()

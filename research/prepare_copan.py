"""Optional input refresh. NASA umbral durations and JPL DE441 for Copán."""
import csv
import re
import prepare_evidence as jpl
from prepare import CACHE, check, fetch
from prepare_restarts import jdn
from prepare_lunar import FOLDER

DATA=FOLDER/'copan'
SITE=(14+50/60+16.8/3600,-89-8/60-31.2/3600)
FIRST, LAST=-21010, -14813


def save(name, header, rows):
    with (DATA/(name+'.csv')).open('w', newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(header.split())
        w.writerows(rows)


def times(first=FIRST, last=LAST, years=(301,801)):
    spans={}
    with (FOLDER/'lunar_catalogs.csv').open() as f:
        for y,url,expected in list(csv.reader(f))[1:]:
            if not years[0]<=int(y)<=years[1]:
                continue
            raw=check(fetch(url,f'roles/LE{int(y):04d}.html'),expected)
            for line in raw.decode('latin-1').splitlines():
                if 'target=GLOBE>' not in line:
                    continue
                fields=re.sub('<[^>]+>','',line).split()
                k=int(fields[6])
                if not first<=k<=last or fields[8][0] not in 'PT':
                    continue
                assert len(fields)==18 and float(fields[14])>0
                spans[k]=fields[14]
    with (FOLDER/'lunar.csv').open() as f:
        for row in csv.DictReader(f):
            k=int(row['k'])
            if k not in spans:
                continue
            h,m,s=map(int,row['time_tt'].split(':'))
            t=jdn(row['date_tt'])-.5+(h*3600+60*m+s)/86400
            for point in range(-2,3):
                yield k,point,spans[k],t+point*float(spans[k])/(4*1440)


def collect(rows, prefix=''):
    DATA.mkdir(parents=True,exist_ok=True)
    (CACHE/'roles').mkdir(exist_ok=True,parents=True)
    jpl.CACHE.mkdir(exist_ok=True,parents=True)
    jpl.SITES['Copan']=SITE
    log=[]
    jd=[v[3] for v in rows]
    assert jd==sorted(set(jd))
    geocentric=jpl.extract(301,'geo',jd,log,1500)
    direct=jpl.extract(301,'Copan',jd,log,1500)
    out=[]
    for (k,p,d,t),g,s in zip(rows,geocentric,direct):
        assert len(g)==5 and len(s)==9
        out.append((k,p,d,f'{t:.9f}',g[0],g[1],g[3],s[3],s[4],s[8]))
    save(prefix+'moon','k point umbral_minutes jd_tt ra dec au altitude last_hours tdb_minus_ut',out)
    save(prefix+'requests','body position rows first_tt last_tt request_sha256 table_sha256',log)


def run():
    collect(list(times()))
    collect(list(times(LAST+1,-1225,(801,1801))),'late_')


if __name__=='__main__':
    run()

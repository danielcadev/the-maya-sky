"""Optional refresh of the independent JPL Horizons tracks. Standard library only."""
from collections import defaultdict
from pathlib import Path
from itertools import accumulate
from urllib.request import Request, urlopen
from hashlib import sha256
import csv
import html
import re
import restarts as r

ROOT=Path(__file__).resolve().parent
DATA=ROOT/'data'/'evidence'
CACHE=ROOT/'work'/'evidence'/'jpl'
HOST='https://ssd.jpl.nasa.gov/api/horizons_file.api'
GUTHE='https://www.gutenberg.org/files/42346/42346-h/42346-h.htm'
PICTURE_STEPS=(1742,1034,1211,1742,1034,1210,1565,1211,708)
SITES={'Chichen':(20.68,-88.57),'PocoUinic':(16+35/60,-91-44/60)}


def center(k):
    return round((2451550.09765+k*29.53058885)*4)/4


def sample(extra=False):
    """Deduplicate by absolute month, including non-eclipses."""
    with (r.OUT/'phase_offsets.csv').open() as f:
        offsets={int(w['offset']) for w in csv.DictReader(f)
                 if w['mask']=='intended' and w['informative']=='1'}
    ks=defaultdict(set)
    for k,d in r.MONTHS.items():
        if '0356'<=d[:4]<='1500' and any((k-a)%1655 in offsets for a in r.STARTS.values()):
            ks[k].add('phase')
    assert len(ks)==335
    for k in r.STARTS.values():
        ks[k].add('candidate')
    ks[-14959].add('stela')
    ks[-11766].add('september')
    ks[-11772].add('march')
    for k in [-11766+669*i for i in range(-3,9)]:
        ks[k].add('triple_saros')
    for k,date in r.ECLIPSES.items():
        if date[:4] in ('0994','1048','1102','1142','1348'):
            for elapsed in accumulate(PICTURE_STEPS,initial=0):
                ks[k+round(elapsed/29.53059)].add('pictures')
    if extra:
        for a in r.STARTS.values():
            for i in range(20):
                for j in range(5):
                    for d in (241,563,734):
                        v=358*i+223*j+d
                        if v<8275:
                            ks[a-8275+v].add('order')
        for k,date in r.ECLIPSES.items():
            if '0301'<=date[:4]<='1500':
                ks[k].add('global')
    return dict(sorted(ks.items()))


def save(name,header,rows):
    with (DATA/(name+'.csv')).open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(header.split())
        w.writerows(rows)


def request_text(target,place,times):
    params={'COMMAND':target,'CENTER':'500@399','MAKE_EPHEM':'YES','EPHEM_TYPE':'OBSERVER',
            'TLIST_TYPE':'JD','TIME_TYPE':'TT','QUANTITIES':'2,13,20','ANG_FORMAT':'DEG',
            'EXTRA_PREC':'YES','CSV_FORMAT':'YES','CAL_FORMAT':'JD','REF_SYSTEM':'ICRF',
            'APPARENT':'AIRLESS','OBJ_DATA':'NO'}
    if place!='geo':
        lat,lon=(0.,0.) if place=='rotation' else SITES[place]
        params.update(CENTER='coord@399',COORD_TYPE='GEODETIC',SITE_COORD=f'{lon:.10f},{lat:.10f},0',
                      QUANTITIES='7,30' if place=='rotation' else '2,4,7,13,20,30')
    lines=['!$$SOF']+[f"{a}='{b}'" for a,b in params.items()]
    lines.append('TLIST='+'\n '.join(f"'{jd:.9f}'" for jd in times))
    return '\n'.join(lines)+'\n'


def fetch(query):
    filename=CACHE/(sha256(query.encode()).hexdigest()+'.txt')
    if not filename.exists():
        sep='----MayaSkyEphemeris2871'
        body=(f'--{sep}\r\nContent-Disposition: form-data; name="format"\r\n\r\ntext\r\n'
              f'--{sep}\r\nContent-Disposition: form-data; name="input"; filename="query.txt"\r\n'
              f'Content-Type: text/plain\r\n\r\n{query}\r\n--{sep}--\r\n')
        req=Request(HOST,data=body.encode(),headers={'Content-Type':f'multipart/form-data; boundary={sep}'})
        with urlopen(req,timeout=100) as response:
            raw=response.read()
        if b'$$EOE' not in raw:
            raise RuntimeError(raw[:260])
        filename.write_bytes(raw)
    text=filename.read_text()
    assert '{source: DE441}' in text and 'JDTT' in text
    return text


def extract(target,place,times,log,batch=550,longitude=False):
    values=[]
    # Each published batch is requested in sequence.
    for i in range(0,len(times),batch):
        chunk=times[i:i+batch]
        query=request_text(target,place,chunk)
        if longitude:
            assert place=='geo'
            query=query.replace("'2,13,20'","'31'")
        body=fetch(query)
        data=body.split('$$SOE')[1].split('$$EOE')[0].strip()
        lines=list(csv.reader(data.splitlines()))
        assert len(lines)==len(chunk),(len(lines),len(chunk))
        for jd,line in zip(chunk,lines):
            assert abs(float(line[0])-jd)<1e-8
            values.append([v.strip() for v in line[3:] if v.strip()])
        log.append((target,'ecliptic' if longitude else place,len(chunk),f'{chunk[0]:.9f}',f'{chunk[-1]:.9f}',
                    sha256(query.encode()).hexdigest(),sha256(data.encode()).hexdigest()))
        print(target,place,len(values),'of',len(times),flush=True)
    return values


def read_guthe(raw):
    text=raw.decode('utf-8')
    table=text.split('<table id="table_2"')[1].split('</table>')[0]
    def clean(v):
        return ' '.join(html.unescape(re.sub('<.*?>','',v,flags=re.S)).split())
    items=[]
    for row in re.findall('<tr.*?>(.*?)</tr>',table,re.S):
        cols=[clean(v) for v in re.findall('<td.*?>(.*?)</td>',row,re.S)]
        if len(cols)!=13:
            continue
        if cols[0]:
            page=cols[0].split()[0]
        if cols[1].isdigit():
            items.append([cols[1],page,*[cols[j] for j in (4,6,7,8,2,10,11)]])
    assert len(items)==69
    save('guthe_1921','column page upper_raw lower_raw coefficient_raw sign_raw upper_edited coefficient_edited sign_edited',items)


def sources():
    guthe=CACHE.parent/'guthe.html'
    if not guthe.exists():
        with urlopen(GUTHE,timeout=40) as f:
            guthe.write_bytes(f.read())
    read_guthe(guthe.read_bytes())


def run():
    CACHE.mkdir(exist_ok=True,parents=True)
    DATA.mkdir(exist_ok=True,parents=True)
    sources()
    ks=sample(True)
    first=sample()
    save('lunations','k mean_center_TT reason',[(k,center(k),' '.join(sorted(tags))) for k,tags in ks.items()])
    times=[(k,h,center(k)+h/24) for k in first for h in range(-30,31,6)]
    # Independent intermediate positions between the samples for a fixed subset.
    check=[(k,h,center(k)+h/24) for k in list(first)[::17]+[-14959,-11766]
           for h in (-21,-9,3,15,21)]
    times=sorted(set(times+check))
    jd=[t[2] for t in times]
    log=[]
    sun=extract(10,'geo',jd,log)
    moon=extract(301,'geo',jd,log)
    rotation=extract(10,'rotation',jd,log)
    supplement=[(k,h,center(k)+h/24) for k in ks if k not in first for h in range(-30,31,6)]
    jd2=[t[2] for t in supplement]
    times.extend(supplement)
    for target,name,track in [(10,'geo',sun),(301,'geo',moon),(10,'rotation',rotation)]:
        track.extend(extract(target,name,jd2,log,2200))
    assert all(len(a)==len(b)==5 and len(c)==2 for a,b,c in zip(sun,moon,rotation))
    save('de441','k offset_hours jd_tt sun_RA sun_dec sun_diam_arcsec sun_au moon_RA moon_dec moon_diam_arcsec moon_au gast_hours tdb_minus_ut',
         [(k,h,f'{t:.9f}',*a[:3],a[3],*b[:3],b[3],*c) for (k,h,t),a,b,c in zip(times,sun,moon,rotation)])
    direct=[]
    for site,day in [('Chichen',2104093),('PocoUinic',r.jdn('0790-07-16'))]:
        steps=[day+d/48 for d in range(-24,36)]
        for target in (10,301):
            for t,x in zip(steps,extract(target,site,steps,log)):
                assert len(x)==9
                direct.append((site,target,f'{t:.9f}',*x))
    save('jpl_sites','site body jd_tt RA dec azimuth altitude last_hours diam_arcsec au range_rate tdb_minus_ut',direct)
    save('jpl_requests','body position rows first_tt last_tt request_sha256 table_sha256',log)


if __name__=='__main__':
    run()

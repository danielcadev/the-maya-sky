"""Optional source check. Retrieve public NASA tables in order. The study runs offline."""
from hashlib import sha256
from pathlib import Path
import csv
import re
import sys
from urllib.request import urlopen

ROOT=Path(__file__).resolve().parent
CACHE=ROOT/'work/five/catalog'
DATA=ROOT/'data/catalog'
URL='https://eclipse.gsfc.nasa.gov/'
KINDS={'LE':12064,'SE':11898}


def year(n):
    return ('-' if n<0 else '')+f'{abs(n):04d}'


def read(source,filename):
    path=CACHE/filename
    if not path.exists():
        with urlopen(source,timeout=24) as stream:
            body=stream.read()
        if len(body)<25000:raise ValueError(source)
        path.write_bytes(body)
    return path.read_bytes()


def table(kind,html):
    for line in html.decode('latin1').splitlines():
        if not ('target=GLOBE>' in line if kind=='LE' else 'target="MAP"' in line and 'target="BES"' in line):
            continue
        a=re.sub('<[^>]+>','',line).split()
        typ=a[8][0]
        if kind=='LE':
            assert typ in 'NPT' and len(a)==18,a
        else: assert typ in 'PATH',a
        yield (int(a[6]),int(a[1]),int(a[0]),typ,a[12] if kind=='LE' else '')


def save(name,header,records):
    with (DATA/(name+'.csv')).open('w',newline='') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(header.split())
        writer.writerows(records)


def run():
    CACHE.mkdir(exist_ok=True,parents=True)
    DATA.mkdir(exist_ok=True,parents=True)
    sources=[]
    events={}
    for kind,n in KINDS.items():
        result=[]
        for start in range(-1999,3000,100):
            if 301<=start<=1900:continue
            name=kind+year(start)+'-'+year(start+99)+'.html'
            url=URL+kind+'cat5/'+name
            raw=read(url,name)
            z=list(table(kind,raw))
            assert 180<=len(z)<=300 and all(start<=w[1]<=start+99 for w in z),(name,len(z))
            sources.append((kind,start,len(z),url,sha256(raw).hexdigest()))
            result.extend(z)
            print(name,len(z),flush=True)
        assert result[0][2]==1 and result[-1][2]==n
        events[kind]=result
    if '--extract' in sys.argv:
        save('sources','kind start rows url sha256',sources)
        for k,val in events.items(): save(k,'k year number type umbral_magnitude',val)
    else:
        for name,t in [('sources',sources),*events.items()]:
            with (DATA/(name+'.csv')).open() as f:
                assert list(csv.reader(f))[1:]==[list(map(str,w)) for w in t],name
        print('Source digests and derived fields agree.')


if __name__=='__main__':
    run()

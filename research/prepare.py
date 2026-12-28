"""Optional source extraction. Standard library, no external JavaScript execution."""
from pathlib import Path
import csv, re, hashlib, urllib.request, zipfile, io
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parent
CACHE = ROOT/'work'
DATA = ROOT/'data'
NASA = 'https://eclipse.gsfc.nasa.gov/'
SUP = 'https://www.ebi.ac.uk/europepmc/webservices/rest/PMC13141895/supplementaryFiles'

def fetch(url, name):
    path = CACHE/name
    if not path.exists():
        content = urllib.request.urlopen(url, timeout=150).read()
        path.write_bytes(content)
    return path.read_bytes()

def check(raw, expected):
    digest = hashlib.sha256(raw).hexdigest()
    if digest != expected:
        raise ValueError(f'Source changed. Review before accepting {digest}')
    return raw

def extract():
    elements, future = [], []
    for y,digest in [(1001,'c04e3bc529ca45f63b882247c3c2a403f86e1eff360d04aa8278b7a5a49bc65d'),
                     (1101,'cce38bbac95662b3c64ad4a7ac271379b06327695c32fc82e77011c7978224ef'),
                     (1201,'51f4fd43bd1d66ef939bd00236247baabe7ecbbff4ab86026ff033cee8e9d0a0'),
                     (1301,'36402930546fcf3efbb24bb1c90cdf5e49aff6b82120ff85bf660bd6c151448a'),
                     (1401,'a5ff7a73075e57e8737f79b055b93a4c23c5b1b9da4ff30470717ffdb5ddffa1')]:
        name = f'SE{y}.js'
        js = check(fetch(NASA+'JSEX/'+name,name),digest).decode('ascii')
        cat = fetch(NASA+f'SEcat5/SE{y}-{y+99}.html',f'{y}.html').decode('latin1')
        index = {}
        for line in cat.splitlines():
            if 'target="MAP"' in line and 'target="BES"' in line:
                date = re.search(r'/(\d{4}-\d\d-\d\d)\.gif',line)[1]
                fields = re.sub('<[^>]+>','',line).split()
                gamma = re.search(r'target="BES">\s*([+\-0-9.]+)',line)[1]
                index[date] = fields[6],gamma
        lines=js.splitlines()
        for n,line in enumerate(lines):
            if not re.fullmatch(r'//\s*\d{4}\s+\d+\s+\d+\s*',line):
                continue
            year,m,d = map(int,line[2:].split())
            date = f'{year:04}-{m:02}-{d:02}'
            if '1043-06-09' <= date <= '1148-10-14' or date>='1151-01-01':
                values = ''.join(lines[n+1:n+9]).replace(' ','').rstrip(',').split(',')
                assert len(values)==28 and len(list(map(float,values)))==28
                k,gamma=index[date]
                if date<'1151-01-01':
                    elements.append([date,k,*values])
                else:
                    future.append([date,k,gamma,*values])
    assert len(elements)==262 and all(int(a[1])<int(b[1]) for a,b in zip(elements,elements[1:]))
    with (DATA/'nasa.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('date,k,jd_tt,t0,tmin,tmax,dt1,dt,x0,x1,x2,x3,y0,y1,y2,y3,d0,d1,d2,mu0,mu1,mu2,l10,l11,l12,l20,l21,l22,tanf1,tanf2'.split(','))
        w.writerows(elements)
    assert len(future)==822
    header=(DATA/'nasa.csv').read_text().splitlines()[0].replace('k,jd_tt','k,gamma,jd_tt')
    with (DATA/'transfer.csv').open('w',newline='') as f:
        f.write(header+'\n')
        csv.writer(f,lineterminator='\n').writerows(future)

def crescent():
    package=zipfile.ZipFile(io.BytesIO(fetch(SUP,'PMC13141895.supplementaryFiles')))
    z=zipfile.ZipFile(io.BytesIO(package.read('sciadv.adt9039_tables_s1_and_s2.zip')))
    def cells(n,digest):
        x=zipfile.ZipFile(io.BytesIO(check(z.read(f'adt9039_table_s{n}.xlsx'),digest)))
        return {c.get('r'):c.findtext('{*}v') for c in ET.fromstring(x.read('xl/worksheets/sheet1.xml')).iterfind('.//{*}c')}
    s1=cells(1,'445a7a7101c57ab772974468d401812e9f08c6230a71dfc121360373e07306ea')
    s2=cells(2,'13d62698879abbb94a8ec66247a67da5680da8e84b94bc5a5080769e17cb6b1c')
    days=[int(float(s2[f'E{i}'])+0.5) for i in range(2,8054)]
    (DATA/'crescents.txt').write_text('\n'.join(map(str,days))+'\n')
    assert s1['B811']=='405'
    (DATA/'s1.csv').write_text('days,fraction\n'+''.join(f"{s1[c+'811']},{s1[c+'812']}\n" for c in 'EFG'))

if __name__=='__main__':
    CACHE.mkdir(exist_ok=True)
    DATA.mkdir(exist_ok=True)
    extract()
    crescent()

"""Optional extraction from NASA's public solar and phase catalogs, 301–1900."""
from pathlib import Path
import csv
import re
import hashlib
import io
import zipfile
from xml.etree import ElementTree as ET
from prepare import CACHE, DATA, NASA, SUP, fetch, check

EXTRA = DATA / 'restarts'
MONTHS = 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()


def jdn(date):
    """Integer noon day, Julian before the 1582 civil transition, Gregorian after."""
    year, month, day = map(int, date.split('-'))
    a = (14-month)//12
    y, m = year+4800-a, month+12*a-3
    n = day + (153*m+2)//5 + 365*y + y//4
    return n-32083 if date < '1582-10-15' else n-y//100+y//400-32045


def parse_phases(html):
    for line in html.splitlines():
        if re.match(r'^ [ 0-9]{4}   ',line):
            if line[:5].strip():
                year = int(line[:5])
            fields = line[8:21].split()
            if fields and fields[0] in MONTHS:
                month, day, time = fields
                date = f'{year:04}-{MONTHS.index(month)+1:02}-{int(day):02}'
                k = round((jdn(date)-2451550.1)/29.53059)
                yield k,date,time


def parse_solar(html):
    for line in html.splitlines():
        if 'target="MAP"' in line and 'target="BES"' in line:
            row = re.sub('<[^>]+>','',line).split()
            date = f'{row[1]}-{MONTHS.index(row[2])+1:02}-{int(row[3]):02}'
            yield date,(int(row[6]),row[0],row[8],row[10])


def elements(js):
    lines = js.splitlines()
    for i,line in enumerate(lines):
        if re.fullmatch(r'//\s*\d{3,4}\s+\d+\s+\d+\s*',line):
            y,m,d=map(int,line[2:].split())
            values=''.join(lines[i+1:i+9]).replace(' ','').rstrip(',').split(',')
            assert len(values)==28
            yield f'{y:04}-{m:02}-{d:02}',values


def save(name, header, rows):
    with (EXTRA/name).open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(header.split(','))
        w.writerows(rows)


def short_counts():
    package=zipfile.ZipFile(io.BytesIO(fetch(SUP,'PMC13141895.supplementaryFiles')))
    z=zipfile.ZipFile(io.BytesIO(package.read('sciadv.adt9039_tables_s1_and_s2.zip')))
    book=check(z.read('adt9039_table_s1.xlsx'),
               '445a7a7101c57ab772974468d401812e9f08c6230a71dfc121360373e07306ea')
    sheet=zipfile.ZipFile(io.BytesIO(book)).read('xl/worksheets/sheet1.xml')
    cells={c.get('r'):c.findtext('{*}v') for c in ET.fromstring(sheet).iterfind('.//{*}c')}
    for m in (223,358,405):
        row=2*m+1
        assert cells[f'B{row}']==str(m)
        for col in 'DEFGH':
            if cells.get(f'{col}{row}'):
                yield m,cells[f'{col}{row}'],cells[f'{col}{row+1}'],f'{col}{row+1}'


def run():
    CACHE.mkdir(exist_ok=True)
    EXTRA.mkdir(exist_ok=True)
    manifest,moons,eclipses,new=[],[],[],[]
    def get(rel,local):
        raw=fetch(NASA+rel,local)
        manifest.append((NASA+rel,hashlib.sha256(raw).hexdigest()))
        return raw.decode('latin1')
    for century in range(301,1900,100):
        y=f'{century:04}'
        moons.extend(parse_phases(get(f'phase/phases{y}.html',f'phases{y}.html')))
        cat=dict(parse_solar(get(f'SEcat5/SE{y}-{century+99:04}.html',f'{y}.html')))
        els=dict(elements(get(f'JSEX/SE{y}.js',f'SE{y}.js')))
        assert cat.keys()==els.keys(),(century,cat.keys() ^ els.keys())
        for date,(k,number,kind,gamma) in cat.items():
            assert abs(float(els[date][0])-jdn(date))<=.501
            eclipses.append((k,date,number,kind,gamma))
            if date<'1043-06-09' or '1148-10-14'<date<'1151-01-01' or date>='1501-01-01':
                new.append((date,k,*els[date]))
    assert all(j==i+1 for (i,*_),(j,*_) in zip(moons,moons[1:]))
    md={k:date for k,date,_ in moons}
    assert all(abs(jdn(md[k])-jdn(date))<=1 for k,date,*_ in eclipses)
    assert all(int(a[2])+1==int(b[2]) for a,b in zip(eclipses,eclipses[1:]))
    assert all(abs(float(r[-1]))<1.62 for r in eclipses)
    save('s1_reset.csv','months,days,fraction,cell',short_counts())
    save('new_moons.csv','k,date,ut',moons)
    save('eclipses.csv','k,date,number,type,gamma',eclipses)
    save('extra_elements.csv',(DATA/'nasa.csv').read_text().splitlines()[0],new)
    save('sources.csv','url,sha256',manifest)
    print(len(moons),'new moons,',len(eclipses),'eclipses,',len(new),'additional element sets')


if __name__=='__main__':
    run()

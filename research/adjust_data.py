"""Shared inputs for the D54a investigation. Standard library, offline."""
import csv
from itertools import pairwise
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT/'data'
OUT = ROOT/'results'/'correction'


def load(name):
    with (DATA/(name+'.csv')).open(encoding='utf-8',newline='') as fh:
        return list(csv.DictReader(fh))


def save(name, columns, records):
    OUT.mkdir(exist_ok=True,parents=True)
    with (OUT/(name+'.csv')).open('w',encoding='utf-8',newline='') as fh:
        writer=csv.writer(fh,lineterminator='\n')
        header=columns.split()
        writer.writerow(header)
        for record in records:
            assert len(record)==len(header),(name,record)
            writer.writerow(record)


def text(items):
    return ' '.join(map(str,items))


def delta(d):
    return [y-x for x,y in pairwise([0,*d])]


def lc(date):
    return sum(i*j for i,j in zip((144000,7200,360,20,1),map(int,date.split('.')),strict=True))


def lunations(d):
    return (d*100000+1476529)//2953059


def day_name(d):
    return f'{d%13+1} {SIGNS[d%20]}'


def residue(c,sign):
    s=SIGNS.index(sign.replace('Enzab','Eznab'))
    return next(x for x in range(s,260,20) if x%13==int(c)-1)


def raw_ok(w,d):
    c,s=w['coefficient_raw'],w['sign_raw']
    return ((not c.isdigit() or d%13==int(c)-1) and
            (s[0] in '(?' or SIGNS[d%20]==s.replace('Enzab','Eznab')))


def lift(w,m):
    offset=residue(w['coefficient_edited'],w['sign_edited'])-BASE
    return offset+260*round((m*29.53059-offset)/260)


SIGNS='Imix Ik Akbal Kan Chicchan Cimi Manik Lamat Muluc Oc Chuen Eb Ben Ix Men Cib Caban Eznab Cauac Ahau'.split()
BASE=residue(11,'Manik')
G=load('evidence/guthe_1921')
STATIONS=load('stations')
MOONS=[int(w['lunation']) for w in STATIONS]
SIZES=delta(MOONS)
FIG=[int(w['days_fig1']) for w in STATIONS]
UP=[int(w['upper_edited']) for w in G]
RAW=[int(w['upper_raw']) if w['upper_raw'].isdigit() else None for w in G]
LOW=[int(w['lower_raw']) for w in G]
LABELS=[lift(w,m) for w,m in zip(G,MOONS,strict=True)]
NOM=[148 if z==5 else 177 for z in SIZES]
CLOCKS={'fig1':FIG,'names':LABELS,'upper':UP}
assert len(G)==69 and SIZES.count(5)==9 and SIZES.count(6)==60
assert all(x['column']==w['column'] and x['page']==w['page'] for x,w in zip(STATIONS,G))
assert [i for i,(a,b) in enumerate(zip(FIG,LABELS),1) if a!=b]==[6]

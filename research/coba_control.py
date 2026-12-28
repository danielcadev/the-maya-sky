"""Check lunar ages without an eclipse date, a correlation or a chosen run order."""

from itertools import product
from pathlib import Path
import csv

ROOT=Path(__file__).resolve().parent
PERIODS=((59,2),(1447,49),(2392,81),(4400,149),(11959,405),(11960,405))
SAMPLES=((0,1),(0,2),(1,2),(0,1,2))


def write(name,fields,rows):
    out=ROOT/'results'/'evidence'
    out.mkdir(parents=True,exist_ok=True)
    with (out/(name+'.csv')).open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(fields.split())
        for row in rows:
            assert len(row)==len(fields.split())
            w.writerow(row)


def observations():
    with (ROOT/'data'/'evidence'/'coba.csv').open() as f:
        rows=list(csv.DictReader(f))
    for i,r in enumerate(rows):
        count=list(map(int,r['long_count'].split('.')))
        days=sum(x*d for x,d in zip(count,(144000,7200,360,20,1)))
        assert days-(1872000 if i==0 else 0)==int(r['elapsed_days'])
        assert r['month_days']=='30' and r['c']=='1'
    return rows


def span(word,n):
    q,r=divmod(n,len(word))
    return q*sum(word)+sum(word[:r])


def solve(days,months,points):
    """One common repeating word. Points are (month, elapsed days) from date zero."""
    pref={0:0,months:days-29*months}
    low,high=0,months-1
    for n,t in points:
        q,r=divmod(n,months)
        x=t-q*days-29*r
        if pref.setdefault(r,x)!=x:
            return None,None
        gap=t*months-n*days
        low,high=max(low,gap),min(high,gap+months-1)
    word=[]
    p=h=0
    for j,z in sorted(pref.items()):
        if z<h or z-h>j-p:
            return None,None
        word.extend([30]*(z-h)+[29]*(j-p-z+h))
        p,h=j,z
    assert len(word)==months and sum(word)==days
    assert all(span(word,n)==t for n,t in points)
    if low<=high:
        check=tuple(((i+1)*days+low)//months-(i*days+low)//months for i in range(months))
        assert all(span(check,n)==t for n,t in points)
    return tuple(word),low if low<=high else None


def choices(t,days,months,same_c):
    """All feasible month counts before jointly constraining the starts.

    Removing q whole periods leaves r in [0, months), so q=floor(t/days).
    """
    q,left=divmod(t,days)
    lo=(left+29)//30
    hi=min(months-1,left//29)
    for r in range(lo,hi+1):
        n=q*months+r
        if (not same_c or n%6==0) and solve(days,months,[(n,t)])[0] is not None:
            yield n


def evaluate(rows,days,months,ids,budget,same_c,month_reading):
    starts=[int(rows[i]['elapsed_days'])-int(rows[i]['age']) for i in ids]
    seen=set()
    floors=set()
    examples=[]
    for err in product(range(-budget,budget+1),repeat=len(ids)):
        t=[v-e-starts[0]+err[0] for v,e in zip(starts,err)]
        opts=[tuple(choices(v,days,months,same_c)) for v in t]
        for count in product(*opts):
            pts=list(zip(count,t))
            if month_reading:
                pts+=[(n+month_reading,v+month_reading*30) for n,v in zip(count,t)]
            word,b=solve(days,months,pts)
            if word is not None:
                seen.add(err)
                if b is not None:
                    floors.add(err)
                examples.append((max(map(abs,err)),sum(map(abs,err)),err,count,t,word,b))
    fields=['']*5
    if examples:
        _,_,e,c,t,w,b=min(examples)
        fields=[' '.join(map(str,a)) for a in (e,c,t)]
        fields+=[''.join('L' if d==30 else 'S' for d in w),'' if b is None else b]
    return (len(seen),len(floors),*fields)


def main():
    rows=observations()
    out=[]
    for days,months in PERIODS:
        for ids,budget,c,a in product(SAMPLES,(0,1),(0,1),(0,1,-1)):
            name='_'.join(rows[i]['label'] for i in ids)
            z=evaluate(rows,days,months,ids,budget,c,a)
            out.append((days,months,name,budget,c,{0:'ignore',1:'current',-1:'previous'}[a],*z))
            if c and not a and len(ids)==3 and budget:
                print('Joint with C',days,months,z[:2],z[2:5])
    write('coba_schedules','days months sample tolerance require_equal_c glyph_a '
          'viable_error_vectors floor_error_vectors example_errors elapsed_months elapsed_days '
          'example_word floor_b_for_example',out)


if __name__=='__main__':
    main()

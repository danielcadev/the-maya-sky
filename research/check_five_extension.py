"""Audit Madrid, the independent eclipse catalogs and the 926 test. Standard library only."""
import csv
from collections import Counter
from datetime import date
from itertools import product
from pathlib import Path

BASE=Path(__file__).resolve().parent
RULES=(223,358,405)
STEP=(0,6,12,17,23)
RUN=(0,6,12,18,24)
G=584283
A=-13275


def read(file):
    with (BASE/(file+'.csv')).open(newline='',encoding='utf8') as stream:
        yield from csv.DictReader(stream)


def result(name):
    return read('results/five/'+name)


def jdn(s):
    y,m,d=map(int,s.split('-'))
    j=date(y,m,1).toordinal()+d-1+1721425
    if s>='1582-10-15':return j
    century=(y-int(m<3))//100
    return j+century-century//4-2


def day(j,g=G):
    return ((j-g+3)%13+1,(j-g+19)%20+1)


def combinations():
    written=[int(w['lunation']) for w in read('data/stations')]
    phase=[]
    for w in read('data/evidence/guthe_1921'):
        sig='Imix Ik Akbal Kan Chicchan Cimi Manik Lamat Muluc Oc Chuen Eb Ben Ix Men Cib Caban Eznab Cauac Ahau'.split()
        s=sig.index(w['sign_edited'].replace('Enzab','Eznab'))+1
        n=int(w['coefficient_edited'])
        x=next(d for d in range(260) if d%20+1==s and d%13+1==n)
        phase.append((x*100000-int(w['column'])*17330906)%26000000)
    value=dict(zip(written,phase,strict=True))
    def width(terms):
        # Place the left edge on an issuer, using integer hundred-thousandths.
        return min(max((value[x]-value[y])%26000000 for x in terms) for y in terms)
    models={r:set() for r in RULES}
    # Each assignment has either a single issuer table or two adjacent ones.
    # 446 months between nonadjacent launches exceeds the largest possible 427.
    for d in RULES:
        for opening in range(-405,24):
            local=[tuple(m for m in written if t-m in (opening,opening+d)) for t in STEP]
            models[d].update(product(*local))
        pair={(m,n) for m,n in product(written,repeat=2) if 5+m-n in (0,d,-d)}
        assert min(map(width,pair))=={223:2456478,358:2530906,405:2530906}[d]
    assert [len(z) for z in models.values()]==[113,31,9]
    combined=set.union(*models.values())
    uses=[t for t in combined if 23 in t]
    assert (len(combined),len(uses),sum(t[-1]==23 for t in uses))==(137,25,9)
    assert min(map(width,combined))==2456478 and min(map(width,uses))==2530906
    mins={w['restriction']:w for w in result('gap_limits') if w['clock']=='labels'
          and w['node']=='173.30906' and w['pattern']=='mixed' and w['rule']=='any'}
    assert [int(mins[q]['assignments']) for q in ('any','uses23','ends23')]==[137,25,9]
    assert not any(int(w['shared_ok']) for w in mins.values())
    print('Madrid interval assignments and minimum widths verified independently.')


def madrid():
    notes={int(w['k']):jdn(w['date']) for w in read('data/restarts/eclipses') if w['date']<'1501'}
    mixed={k for k in notes if all(k+i in notes for i in STEP)}
    later={k for k in mixed if notes[k]>=jdn('0900-01-01')}
    assert (len(mixed-later),len(later))==(300,301)
    after=[k for k in later if sum(k+j in notes for j in range(24))==5]
    assert len(after)==60
    # Work backwards from every allowed position for the first date.
    bands=((20,20),(196,208),(376,377),(521,533),(701,702))
    candidates={}
    for k in mixed:
        for d in range(notes[k]-22,notes[k]-17):
            if day(d)!=(13,7):continue
            if all(x-2<=notes[k+t]-d<=y+2 for t,(x,y) in zip(STEP,bands)):
                candidates[k]=d
    assert set(candidates)=={int(w['k']) for w in result('gap_nine')}
    assert len(candidates)==9 and candidates.keys()<=later
    assert set(after)&candidates.keys()=={-13298,-12805}
    pops={k:(G-346-d)%365 for k,d in candidates.items()}
    assert {k for k,p in pops.items() if 69<=p<=72}=={-13298} and pops[-13298]==72
    assert not any(p in (70,71) for p in pops.values())
    assert [int(w['gap4_computed']) for w in result('bbw_targets') if w['gap4_computed']]==[177,178,147,177]
    assert sum(int(w['haab_agrees']) for w in result('bbw_table5'))==13
    print('Checked 601 catalog windows, nine assigned matches and the seasonal discriminator.')


def catalog():
    def load(suffix,name):
        source=[*read('data/catalog/'+suffix),*read(name)]
        start=min(int(w['k']) for w in source)
        n=max(int(w['k']) for w in source)-start+1
        assert {int(w['number']) for w in source}==set(range(1,len(source)+1))
        bits=0
        for w in source:
            if suffix=='LE' and w['type'].startswith('N'):continue
            bits|=1<<(int(w['k'])-start)
        return start,n,bits
    def exact(b,n):
        hits=b & b>>6 & b>>12 & b>>18 & b>>24
        return hits & ~(b<<6 | b>>30) & ((1<<(n-30))-64)
    _,size,solar=load('SE','data/restarts/eclipses')
    assert solar.bit_count()==11898 and not exact(solar,size)
    start,n,bits=load('LE','data/roles/lunar')
    five=exact(bits,n)
    assert bits.bit_count()==7686 and five.bit_count()==330
    selected=(five>>76 & five>>211) & ((1<<(n-405))-1)
    origins={start+j for j in range(n-405) if (selected>>j)&1}
    assert len(origins)==120
    assert origins=={int(w['origin_k']) for w in result('catalog_origins')
                     if (w['sample'],w['target'])==('all','umbral')}
    assert (selected & bits>>23).bit_count()==2
    assert {a for a in origins if (bits>>(a+23-start))&1}=={-28446,-28223}
    assert [(selected & selected>>delta).bit_count() for delta in RULES]==[62,36,0]
    assert [(int(w['repeated_core']),int(w['repeated_exact'])) for w in result('catalog_returns')
            if w['sample']=='all']==[(113,62),(95,36),(108,0)]
    table={int(w['lunation']) for w in read('data/stations') if w['class_fig1']=='I'}
    for rule in RULES:
        alerts={offset+m for offset in range(0,810,rule) for m in table if 406<=offset+m<=810}
        mask=sum(1<<m for m in alerts)
        pairs=sum((mask & bits>>(a-start)).bit_count() for a in origins)
        union=0
        for a in origins:
            union|=mask<<(a-start)
        w=next(x for x in result('catalog_transfer') if x['sample']=='all' and
               x['list']=='base55' and int(x['rule'])==rule)
        assert [int(w[q]) for q in ('hits','warnings','union_hits','union_warnings')]==[
            pairs,len(alerts)*len(origins),(bits&union).bit_count(),union.bit_count()]
    print('Bit sets confirm the full catalog, both exceptions, return counts and later coverage.')

def handoff():
    solar={int(w['k']) for w in read('data/restarts/eclipses')}
    lunations=list(read('data/restarts/new_moons'))
    civil={}
    for w in lunations:
        t=int(w['ut'][:2])*60+int(w['ut'][3:])
        civil[int(w['k'])]=jdn(w['date'])-int(t<(89+8/60+31.2/3600)*4)
    assert day(civil[A])==(12,8) and day(civil[A+23])==(2,7)
    assert civil[A+23]-civil[A]==679 and A in solar and A+23 not in solar
    assert A+23 not in {int(w['k']) for w in read('data/catalog/SE')}
    v={int(w['k']):w for w in read('results/roles/transfer_lunar_sky') if w['site']=='Copan'}
    lunar={k for k,w in v.items() if any(float(w[f])>0 for f in ('start','early','greatest','late','end'))}
    assert int(v[A+23]['local_jdn'])-civil[A+23]==16
    # Classify staggered chains one residue class at a time, without assuming a run start.
    fives=set()
    for j in range(6):
        a=sorted(k for k in lunar if k%6==j)
        cuts=[0]+[i+1 for i in range(len(a)-1) if a[i+1]!=a[i]+6]+[len(a)]
        for x,y in zip(cuts,cuts[1:]):
            if y-x==5 and a[x]-6>=min(civil) and a[y-1]+6<max(civil):fives.add(a[x])
    assert len(fives)==31 and A+76 in fives and not (fives & {x+135 for x in fives})
    assert {k-A for k in lunar if 205<=k-A<=241}=={205,211,217,235}
    assert [sum(x+gap in fives for x in fives) for gap in (*RULES,669)]==[0,0,4,14]
    trial=[w for w in result('handoff_checks') if w['magnitude']=='0']
    assert len(trial)==225 and all(w['at23']==w['first5']=='1' and w['second5']=='0' for w in trial)
    names={int(z['lunation']):w for z,w in zip(read('data/stations'),read('data/evidence/guthe_1921'),strict=True)}
    matches=[]
    for start,offset in product(sorted(fives),(76,211)):
        for add in RUN:
            w=names[offset+add]
            c=int(w['coefficient_edited'])
            signs='Imix Ik Akbal Kan Chicchan Cimi Manik Lamat Muluc Oc Chuen Eb Ben Ix Men Cib Caban Eznab Cauac Ahau'.split()
            s=signs.index(w['sign_edited'].replace('Enzab','Eznab'))+1
            allowed={((c+i-1)%13+1,(s+i-1)%20+1) for i in range(3)}
            k=start+add
            if not {day(civil[k]),day(int(v[k]['local_jdn'])-15)}<=allowed:break
        else:matches.append(start-offset)
    assert matches==[-15300,A] and set(matches)&solar=={A}
    assert (A+1509)==-11766
    # Reachable launch dates by repeated closure under every allowed addition.
    for rules,expected in [((223,358),set()),((405,),set()),(RULES,{71})]:
        reachable={0}
        for m in range(1509):
            if m in reachable:reachable.update(m+r for r in rules if m+r<1509)
        issuers={1509-b for b in reachable if 1509-b in names}
        assert issuers==expected
    print('Checked the Copán offsets, the 926 alignment, its failed second chain and September 1048.')


def compare():
    hits={int(w['k']) for w in read('results/evidence/sky') if w['site'] in ('Uxmal','Tulum','Chichen','Cozumel')
          and (w['curve'],w['horizon'],w['overlap'])==('S5','3','1') and '1151'<=w['date'][:4]<='1500'}
    pool={int(w['k']) for w in read('data/restarts/new_moons') if '1151'<=w['date'][:4]<='1500'}
    ref={int(w['lunation']) for w in read('data/stations') if w['class_fig1']=='I'}
    assert len(hits)==127 and len(pool)==4329
    rows=list(result('handoff_choices'))
    assert len(rows)==45*4*3
    selected=[w for w in rows if w['list']=='base55']
    for w in selected:
        a,step=int(w['origin']),int(w['rule'])
        t={k+m for k in range(a,max(pool)+1,step) for m in ref}&pool
        assert len(t)==int(w['warnings']) and len(t&hits)==int(w['hits'])
    assert Counter(w['rule'] for w in selected if w['best_both']=='1')=={'223':24,'358':7,'405':14}
    assert [int(w['hits']) for w in selected if w['selected']=='1']==[17,81,90]
    print('Replayed all 135 reference forecasts from the 45 possible starting points.')


if __name__=='__main__':
    if not __debug__:raise RuntimeError('Run without -O to enable the checks.')
    combinations()
    madrid()
    catalog()
    handoff()
    compare()

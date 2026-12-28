"""Check stored results, NASA reference values and sampling stability."""
from pathlib import Path
from tempfile import TemporaryDirectory
import csv
from decimal import Decimal
from hashlib import sha256
from itertools import pairwise,product
import sys
import pilot as e
import transfer

def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))

def station65():
    """Check the three quantities independently, using only bundled inputs."""
    def count(value):
        return sum(int(v)*scale for v,scale in zip(reversed(value.split('.')),
                   (1,20,360,7200,144000)))
    a=read(e.DATA/'monuments/neighbors.csv')[0]
    m,n,t=read(e.DATA/'monuments/stelae.csv')[:3]
    assert [w['id'] for w in (a,m,n,t)]==list('AMNT')
    assert (int(a['A_days']),int(a['c_trial']),int(n['coefficient']))==(29,6,1)
    early=read(e.DATA/'correction/inscriptions.csv')[35]
    old=read(e.DATA/'correction/teeple.csv')
    assert (early['site'],early['monument'],early['age_code'])==('Copan','Stela 13','5D')
    assert early['long_count']==old[31]['long_count'] and n['lc']==old[90]['long_count']
    assert count(n['lc'])-count(early['long_count'])==9*4400==39600
    # In the 39-group layout, one period separates the folded arc from
    # the full A-to-N span. A's sixth moon still has its 29 days to run.
    span=count(n['lc'])-int(n['age_test'])-count(a['lc'])+int(a['age_trial'])
    minimum=10*177+148
    ceiling=span-6586-(29+6*148+9*177)
    assert span==11014 and minimum==ceiling==1918
    assert count(n['lc'])-int(n['age_test'])-count(m['lc'])+int(m['age_test'])+117==minimum
    # Independently enumerate the admissible segment totals for this layout.
    heads=[]
    for ordinal,length in [(5,30),(1,30),(6,30),(6,29)]:
        heads.append({(sum(w),sum(w[:ordinal-1])) for w in product((29,30),repeat=6)
                      if w[ordinal-1]==length and sum(w) in (177,178)})
    dates=[count(r['lc'])-int(r['age_test']) for r in (m,n,t)]+[
           count(a['lc'])-int(a['age_trial'])+2*6586]
    alternatives=set()
    for parts in product(*heads):
        ends=[d-x[1] for d,x in zip(dates,parts)]
        arcs=tuple(j-i for i,j in pairwise(ends+[ends[0]+6586]))
        if all(h+u*148+v*177<=dt<=h+u*148+v*178 for dt,(h,_),u,v in
               zip(arcs,parts,(1,1,3,6),(9,2,4,9))):
            alternatives.add(arcs)
    assert len(alternatives)==4 and {x[0] for x in alternatives}=={minimum}
    # Read the individual digits and the reported transcription separately.
    d54=next(w for w in read(e.DATA/'roles/registers.csv') if w['column']=='11')
    written=count(d54['upper'])
    assert d54['upper']=='5.5.19' and count(d54['lower'])==177
    stations=read(e.DATA/'stations.csv')
    assert stations[10]==dict(column='11',page='54a',days_fig1=str(written),
                               lunation='65',class_fig1='C')
    guthe=read(e.DATA/'evidence/guthe_1921.csv')
    upper={int(s['lunation']):int(w['upper_raw']) for s,w in zip(stations,guthe,strict=True)
           if w['upper_raw'].isdigit()}
    assert upper[41]-upper[29]==355 and upper[41]-upper[35]==178
    assert upper[53]+2*177==written==upper[76]-177-148==upper[65]==1919
    assert upper[200]-upper[135]==upper[335]-upper[270]==written
    w=guthe[10]
    assert (w['coefficient_raw'],w['sign_raw'],w['coefficient_edited'],w['sign_edited'])==(
        '6','Cib','6','Cimi')
    assert [d for d in range(260) if d%13==0 and d%20==10]==[130]
    # Historical Julian civil dates of greatest eclipse, using the TT catalog.
    def julian(date):
        y,mo,d=map(int,date.split('-'))
        a=(14-mo)//12
        y+=4800-a
        return d+(153*(mo+12*a-3)+2)//5+365*y+y//4-32083
    dates=('1043-06-09','1048-09-10')
    events={r['date']:r for r in read(e.DATA/'nasa.csv')}
    catalog={r['date']:r['k'] for r in read(e.DATA/'restarts/eclipses.csv')}
    assert all(catalog[d]==events[d]['k'] and julian(d)==int(float(events[d]['jd_tt'])+0.5)
               for d in dates)
    u,v=(events[d] for d in dates)
    days=julian(dates[1])-julian(dates[0])
    elapsed=Decimal(v['jd_tt'])-Decimal(u['jd_tt'])
    assert int(v['k'])-int(u['k'])==65 and days==written+1==1920
    assert elapsed==Decimal('1919.960333')
    # With day zero at 11 Manik, the edited first day precedes 7 Manik.
    assert (10+written)%13+1==6 and written%20==19
    assert (10+days)%13+1==7 and days%20==0
    return minimum,written,days,elapsed,alternatives


def check_station65():
    for line in (e.ROOT/'station65_inputs.sha256').read_text().splitlines():
        expected,path=line.split()
        assert sha256((e.ROOT/path).read_bytes()).hexdigest()==expected,path
    modeled,written,days,tt,options=station65()
    out=e.OUT/'correction'
    assert options=={tuple(int(r[k]) for k in ('M_to_N','N_to_T','T_to_A','A_to_M'))
                     for r in read(out/'arc_options.csv')}
    fits=[r for r in read(out/'reconstructions.csv') if r['rule']=='normal'
          and r['test']=='omit_65' and r['register'] in ('upper','first')]
    assert len(fits)==2 and all(r['d65']==str(written) and r['optimal_paths']=='1' for r in fits)
    assert any(r['period_days']=='6586' and r['target']=='fig_to_100' and r['fit']=='20'
               for r in read(out/'orders_38.csv'))
    print(f'OK. Station 65 | Copan model {modeled:,} | D54a {written:,} | '
          f'Julian date difference {days:,} | elapsed TT {tt:,} days.')



def test():
    check_station65()
    assert e.overlap(1,1,2)==0 and e.overlap(1,.5,0)==.25 and e.overlap(1,2,0)==1
    s,events=e.load()
    assert [s[m][1] for m in (164,235,252,299,340,387)]==[4843,6940,7442,8829,10040,11428]
    uniform={round(i*405/69) for i in range(1,70)}
    assert len(uniform & s.keys())==61 and all(s[k][2]=='C' for k in s.keys()-uniform)
    out=e.OUT
    with TemporaryDirectory() as d:
        e.OUT=Path(d)
        try:
            e.run(step=15)
            transfer.run(step=30)
            assert {f.name for f in out.glob('*.csv')}=={f.name for f in e.OUT.glob('*.csv')}
            for file in out.glob('*.csv'):
                if file.name!='visibility.csv':
                    assert file.read_bytes()==(e.OUT/file.name).read_bytes(),file.name
            def flags(folder):
                return {(r['k'],r['site'],r['dt_scenario'],r['horizon_deg']):
                         tuple(r[x] for x in ['local_jdn']+e.RULES)
                         for r in read(folder/'visibility.csv')}
            assert flags(e.OUT)==flags(out)
        finally: e.OUT=out
    res=read(out/'summary.csv')
    assert len(res)==192
    for r in res:
        n=lambda key:int(r[key])
        assert n('local')+n('network_only')==n('network')==n('I')+n('C')==69-n('unmatched')
        assert n('network')-n('dresden_exclusive')==n('regular_hits')-n('regular_exclusive')
        assert n('network_events')==n('network')+n('missed')
    v={(r['nasa_date'],r['site']):r for r in read(out/'visibility.csv')
       if r['dt_scenario']==r['horizon_deg']=='0' and float(r['altitude'])>1}
    ref=read(e.DATA/'jsex_reference.csv')
    assert len(v)==len(ref)==131
    for r in ref:
        p=v[r['nasa_date'],r['site']]
        for field,tol in [('magnitude',.00001),('area',.00051),('altitude',.04)]:
            assert abs(float(r[field])-float(p[field]))<tol,(r,p)
    # Recompute from event and anchor lists rather than the aggregate counts.
    ev={int(r['k']) for r in read(out/'transfer_visibility.csv') if
        r['curve']=='S5' and r['longitude_shift']=='0' and r['horizon_deg']=='3'}
    starts=read(out/'transfer_anchors.csv')
    assert len(starts)==749
    for r in starts:
        k=int(r['k'])
        targets={j-k for j in ev if k<j<=k+405}
        assert len(targets)==int(r['events'])
        assert len(targets & s.keys())==int(r['dresden'])
        assert len(targets & uniform)==int(r['regular'])
    assert sum(int(r['dresden'])-int(r['regular']) for r in starts)==-184
    assert all(int(r['dresden_exclusive'])==int(r['regular_exclusive'])==0 for r in res)
    print('OK. Transfer test, 749 anchors, 120 vs 30 s steps.')
    print('OK. Supplement, six corrections, 192 scenarios, 131 JSEX checks, 120 vs 15 s steps.')

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Run without -O')
    if sys.argv[1:]==['--station65']:check_station65()
    elif sys.argv[1:]:raise SystemExit('Usage: python3 -B verify.py [--station65]')
    else:test()

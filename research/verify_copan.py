"""Offline audit using original Horizons altitudes and direct modular counting."""
from collections import Counter
import csv
from hashlib import sha256
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / 'results' / 'roles'
DATA = ROOT / 'data' / 'roles' / 'copan'
FIRST, LO, LAST = -21010, -17303, -14813
RULES = (223, 358, 405)


def rows(name, folder=RESULTS):
    with (folder / (name + '.csv')).open() as f:
        return list(csv.DictReader(f))


def verify_sky():
    raw = {(int(r['k']), int(r['point'])): float(r['altitude']) for r in rows('moon', DATA)}
    sky = rows('copan_sky')
    assert len(sky) == len(raw) == 3920
    assert max(abs(float(r['jpl']) - raw[int(r['k']), int(r['point'])]) for r in sky) < .0001
    direct = {int(r['k']) for r in sky if r['tt'][:4] <= '0600'
              and raw[int(r['k']), int(r['point'])] > 0}
    connected = [k for k in direct if k - 88 in direct or k + 88 in direct]
    edges = sum(k + 88 in direct for k in direct)
    actual = len(direct), edges, len(connected) - edges, len(direct) - len(connected)
    jpl, = [r for r in rows('copan_families') if (r['rotation'], r['samples'], r['horizon'], r['cutoff'])
            == ('JPL', 'any', '0', 'year_end')]
    assert actual == tuple(int(jpl[k]) for k in ('events','links','families','isolated')) == (284,168,69,47)
    lunar = {int(r['k']) for r in sky if float(r['nasa']) > 0}
    solar = {int(r['k']) for r in rows('copan_solar') if r['rotation'] == 'NASA' and r['horizon'] == '0'}
    source = rows('copan_table6')
    catalog = {int(r['k_by_date'] or r['k_by_total']) for r in source}
    assert len(catalog) == len(source) == 27 and len(catalog & lunar) == 25
    assert {k-FIRST for k in catalog-lunar} == {146, 276}
    assert {k-FIRST for k in lunar-catalog if k <= FIRST+428} == {299, 311, 346}
    return {'lunar': lunar, 'solar': solar}


def verify_windows(lunar, connectors, full):
    linked = {m for m in connectors if m+88 in full or m-88 in full}
    assert linked == {23,111,158,246,293,381}
    starts = sorted(k for k in lunar if k+405 <= LAST)
    matches = {k:{m for m in connectors if k+m in lunar} for k in starts}
    exact = [a for a,c in matches.items() if c == linked-{23}]
    assert len(starts) == 430 and exact == [FIRST, FIRST+669]
    assert sum(23 in c for c in matches.values()) == 84
    assert sum(len(c & linked) >= 5 for c in matches.values()) == 30
    assert sum(len(c) >= 5 and c <= linked for c in matches.values()) == 17
    assert sum(c >= linked for c in matches.values()) == 5
    pairs = rows('copan_day_pairs')
    m23 = [r for r in pairs if r['month']=='23' and r['full_405']=='1']
    assert len(m23)==84 and sum(r['elapsed']=='679' for r in m23)==54
    end, = [r for r in pairs if r['month']=='65' and r['last_local']=='0793-05-29']
    assert (end['first_local'], end['elapsed'], end['end_584286']) == ('0788-02-25','1920','13 Kan')
    links = [(m, m+88) for m in full if m+88 in full]
    n = first = 0
    for triple in combinations(links,3):
        selected = set().union(*triple)
        if len(selected) == 6:
            n += 1
            first += sum(FIRST+m in lunar for m in selected) >= 5
    ref = rows('copan_link_controls')
    assert n == len(ref) == 12085
    assert first == sum(int(r['at_first'])>=5 for r in ref) == 651
    assert sum(int(r['at_least5'])>=30 for r in ref)==7160


def verify_forecasts(events, base, connectors):
    # The first possible test month lies >405 months after every start.
    # For a retained fixed table every warning is thus a complete residue class.
    records = rows('copan_all_origins')
    assert len(records) == 2*(LO-405-FIRST)
    late = set(range(LO, LAST+1))
    counts = {(target,h):Counter(k%h for k in pool & late) for target,pool in events.items() for h in RULES}
    total = {h:Counter(k%h for k in late) for h in RULES}
    verified = set()
    for r in records:
        t, a = r['target'], int(r['origin'])
        assert FIRST <= a < LO-405 and (t,a) not in verified
        verified.add((t,a))
        for typ,pool in events.items():
            assert int(r[typ+'_origin']) == int(a in pool)
        for h in RULES:
            choices = {(a+m)%h for m in base}
            hit = sum(counts[t,h][q] for q in choices)
            warn = sum(total[h][q] for q in choices)
            assert (hit, warn) == (int(r['hits_'+str(h)]), int(r['warnings_'+str(h)]))
    changes = rows('copan_added')
    for r in changes:
        h,m,t = int(r['rule']),int(r['month']),r['target']
        extra = {k for k in late if (k-FIRST-m)%h==0 and (k-FIRST)%h not in {u%h for u in base}}
        assert len(extra) == int(r['added_warning_months'])
        assert (extra & events[t]) == set(map(int, r['matched_k'].split()))
    # Compare every subset using distinct residues. No forecast bitsets are used.
    masks = {(r['target'],int(r['a']),int(r['b'])):r for r in rows('copan_masks')}
    for t in events:
        values = {p:[] for p in combinations(RULES,2)}
        for n in range(len(connectors)+1):
            for subset in combinations(connectors,n):
                score = {}
                for h in RULES:
                    idx = {(FIRST+m)%h for m in base.union(subset)}
                    score[h] = sum(counts[t,h][i] for i in idx), sum(total[h][i] for i in idx)
                for a,b in values:
                    (x,u),(y,v) = score[a],score[b]
                    values[a,b].append((x-y,x*v-y*u))
        for (a,b),v in values.items():
            r = masks[t,a,b]
            assert len(v) == int(r['paired']) == 16384
            assert sum(x>0 and q>0 for x,q in v) == int(r['both'])
            assert sum(x>0 for x,_ in v) == int(r['more'])
            assert sum(q>0 for _,q in v) == int(r['higher_rate'])
            assert (min(v)[0],max(v)[0]) == (int(r['min_gain']),int(r['max_gain']))


def verify_endpoints(events):
    """Recover the published sample from dates and groups, not the forecast code."""
    from prepare_restarts import jdn
    src = rows('table7', DATA)
    extracted = rows('endpoints_audit')
    assert len(src)==len(extracted)==140
    total,prev_day=0,None
    t23=[]
    for raw,parsed in zip(src,extracted):
        total+=int(raw['interval'])
        assert total==6*int(raw['sixes'])+5*int(raw['fives'])==int(parsed['months'])
        use=raw['printed_date'].replace('.','')
        d=jdn(f'0{use[-3:]}-{use[2:4]}-{use[:2]}')
        if raw['interval']=='23':
            t23.append(d-prev_day)
        prev_day=d
    assert total==6197 and t23==[679]*5
    assert sum(int(w['interval'])==53 for w in src)==21
    pub={FIRST+6*int(w['sixes'])+5*int(w['fives']) for w in src}
    goal={k for k in pub if k>=LO}
    assert len(goal)==56 and goal<=events['lunar']
    register=rows('register')
    base={int(r['month']) for r in register if r['fig1_class']=='I'}
    band5=(base-{106,194,241,329,376}) | {23,158,246,293,381}
    sets={'base55':base,'band5':band5,'band6':band5-{59}|{111},'all69':{int(r['month']) for r in register}}
    for r in rows('endpoints_forecasts'):
        a,step=int(r['origin']),int(r['model'])
        pred={k for m in sets[r['selection']] for k in range(a+m,LAST+1,step) if k>=LO}
        assert (len(pred),len(goal & pred))==(int(r['warnings']),int(r['hits']))
    test=FIRST+2500
    selected={k-test for k in events['lunar'] if test<k<=test+405}
    assert len(selected)==36 and selected-base=={23,158,246,293,381}
    assert selected<=band5 and len((sets['band6'] & selected))==36
    assert {test+m for m in [23,76,117,158,211,246,293,340,381,428,481]}<=pub
    return sets


def verify_transfer(sets):
    """Reconstruct temporal projections by forward expansion on the saved sky."""
    from restarts import window
    records=rows('transfer_lunar_sky')
    copan=[r for r in records if r['site']=='Copan']
    assert len(copan)==2480 and len(records)==5*len(copan)
    assert sum(int(x['rows']) for x in rows('late_requests',DATA) if x['position']=='geo')==8480
    assert max(float(x['copan_direct_max_error']) for x in copan)<.0001
    points=('start','early','greatest','late','end')
    opportunities={name:{int(w['k']) for w in copan if max(float(w[q]) for q in times)>h}
                   for name,times,h in [('any0',points,0),('any3',points,3),('greatest0',['greatest'],0)]}
    limits={t:window(t) for t in ('0803-1150','1151-1500','1501-1900')}
    for w in rows('transfer_lunar_scores'):
        lo,hi=limits[w['period']]
        hi=min(hi,-1226)
        k,j=int(w['origin_k']),int(w['rule'])
        active=sets[w['selection']]
        predicted={i for m in active for i in range(k+m,hi+1,j) if i>=lo}
        count=len(predicted & opportunities[w['sample']])
        assert (count,len(predicted))==(int(w['hits']),int(w['warnings']))
    active=opportunities['any0']
    for period,start,end,n in [('0301-0802',FIRST,LAST,430),('0803-1900',limits['0803-1150'][0],-1226,1018)]:
        starts=sorted(k for k in active if start<=k<=end-405)
        assert len(starts)==n
        local={k:{m for m in range(1,406) if k+m in active} for k in starts}
        for name,months in sets.items():
            heads={m for m in months if (m-7)%405+1 not in months}
            assert len(heads)==9
            matched={k for k,seen in local.items() if heads<=seen<=months}
            record,=[w for w in rows('transfer_lunar_shapes') if w['period']==period and
                     (w['site'],w['sample'],w['end'],w['selection'])==('Copan','any0','first',name)]
            assert matched==set(map(int,record['origins_k'].split()))
            expected={('0301-0802','band5'):{FIRST+2500},('0803-1900','base55'):{-10059,-9390}}
            assert matched==expected.get((period,name),set())


def run():
    for name in ('copan_protocol','copan_transfer','copan_inputs','endpoint_protocol','endpoint_inputs',
                 'copan503_protocol','lunar_transfer_protocol','lunar_transfer_inputs'):
        for entry in (ROOT/(name+'.sha256')).read_text().splitlines():
            digest,path = entry.split()
            assert sha256((ROOT/path).read_bytes()).hexdigest()==digest
    base = {int(r['month']) for r in rows('register') if r['fig1_class']=='I'}
    connectors = {int(r['month']) for r in rows('register') if r['fig1_class']=='C'}
    assert len(base)==55 and len(connectors)==14
    events = verify_sky()
    sets=verify_endpoints(events)
    verify_transfer(sets)
    verify_windows(events['lunar'],connectors,base | connectors)
    verify_forecasts(events,base,connectors)
    print('Copán checked from direct altitudes and residues. 19,812 fixed forecasts and 16,384 readings per target at 301.')


if __name__ == '__main__':
    run()

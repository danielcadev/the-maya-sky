"""Independent counting checks, dynamic programming and finer solar scans."""
from collections import Counter, defaultdict
from itertools import accumulate
from math import comb
import csv
import pilot as p
import restarts as r
import orders
from diagnostics import read

S={m for m,(_,_,c) in r.STATIONS.items() if c=='I'}


def sky_checks():
    later=read('local_sky')
    early=read('early_sky')
    expected={(int(w['k']),w['date'],w['curve'],int(w['horizon']),w['site'],
               int(w['local_jdn']),int(w['half_area'])) for w in later}
    fine=r.local_sky(step=30)
    assert expected=={(*w[:5],*w[-2:]) for w in fine}
    actual={(int(w['k']),w['date'],w['site'],int(w['local_jdn']),
             int(w['half_area']),int(w['linear_area']),int(w['linear_magnitude'])) for w in early}
    old=list(orders.geometry(step=30))
    assert actual=={(*w[:3],*w[-4:]) for w in old}
    with (p.OUT/'transfer_visibility.csv').open() as f:
        prior={(w['k'],w['curve'],w['horizon_deg'],w['site']) for w in csv.DictReader(f)
               if w['longitude_shift']=='0'}
    assert prior=={(w['k'],w['curve'],w['horizon'],w['site']) for w in later if w['date'][:4]<='1500'}
    ref={(date,site):[float(x) for x in values] for date,site,*values in p.rows('restarts/jsex_reference.csv')}
    got={(w['date'],w['site']):[float(w[x]) for x in ['magnitude','altitude','area']]
         for w in later if w['curve']=='NASA' and float(w['altitude'])>4}
    assert len(ref)==914 and got.keys()==ref.keys()
    diffs=[max(abs(got[k][i]-ref[k][i]) for k in ref) for i in range(3)]
    assert all(x<y for x,y in zip(diffs,[.00001,.04,.00051]))
    print('Sky sets and local dates stable at 30 s. 914 JSEX checks. Max errors',diffs)
    return fine,old


def sources():
    assert r.jdn('2000-01-01')==2451545 and r.jdn('1582-10-15')-r.jdn('1582-10-04')==1
    assert len(r.MONTHS)==19789 and len(r.ECLIPSES)==3796
    assert all(b==a+1 for a,b in zip(r.MONTHS,list(r.MONTHS)[1:]))
    assert all(abs(r.jdn(r.MONTHS[k])-r.jdn(d))<=1 for k,d in r.ECLIPSES.items())
    elements=list(r.catalog_elements())
    assert len(elements)==3796 and {k for k,d,e in elements}==r.ECLIPSES.keys()
    assert not any(int(w['difference']) for w in read('world_snapshot'))
    cols=read('figure9_columns')
    items=read('figure9_evidence')
    assert len(cols)==111 and len(items)==684
    f9=set()
    for year,end in r.STARTS.items():
        panel=[w for w in cols if int(w['panel'])==year]
        for w in reversed(panel):
            assert end==int(w['derived_k'])
            end-=int(w['gap'] or 0)
    for w in items:
        k=int(w['origin_k'])+int(w['month'])
        assert r.ECLIPSES[k]==w['eclipse_TD']
        f9.add(k)
    solar={r.jdn(date):k for k,date in r.ECLIPSES.items()}
    dates=[v for row in p.rows('restarts/figure2_columns.csv') for v in row if v]
    f2={solar[t] for d in dates for t in range(r.jdn(d)-1,r.jdn(d)+2) if t in solar}
    exact={r.LOOKUP[d] for d in dates if d in r.LOOKUP}
    assert (len(dates),len(set(dates)),len(f2),len(f9),len(f2&f9))==(145,142,141,145,138)
    assert {w['printed'] for w in read('figure2_audit') if w['accepted']=='0'}=={'0880-03-25'}
    for name,ks in [('fig2',f2),('fig9',f9)]:
        assert ks=={int(w['k']) for w in read('source_delta') if w[name]=='1'}
    assert {d for d in dates if d[:4]>='1043'}==set((p.DATA/'fig2.txt').read_text().split())
    return {'fig2':f2,'fig9':f9,'fig2_exact':exact,'union':f2|f9,'intersection':f2&f9}


def residues(gaps,stations,policy):
    # Fold each column into the complete cycle, avoiding chronological propagation.
    result=Counter()
    for start,g in zip(accumulate(gaps,initial=0),gaps):
        for m in stations:
            if policy=='retain' or m<=g:
                result[(start+m)%sum(gaps)]+=1
    return result


def monthly(sky,lists):
    targets=defaultdict(set)
    for k,d,curve,h,site,mag,area,alt,local,half in sky:
        if curve=='NASA':
            targets[r.MAIN if d<'1501' else r.LATE,'NASA'].add(k)
        elif h==3:
            targets[r.MAIN,'primary'].add(k)
            targets[r.MAIN,site].add(k)
            if half:
                targets[r.MAIN,'area50'].add(k)
        else:
            targets[r.MAIN,'horizon'+str(h)].add(k)
    spans={label:{k for k,d in r.MONTHS.items() if label[:4]<=d[:4]<=label[-4:]}
           for label in [r.EARLY,r.MAIN,r.LATE]}
    for label in (r.MAIN,r.LATE):
        targets[label,'world']=spans[label]&r.ECLIPSES.keys()
    for name,values in lists.items():
        targets[r.EARLY,name]=values&spans[r.EARLY]
    assert len(spans[r.MAIN])==4329 and len(targets[r.MAIN,'primary'])==127
    panels={}
    for period,months in spans.items():
        for start,k in r.STARTS.items():
            for mask,stations in [('intended',S),('all',set(r.STATIONS))]:
                for policy in r.POLICIES:
                    group={}
                    for rule,gaps in r.RULES.items():
                        counts=residues(gaps,stations,policy)
                        group[rule]=Counter({i:counts[(i-k)%sum(gaps)] for i in months if (i-k)%sum(gaps) in counts})
                    panels[period,str(start),mask,policy]=group
    lookup={}
    for w in read('scores'):
        period,target,start,mask,policy,rule=list(w.values())[:6]
        group=panels[period,start,mask,policy]
        counts=group[rule]
        events=targets[period,target]
        hits=counts.keys() & events
        budget=min(len(a) for a in group.values())
        assert [int(w[x]) for x in ('events','issued','duplicates','warnings','hits','missed','unmatched','budget')]==[
            len(events),counts.total(),counts.total()-len(counts),len(counts),len(hits),
            len(events-hits),len(counts)-len(hits),budget]
        assert abs(float(w['expected_at_budget'])-budget*len(hits)/len(counts))<.000001
        lookup[period,target,start,mask,policy,rule]=hits
    assert len(lookup)==len(targets)*4*4*8==2176
    for w in read('pairs'):
        head=tuple(list(w.values())[:5])
        x=lookup[head+(w['A'],)]
        y=lookup[head+(w['B'],)]
        assert (len(x-y),len(y-x),len(x&y))==tuple(int(w[z]) for z in ('only_A','only_B','both'))
    for w in read('phase_test'):
        head=tuple(list(w.values())[:5])
        seen=[lookup[head+(rule,)] for rule in r.MIX]
        assert len(set.union(*seen)-set.intersection(*seen))==int(w['informative_events'])
        assert len(set(map(frozenset,seen)))==int(w['distinct_capture_sets'])
        if w['mask']=='intended':
            assert 1+sum(a!=b for a,b in zip(seen,seen[1:]))==int(w['distinct_capture_sets'])
    for policy in r.POLICIES:
        periodic=[set(residues(gaps,S,policy)) for gaps in r.MIX.values()]
        n=227 if policy=='retain' else 221
        assert all(len(v)==n for v in periodic)
        assert len(set.union(*periodic))==n+4 and len(set.intersection(*periodic))==n-4
        for i,(a,b) in enumerate(zip(periodic,periodic[1:])):
            assert a-b=={563+358*i}
            assert b-a=={((734 if policy=='retain' else 241)+358*i)%1655}
    print('Residue arithmetic verified 2,176 rows, pairwise event sets and all phase boundaries.')


def daily(sky):
    targets=defaultdict(set)
    for k,d,curve,h,site,mag,area,alt,local,half in sky:
        if curve=='S5' and h==3:
            targets[k].add(local)
    lo,hi=r.window(r.MAIN)
    lookup={}
    for year,k0 in r.STARTS.items():
        j0=r.jdn(r.ECLIPSES[k0])
        assert lo>k0+405
        for clock in r.CLOCKS:
            for rule,gaps in r.RULES.items():
                base=k0
                day=j0
                centers={pol:defaultdict(set) for pol in r.POLICIES}
                i=0
                while base<hi:
                    g=gaps[i%len(gaps)]
                    step={223:6585,358:10572,405:11960}[g] if clock=='rounded' else r.STATIONS[g][1]
                    for m in S:
                        k=base+m
                        if not lo<=k<=hi:
                            continue
                        t=day+(step if m==g else r.STATIONS[m][1])
                        if clock=='mean':
                            t=j0+round((k-k0)*29.53059)
                        centers['retain'][k].add(t)
                        if m<=g:
                            centers['replace'][k].add(t)
                    day+=step
                    base+=g
                    i+=1
                for policy,months in centers.items():
                    for shift in (-1,0,1):
                        for tol in (0,1,2):
                            emitted={j+shift+a for js in months.values() for j in js for a in range(-tol,tol+1)}
                            matched=sum(any(abs(d-j-shift)<=tol for d in targets[k] for j in months[k])
                                        for k in months.keys()&targets.keys())
                            lookup[str(year),policy,clock,rule,str(shift),str(tol)]=(len(emitted),matched)
    for w in read('daily'):
        assert lookup.pop(tuple(list(w.values())[:6]))==(int(w['unique_warning_days']),int(w['day_hits']))
    assert not lookup
    print('Daily centers and distinct civil-day costs agree across all 1,728 conditions.')


def path_distribution(year,policy,family,events):
    """Count histories by elapsed steps and already missed events, with no bit masks."""
    start=r.STARTS[year]-8275
    states=Counter({(0,0,frozenset()):1})
    for i in range(25):
        nxt=Counter()
        for (used,previous,missed),multiplicity in states.items():
            origin=start+223*used+358*(i-used)
            for g in (358,223):
                short=used+(g==223)
                if short>5 or i+1-short>20:
                    continue
                if family=='blocks' and (i+1)%5==0 and short!=(i+1)//5:
                    continue
                lost=set()
                for k in events:
                    d=k-origin
                    if not 0<d<=g:
                        continue
                    hit=d in S
                    if previous and d+previous<=405:
                        old=d+previous in S
                        if policy=='retain':
                            hit=hit or old
                        elif policy=='agree':
                            hit=hit and old
                    if not hit:
                        lost.add(k)
                nxt[short,g,missed|lost]+=multiplicity
        states=nxt
    assert states.total()==(comb(25,5) if family=='free' else 3125)
    return states


def order_checks(old,lists):
    lists={k:v for k,v in lists.items() if k!='fig2_exact'}
    lists.update({'S5':{w[0] for w in old},'linear_area':{w[0] for w in old if w[-2]},
                  'linear_magnitude':{w[0] for w in old if w[-1]}})
    hist=Counter()
    frequencies={}
    for year,end in r.STARTS.items():
        all_events={k for k in set.union(*lists.values()) if end-8275<k<end}
        for policy in orders.POLICIES:
            for family in ['free','blocks','periodic']:
                if family=='periodic':
                    dist=Counter()
                    for gaps in r.MIX.values():
                        origins=list(accumulate(gaps*5,initial=end-8275))[:-1]
                        misses=set()
                        for k in all_events:
                            within=[k-a in S for a in origins if 0<k-a<=405]
                            result={'retain':any(within),'replace':within[-1],'agree':all(within)}
                            if not result[policy]:
                                misses.add(k)
                        dist[5,gaps[-1],frozenset(misses)]+=1
                else:
                    dist=path_distribution(year,policy,family,all_events)
                for k in all_events:
                    frequencies[year,policy,family,k]=sum(n for (_,_,loss),n in dist.items() if k not in loss)
                for name,ks in lists.items():
                    targets=ks&all_events
                    for (_,last,missed),n in dist.items():
                        hist[year,name,policy,family,last,len(targets-missed)]+=n
    for w in read('order_histogram'):
        key=int(w['end']),w['target'],w['policy'],w['family'],int(w['last_gap']),int(w['hits'])
        assert hist.pop(key)==int(w['orders'])
    assert not hist
    for w in read('order_events'):
        assert frequencies.pop((int(w['end']),w['policy'],w['family'],int(w['k'])))==int(w['captures'])
    assert not frequencies
    # Independently check every example using direct tables and truncated tails.
    for w in read('order_examples'):
        end=r.STARTS[int(w['end'])]
        origin=end-8275
        def compute(steps):
            cursor=origin
            valid=set()
            bad=set()
            for idx in range(1,26):
                gap=223 if idx in steps else 358
                last=gap if w['policy']=='replace' else 405
                valid.update(cursor+m for m in S if m<=last and cursor+m<end)
                if w['policy']=='agree':
                    bad.update(cursor+m for m in range(1,406) if m not in S)
                cursor+=gap
            assert cursor==end
            return valid-bad
        a,b=[compute(set(map(int,w[n].split()))) for n in ('periodic_short_steps','alternative_short_steps')]
        assert len(a)==len(b)==int(w['warnings']) and len(a^b)==int(w['changed_warning_months'])
        assert a&lists[w['target']]==b&lists[w['target']] and len(a&lists[w['target']])==int(w['hits'])
    case=read('case_1048')
    for year in [1076,1083]:
        for policy in r.POLICIES:
            rows=[w for w in case if int(w['end'])==year]
            assert len(rows)==8 and sum(int(w['orders']) for w in rows)==comb(25,5)
            if year==1083:
                assert all(int(w[policy])==int(policy=='retain' and sum(w['gap_'+str(i)]=='223'
                         for i in [23,24,25])>=2) for w in rows)
            outcome=sum(int(w['orders'])*int(w[policy]) for w in rows)
            expected={(1076,'retain'):53130,(1076,'replace'):10626,
                      (1083,'retain'):3*comb(22,3)+comb(22,2),(1083,'replace'):0}
            assert outcome==expected[year,policy]
    print('Dynamic programming agrees on every event and score histogram. Checked 1048 in closed form.')


def control_checks():
    from itertools import combinations
    from decimal import Decimal
    union={int(w['k']) for w in read('source_delta')}
    shared={int(w['k']) for w in read('source_delta') if w['fig2']==w['fig9']=='1'}
    assert len(union)==148 and len(shared)==138
    # Each removed pair counts once even if both of its endpoints were dropped.
    gaps=(669,493,1162,1655)
    pairs=[(k,k+g,g) for g in gaps for k in union if k+g in union]
    affected={k:sum(1<<i for i,(a,b,g) in enumerate(pairs) if k in (a,b)) for k in union}
    by_gap=[sum(1<<i for i,(a,b,n) in enumerate(pairs) if n==g) for g in gaps]
    counts=Counter()
    for a,b,c in combinations(union,3):
        removed=affected[a]|affected[b]|affected[c]
        if (by_gap[0]&~removed).bit_count()!=62:
            continue
        if (by_gap[1]&~removed).bit_count()!=42 or (by_gap[2]&~removed).bit_count()!=39:
            continue
        target=(by_gap[3]&~removed).bit_count()
        counts[0,target]+=1
        if not {a,b,c}&shared:
            counts[1,target]+=1
    for w in read('reconciliation'):
        assert counts[int(w['preserve_shared']),int(w['target_1655'])]==int(w['fits_all_four'])
    for w in read('order_spacing'):
        step=int(w['min_long_steps_between_shorts'])
        assert int(w['orders'])==comb(25-4*step,5)
        if w['end']=='1083' and w['policy']=='retain':
            assert int(w['perfect'])==[4851,comb(19,3),0,0,0][step]
    # Check ranked months independently with exact decimal days and a nearest quotient.
    tables={}
    month=Decimal('29.53059')
    for w in read('block_lists'):
        rate=Decimal(w['nodal_days'])
        block=int(w['block'])-1
        def key(m):
            t=month*(405*block+m)
            return (0 if w['terminal']=='forced' and m==405 else 1,abs(t-round(t/rate)*rate),m)
        selected=set(sorted(range(1,406),key=key)[:55])
        assert selected==set(map(int,w['offsets'].split()))
        if block==0:
            assert selected==S-{376}|{18}
        tables[w['nodal_days'],w['terminal'],block]=selected
    targets=defaultdict(set)
    for w in read('local_sky'):
        if w['horizon']!='3':
            continue
        k=int(w['k'])
        if w['curve']=='NASA':
            targets[r.MAIN if w['date']<'1501' else r.LATE,'NASA'].add(k)
        else:
            targets[r.MAIN,'primary'].add(k)
            if w['half_area']=='1':
                targets[r.MAIN,'area50'].add(k)
    panels={}
    for era in (r.MAIN,r.LATE):
        lo,hi=r.window(era)
        for year,start in r.STARTS.items():
            for rule,gaps in r.RULES.items():
                C=residues(gaps,S,'retain')
                panels[era,str(year),rule]={k for k in range(lo,hi+1) if (k-start)%sum(gaps) in C}
    forecast={}
    for w in read('block_scores'):
        head=tuple(list(w.values())[:6])
        era,scenario,year,rate,terminal,mode=head
        start=r.STARTS[int(year)]
        lo,hi=r.window(era)
        alerts={start+b*405+m for b in range((hi-start)//405+1)
                for m in tables[rate,terminal,b if mode=='regenerated' else 0]
                if lo<=start+b*405+m<=hi}
        assert len(alerts)==int(w['warnings']) and len(alerts&targets[era,scenario])==int(w['hits'])
        forecast[head]=alerts
    for w in read('block_pairs'):
        head=tuple(list(w.values())[:6])
        era,scenario,year=head[:3]
        a=forecast[head]
        b=panels[era,year,w['reference']]
        t=targets[era,scenario]
        assert [int(w[k]) for k in ('only_block_alerts','only_ref_alerts','only_block','only_ref','both')]==[
            len(a-b),len(b-a),len(t&(a-b)),len(t&(b-a)),len(t&a&b)]
        assert abs(min(len(a),len(b))*(len(a&t)/len(a)-len(b&t)/len(b))-float(w['delta_at_budget']))<.000001
    assert len(forecast)==128
    print('All 529,396 candidate subsets and 128 block scores verified independently.')


def run():
    assert __debug__, 'Run without -O'
    r.digest_check()
    lists=sources()
    fine,old=sky_checks()
    monthly(fine,lists)
    daily(fine)
    order_checks(old,lists)
    control_checks()


if __name__=='__main__':
    run()

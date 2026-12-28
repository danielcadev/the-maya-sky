"""Cross-file and independent arithmetic checks for the 1048 and day-level analyses."""
from collections import Counter,defaultdict
from itertools import product
from math import radians,comb
import restarts as r
from independent_sky import DATA,rows,NORTH,ELEMENTS,SCENARIOS,clocks
from bessel_bounds import point
from calendar_evidence import G,FIG,SLOTS,FULL
from phase_evidence import K790,K1048
from crescent_evidence import KINDS
from calendar_corrections import datasets


def selected(name,**where):
    return [w for w in rows(name) if all(w[key]==str(value) for key,value in where.items())]


def one(name,**where):
    result=selected(name,**where)
    assert len(result)==1,(name,where,len(result))
    return result[0]


def registers():
    def numeral(value):
        return sum(int(x)*u for x,u in zip(value.split('.')[::-1],(1,20,360,7200)))
    checked=rows('register_checks',DATA)
    assert len(checked)==12
    for w in checked:
        i=int(w['column'])-1
        assert w['register']==G[i]['page']
        assert numeral(w['upper'])==int(G[i]['upper_raw'])
        assert numeral(w['lower'])==int(G[i]['lower_raw'])
    assert comb(69,9)==56672074888 and len(G)==69
    d=one('calendar_constraints',band='wide',evidence='day')
    assert d['min_conflicts']==d['optimal_gap_patterns']=='1'
    erase=rows('day_erasures')
    assert len({w['short_gaps'] for w in erase})==21
    for m,i in ((18,3),(153,26),(288,49)):
        assert {tuple(sorted(map(int,w['columns'].split()))) for w in erase if w['has'+str(m)]=='1'}=={tuple(sorted((i,11)))}
    assert all(int(w['day_outside'])>=26 for w in selected('gap_swaps',model='swap'))
    assert FIG-set.union(*(set(map(int,w['listed_months'].split())) for w in rows('families',DATA)))=={376,106,241}
    assert one('calendar_dates',k=K790,gmt=584286)['long_count']=='9.17.19.13.16'
    assert {w['from_790'] for w in selected('calendar_dates',k=K1048)}=={'7 Manik'}
    assert K1048-r.STARTS[1083]==-428
    print('Passed manuscript, station membership, calendar arithmetic and erasure checks')


def sky():
    raw=rows('lunations',DATA)
    assert len(raw)==len({w['k'] for w in raw})==2861
    assert len(rows('de441',DATA))==2861*11+140
    assert len(rows('jpl_sites',DATA))==240
    assert sum('phase' in w['reason'].split() for w in raw)==335
    assert int(one('tracks',k=-8897)['qualifying_settings'])==0
    detail=[w for w in rows('circumstances') if w['site'] in NORTH and int(w['k']) in (K1048,-11772)]
    assert len(detail)==72 and all(int(w['k'])==K1048 for w in detail)
    assert all(.436<=float(w['area'])<=.4573 and float(w['area'])>=.25+.69*float(w['altitude'])/90 for w in detail)
    assert one('circumstances',site='Chichen',k=K1048,horizon=3,curve='S5')['peak_lmt']=='17:17:10'
    assert float(one('sky_validation',sample='1048_September',scenario='all')['max_area_gap'])<.00013
    audit=one('sky_validation',sample='all_selected',scenario='all')
    assert (audit['months'],audit['de441_positive'],audit['nasa_only'])==('586','2783','1')
    assert round(float(one('stela_check',k=K790)['magnitude']),3)==.946
    for k,cap in [(K1048,.49),(-11772,0.),(-12435,.15),(-11937,0.)]:
        bands=selected('rotation_bound',k=k,site='band')
        assert len(bands)==56
        for i,w in enumerate(bands):
            assert abs(float(w['latitude'])-float(w['half_width'])-14-i/8)<1e-10
            assert float(w['area_cap'])==cap
            assert (float(w['highest_leaf_bound'])<cap if cap else int(w['bounded_leaves'])==0)
            assert int(w['boxes'])+1==2*sum(int(w[c]) for c in ('night_leaves','no_overlap_leaves','bounded_leaves'))
        assert one('bessel_band',k=k,criterion=cap)['status']=='no'
    assert max(float(w['area']) for w in rows('latitude_control'))>.50
    checks=rows('bessel_phase')
    assert len(checks)==8808 and {w['status'] for w in checks}=={'yes','no'}
    for w in checks:
        if w['status']!='yes':
            continue
        k,site=int(w['k']),w['site']
        tt,rot,lat=(float(w[key]) for key in ('tt_from_t0','delta_T_or_hour_angle','latitude'))
        lon=None if site=='band' else -90 if site=='rectangle' else NORTH[site][1]
        if site in NORTH:
            assert abs(rot-clocks(k)['S5'])<=300.0001 and lat==NORTH[site][0]
        elif site=='rectangle':
            assert abs(rot-clocks(k)['S5'])<=300+radians(4)*13713.44+.0001
        area,alt=point(ELEMENTS[k],tt,rot,radians(lat),lon)
        assert alt>=0 and abs(area-float(w['area']))<2e-6
        criterion=.25+.69*alt/90 if w['criterion']=='linear' else float(w['criterion'])
        assert area>criterion-2e-7 and area>0
    print('Passed two rotation bounds and re-evaluated all positive continuous witnesses')


def orders():
    phase=rows('phase_scores')
    assert sum(w['region']=='north' for w in phase)==6480
    for y in (1083,1116):
        v=selected('phase_catalog',anchor=y,policy='retain')
        assert len(v)==(69 if y==1083 else 70)
        assert all(w['eclipse_tt'] and w['fig2']==w['fig9']=='0' for w in v)
        check=one('information',anchor=y,policy='retain',region='north',criterion='0.0')
        assert int(check['possible_months'])==(8 if y==1083 else 3)
        assert check['singleton_possible']==('none' if y==1083 else '5')
    for w in phase:
        t=int(w['targets'])
        answers=[int(w[x]) for x in r.MIX]
        assert max(answers)<=t-int(w['common_misses'])
        assert int(w['variable_events'])==len(w['variable_k'].split())
        assert int(w['capture_sets'])==1+len(w['boundaries'].split())
    for reading,total in [('figure',8),('all',40),('other_completion',16)]:
        w=one('station_variants',reading=reading,anchor=1083,policy='retain')
        assert int(w['varying'])==total and not w['phases_1048']
    # Independent suffix count and direct check on the opposed comparison.
    case=rows('order_cases')
    assert len(case)==93 and all(w['enumerated']==w['feasible'] for w in case)
    count=lambda y,p,dates:int(one('order_cases',anchor=y,policy=p,required_years=dates)['feasible'])
    assert count(1083,'retain','1048')==3*comb(22,3)+comb(22,2)==4851
    assert count(1083,'through18','1048')==comb(23,3)==1771
    assert count(1083,'replace','1048')==count(1083,'retain','919 1048')==0
    assert count(1083,'retain','994 1048')==6
    assert count(1116,'retain','713 994')==7380
    assert int(one('order_date_test',anchor=1083,policy='retain',year=1034)['feasible'])+4851==53130
    assert all(int(w['feasible'])==53130 for w in selected('order_date_test',year=790))
    print('Passed phase scores and independent checks on the 25-step sample')


def pictures():
    assert sum(w['site']=='USAC' for w in rows('jsex_picture',DATA))==540
    for mode,actual in [('base',5),('picture1',0)]:
        matches=selected('picture_events',site='USAC',origin=mode,k=K1048,matched=1)
        assert len(matches)==actual+int(mode=='picture1') and all(w['day_difference']=='0' for w in matches)
    m=one('picture_controls',origin='base',control='permute')
    assert (m['orders'],m['ge_1048_fixed'],m['ge_1048_any'])==('45360','710','26805')
    n=one('picture_structural',required_stations='both')
    assert (n['day_orders'],n['five_at_1048'],n['five_somewhere'])==('4464','336','2464')
    survey=selected('picture_calendar',origin='base')
    assert len(survey)==525*3 and not any(w['compatible']=='1' and w['later_matches']=='5' for w in survey)
    assert Counter(w['gmt'] for w in survey if w['compatible']=='1')=={'584283':15,'584285':12,'584286':10}
    follow=rows('picture_followup')
    assert len(follow)==413 and one('picture_followup',k=K1048)['worldwide_I']=='41'
    assert sum(w['worldwide_I']=='55' for w in follow)==194
    for w in follow:
        k=int(w['k'])
        assert int(w['worldwide_I'])==sum(k+x in r.ECLIPSES for x in FIG)
    print('Passed picture conventions, matched controls and global screen')


def days():
    counts=rows('day_offset_counts')
    assert [int(w['common_changed']) for w in counts]==[137,98,98,200]
    assert [int(w['no_shared_day']) for w in counts]==[95,70,70,144]
    assert all(w['shared_within_one']=='223' for w in counts)
    for m,n in [(217,6408),(346,10216),(352,10394)]:
        assert int(G[SLOTS.index(m)]['upper_raw'])==n==r.STATIONS[m][1]-1
    cases={int(w['year']):w for w in rows('witness_sky')}
    assert set(cases)=={580,790,981,1010,1025,1048}
    for y in cases:
        m=int(cases[y]['offset_1116'])
        assert m not in (153,563,734,921,1092,1279,1450,1637)
        assert int(cases[y]['settings'])==72
    assert all(float(cases[y]['min_area'])>.75 for y in (580,1010,1025))
    day=lambda y:int(cases[y]['local_jdn'])
    assert day(981)-day(580)==3*48873
    assert day(1010)-day(981)==10396
    assert 6585+10216-6408==10393
    for year in (580,981,1010):
        m=217 if year!=1010 else 346
        assert m in FIG and m+(358 if year!=1010 else 223)>max(FULL)
    checks=rows('witness_tests')
    for sample in ('repeat','high','repeat_plus','high_plus','all'):
        ok={(w['phase'],w['reading'],int(w['short']),int(w['long'])) for w in checks
            if w['anchor']=='1116' and w['sample']==sample and w['shifts_one']}
        assert ok==set(product(('M1','M2','M3','M4'),('figure','Guthe'),(6585,),(10572,)))
    control=selected('witness_relaxation',anchor=1116,phase='M5',sample='all')
    assert len(control)==2 and all(w['step']=='20' and w['to_days']=='6586' for w in control)
    for y,hits in [(1083,0),(1116,9867)]:
        assert int(one('dated_orders',anchor=y,clock='literal',policy='retain',shift=0,tolerance=1)['both'])==hits
    assert len(rows('twilight_checks'))==736
    assert len(rows('conjunction_times'))==92
    # The reference day for the critical pair is checked without using the order solver.
    days={(int(w['k']),w['site'],w['curve']):w for w in rows('lunar_days')}
    assert len(days)==92*4*6
    for site,clock in product(NORTH,SCENARIOS):
        a=days[-12811,site,clock]
        b=days[-12588,site,clock]
        for method in KINDS:
            assert int(b[method])-int(a[method])==(6586 if method in ('sunset','NASA_UT') else 6585)
    lunar=selected('lunar_tests',anchor=1116,phase='M5')
    assert all(bool(w['shifts_all'])==(w['rule'] in ('sunset','NASA_UT')) for w in lunar)
    transfer=rows('calendar_transfer')
    for rule in ('figure','Guthe'):
        at_sunset=[w for w in transfer if w['anchor']=='1116' and w['phase']=='M5' and
                   w['reading']==rule and w['rule']=='sunset' and w['sample']=='strict']
        assert len(at_sunset)==24 and all(w['six_max_hits']==('43' if rule=='figure' else '46') for w in at_sunset)
    print('Passed dated-interval proof, all step-20 clocks and transfer checks')


def examples():
    pools=datasets()
    witnesses=rows('corrections')
    assert len(witnesses)==len(pools)*2*6*2*2
    for w in witnesses:
        if not w['optimal_history_shift_pairs'] or w['optimal_history_shift_pairs']=='0':
            assert w['min_changes']==''
            continue
        short=set(map(int,w['example_short_steps'].split()))
        durations=list(map(int,w['example_lengths'].split()))
        assert len(short)==5 and len(durations)==25
        a=r.STARTS[int(w['anchor'])]
        k=a-8275
        j=int(w['first_jdn'])
        forecasts=defaultdict(set)
        for i,t in enumerate(durations,1):
            g=223 if i in short else 358
            assert (6585<=t<=6586 if g==223 else 10570<=t<=10574)
            for m in FIG:
                col,d,_=r.STATIONS[m]
                if w['reading']=='Guthe':
                    d=int(G[col-1]['upper_edited'])
                forecasts[k+m].add(j+(t if g==m else d))
            k+=g
            j+=t
        assert (k,j)==(a,r.jdn(r.ECLIPSES[a])+int(w['example_shift']))
        assert all(any(abs(t-d)<=1 for t in forecasts[v]) for v,d in pools[w['sample']].items())
    for endpoint,reading in product(('near','free'),('Guthe','figure')):
        item=one('corrections',anchor=1116,phase='M5',sample='six_strict',endpoint=endpoint,reading=reading)
        assert (item['min_changes'],item['optimal_history_shift_pairs'],item['example_changed_steps'])==('1','1','20')
        assert one('corrections',anchor=1116,phase='M5',sample='union',endpoint=endpoint,reading=reading)['month_compatible_orders']=='0'
    counts={(int(w['anchor']),w['reading']):int(w['distinct_orders']) for w in selected('fixed_distinct',sample='union')}
    assert counts=={(1083,'figure'):1374,(1083,'Guthe'):1029,(1116,'figure'):21288,(1116,'Guthe'):5945}
    print('Replayed feasible example calendars forward and verified distinct-order counts')


def origin_checks():
    """Recover the launch grid and the 1048 issuing routes without the search code."""
    inferred={w['first_event'] for w in rows('origin_dates') if int(w['lunations'])==405
              and int(w['settings'])==72 and float(w['min_area'])>=.5}
    assert {'0797-08-26','0931-06-18'}<=inferred
    assert all(float(w['max_area_difference'])<.001 for w in rows('origin_sky_check'))
    bases=(790,797,851,931,1018,1022)
    starts={int(w['event'][:4]):int(w['k']) for w in rows('origin_dates')
            if w['lunations']=='0' and w['settings']=='72'}
    assert set(starts)==set(bases)
    assert K1048-starts[931]==1450==K1048-starts[797]-1655
    assert starts[1018]-starts[931]==3*358 and K1048-starts[1018]==376
    assert K1048-starts[1022]==329 and starts[1022]-starts[1018]==47
    assert r.jdn(r.ECLIPSES[K1048])-r.jdn(r.ECLIPSES[starts[1018]])==11103
    # Fix any subset of launch vertices, count paths by independent segments.
    grid={358*l+223*s:(l,s) for l,s in product(range(21),range(6))}
    assert len(grid)==126
    joint=rows('origin_joint')
    assert len(joint)==4*64
    for w in joint:
        a=r.STARTS[int(w['anchor'])]
        marks=[a-8275]+[starts[int(i)] for i in w['required_years'].split()]+[a]
        n=1
        for b,c in zip(marks,marks[1:]):
            if c-b not in grid:
                n=0
                break
            l,s=grid[c-b]
            n*=comb(l+s,s)
        assert n==int(w['orders'])
    launches=one('origin_joint',anchor=1083,required_years='797 931')
    assert int(launches['orders'])==comb(14,2)*5*comb(6,2)
    assert int(launches['retain_1048'])==comb(14,2)*5*3
    assert int(launches['through18_1048'])==comb(14,2)*5
    assert launches['replace_1048']=='0'
    assert (launches['figure_90'],launches['Guthe_90'])==('350','335')
    # Rebuild both endpoints directly from columns with a zero and a 405.
    raw=rows('figure9_histories',r.DATA)
    edges=[(w['panel'],w['printed_base']) for w in raw if {0,405}<=set(map(int,w['listed_months'].split()))]
    assert {(y,d) for y,d in edges if int(d[:4])<int(y)}=={('1043','0851-09-28'),('1076','0790-07-16')}
    assert one('origin_candidates',event='0797-08-26',anchor=1043)['phases']==''
    assert one('origin_candidates',event='0797-08-26',anchor=1083)['phases']=='M5'
    assert one('origin_candidates',event='0790-07-16',anchor=1116)['phases']=='M1 M2 M3'
    for w in rows('issuer_selection'):
        if w['criterion'] in ('area25','area50'):
            assert w['sensitive_starts']=='0797-08-26 0931-06-18' and w['offsets']=='1450'
    for w in rows('issuer_phases'):
        k=r.LOOKUP[w['origin']]
        rule=w['phase']
        steps=r.RULES[rule]*7
        b=k-2*1655
        expected=[]
        for g in steps:
            m=K1048-b
            if m in FIG and m<=g+{'replace':0,'through18':18,'retain':405}[w['policy']]:
                expected.append(r.MONTHS[b])
            b+=g
        assert sorted(expected)==sorted(w['issuing_new_moons_ut'].split())
    # Forcing the same local launch condition, direct checks at each endpoint.
    yes={int(w['month']) for w in rows('issuer_bounds') if w['criterion']=='0.0' and w['status']=='yes'}
    assert yes=={329,376}
    assert all(int(w['overlap'])==72 for w in rows('issuer_sky') if int(w['station']) in yes)
    for y,wanted in ((1076,33880),(1083,4620),(1116,7980)):
        z=one('issuer_filter',anchor=y,policy='retain',criterion='overlap')
        assert int(z['with_qualifying_issuer'])==wanted
        assert all(int(row['with_qualifying_issuer'])==wanted for row in selected(
            'issuer_filter',anchor=y,policy='retain',criterion='area25'))
    print('Verified all launch intersections, the 797/931 paired cycles and every periodic issuer')


def calendar_models():
    labels=rows('month_147')
    assert len(labels)==147
    assert len({w['word_phase'] for w in labels})==49
    assert len({w['cumulative_days'] for w in labels})==38
    short=[w for w in labels if w['day405']=='11959']
    assert len(short)==15 and len({w['cumulative_days'] for w in short})==3
    assert all(int(w['max_abs_error'])<=1 for w in labels)
    assert sum(int(w['exact_68']) for w in short if w['listed_short']=='1')==604
    assert [(w['run_order'],w['table']) for w in short if w['listed_short']=='0']==[('15-17-17','6')]
    seq=rows('month_patterns')
    for q,n,exact in ((49,49,24),(81,162,40),(149,596,260)):
        current=[w for w in seq if int(w['months'])==q]
        assert len(current)==n==len({w['word'] for w in current})
        assert sum(int(w['same_as_floor']) for w in current)==q
        assert sum(int(w['exact_local_three']) for w in current)==exact
        assert all(w['within_one_global_five']=='1' for w in current)
    route=rows('route_summary')
    assert [w['rectangle'] for w in route]==['yes','no','no','yes','yes']
    assert [int(w['conjunction_day_before']) for w in route]==[0,23,24,0,0]
    for w in rows('month_intercepts'):
        if w['phase']=='M5':
            assert bool(w['shifts_six'])==(8<=int(w['b'])<=23)==(w['step20']=='6586')
            assert w['shifts_90']==''
    print('Verified the 49-month rotation audit, date controls and 931 route')


if __name__=='__main__':
    assert __debug__
    registers()
    sky()
    orders()
    pictures()
    days()
    examples()
    origin_checks()
    calendar_models()
    print('All 1048 study checks passed')


"""Create the self-contained 1048 viewer. No files are fetched when it is opened."""
from collections import defaultdict
import json
import math
import pilot as p
import restarts as r
from independent_sky import (rows,tracks,scan,Observer,NORTH,EXTRA,limits,interval,
                             clocks, RULES,time_text, HORIZONS, SCENARIOS)
from phase_evidence import K1048,FIG,POLICIES,PERIODS,residue_map,active_label


def track_data():
    t=tracks()[K1048]
    grid=scan(t)[2]
    cases={(w['site'],w['curve'],int(w['horizon'])):w for w in rows('circumstances') if int(w['k'])==K1048}
    all_views={}
    for name,dt in clocks(K1048).items():
        for site in NORTH|EXTRA:
            obs=Observer(t,site,dt)
            contacts=interval(obs,grid)
            for horizon in HORIZONS:
                start,peak,end=limits(obs,contacts,horizon)
                count=144
                stop=round(count*(peak-start)/(end-start))
                points=[]
                for i in range(count+1):
                    h=(start+i*(peak-start)/stop if i<=stop else peak+(i-stop)*(end-peak)/(count-stop))
                    d=obs.disk(h)
                    v=round(d.area*1000000)
                    assert abs(d.area-p.overlap(1,d.ratio,math.hypot(d.dx,d.dy)))<1e-7
                    points.append([round((obs.local(h)+.5)%1*86400),round(d.dx*100000),
                                   round(d.dy*100000),round(d.ratio*100000),v,
                                   round(d.altitude*10000),round(d.azimuth*10000)])
                w=cases[site,name,horizon]
                assert time_text(obs.local(peak))==w['peak_lmt'] and abs(points[stop][4]/1e6-float(w['area']))<.000001
                assert all(a[0]<=b[0] for a,b in zip(points,points[1:]))
                all_views[f'{site}/{name}/{horizon}']=[stop,round(dt,1),round((end-start)*60,1),points]
    return all_views


def phase_data():
    cases={}
    by_k=defaultdict(dict)
    for w in rows('phase_catalog'):
        by_k[w['anchor']+'/'+w['policy']][int(w['k'])]=[int(w['offset']),w['eclipse_tt'] or w['new_moon_ut']]
    for w in rows('phase_scores'):
        if w['region']!='north':
            continue
        group=w['anchor']+'/'+w['policy']
        key='/'.join(w[k] for k in ('anchor','policy','period','curve','horizon','criterion'))
        dated=[by_k[group][int(k)] for k in w['variable_k'].split()]
        cases[key]=[int(w['targets']),int(w['capture_sets']),int(w['common_misses']),
                    w['covers_variable'],dated,[int(w['M'+str(i)]) for i in range(1,6)]]
    assert len(cases)==len(PERIODS)*len(r.STARTS)*len(POLICIES)*len(SCENARIOS)*len(HORIZONS)*len(RULES)
    offsets={}
    for policy in POLICIES:
        offsets[policy]=[]
        for x,m in residue_map(FIG,policy).items():
            active=[active_label(x,0,q,policy) for q in r.MIX]
            offsets[policy].append([x,list(m),active])
        assert len(offsets[policy])==8
    return cases,offsets


def day_comparison():
    """Keep the six selective dates apart from the two broader day checks."""
    from calendar_corrections import datasets
    from calendar_transfer import station_times
    from day_witnesses import K
    sample=datasets()
    result={}
    a=r.STARTS[1116]
    choices={phase:(phase,tuple(r.CLOCKS['rounded'][x] for x in z*5)) for phase,z in r.MIX.items()}
    mixed=list(choices['M5'][1])
    mixed[19]+=1
    choices['exception']='M5',tuple(mixed)
    choices['literal']='M5',tuple(r.CLOCKS['literal'][x] for x in r.MIX['M5']*5)
    for w in rows('lunar_intervals'):
        if (w['anchor'],w['phase'],w['site'],w['curve'])==('1116','M5','Chichen','S5'):
            if w['rule'] in ('sunset','midnight','JL_signed','Yallop_A','Odeh_A'):
                choices[w['rule']]='M5',tuple(map(int,w['durations'].split()))
    assert len(choices)==12
    for w in rows('month_intercepts'):
        if w['phase']=='M5' and w['reading']=='figure':
            choices['lunar'+w['b']]='M5',tuple(map(int,w['durations'].split()))
    assert len(choices)==61
    for reading in ('figure','Guthe'):
        for key,(phase,duration) in choices.items():
            model=station_times(1116,phase,reading,duration)
            def signed(k,j):
                return sorted(d-j for d in model.get(k,()))
            cases=[[r.ECLIPSES[k],(k-a)%1655,signed(k,sample['six'][k])] for y,k in sorted(K.items())]
            scores={}
            for delta in range(-2,3):
                scores[delta]=[sum(any(abs(v+delta)<=1 for v in signed(k,j)) for k,j in sample[name].items())
                               for name in ('six','strict','union')]
            result[reading+'/'+key]=[cases,scores]
    for w in rows('month_intercepts'):
        if w['phase']!='M5':
            continue
        scores=result[w['reading']+'/lunar'+w['b']][1]
        assert set(map(int,w['shifts_six'].split()))=={d for d,t in scores.items() if t[0]==6}
        assert set(map(int,w['shifts_57'].split()))=={d for d,t in scores.items() if t[:2]==[6,51]}
    assert result['figure/exception'][1][0]==[6,51,89]
    assert result['figure/M5'][1][0]==[4,51,87]
    assert result['figure/M1'][1][0]==[6,51,90]
    assert result['figure/sunset'][1][-1][:2]==[6,43]
    return result


def picture_comparison():
    pictures=defaultdict(lambda:defaultdict(list))
    for w in rows('picture_events'):
        if w['site']=='USAC':
            given=w['origin']=='picture1' and w['picture']=='1'
            value='given' if given else 'match' if w['matched']=='1' else 'absent'
            pictures[w['date_tt']][w['origin']].append([int(w['column']),int(w['elapsed_days']),value,
                                                      w['matched_tt'] or w['nasa_tt'],w['day_difference']])
    for w in rows('picture_starts'):
        if w['date_tt'] in pictures:
            cells=pictures[w['date_tt']][w['origin']]
            assert len(cells)==10 and sum(z[2]=='match' for z in cells)==int(w['additional_matches'])
    assert len(pictures)==7
    return pictures



def earlier_dates():
    dates=rows('date_earlier')
    assert len(dates)==34 and all(r.jdn(w['global_tt'])==int(w['local_jdn']) for w in dates)
    return [[w['global_tt'],int(w['months_before']),int(w['days_before'])] for w in dates]


def build():
    cases,offsets=phase_data()
    data={'earlier':earlier_dates(),'days':day_comparison(),'pictures':picture_comparison(),
          'sky':track_data(),'phase':cases,'offsets':offsets,'tests':{},'calendar':{},'sample':{},
          'launch':{},'orderChecks':[]}
    for w in rows('origin_candidates'):
        d=w['event']
        if d not in ('0790-01-20','0797-03-03'):
            pair=[int(w[q]) for q in ('long_after','short_after')] if w['orders']!='0' else []
            data['launch'].setdefault(w['anchor'],{})[int(d[:4])]=[d,*pair]
    assert all(len(t)==6 for t in data['launch'].values())
    for w in rows('origin_joint'):
        data['orderChecks'].append([w['anchor'],list(map(int,w['required_years'].split())),
             int(w['orders']),*[int(w[q+'_1048']) if w[q+'_1048'] else None for q in POLICIES]])
    for w in rows('order_date_test'):
        group=w['anchor']+'/'+w['policy']
        data['tests'].setdefault(group,{})[w['year']]=[w['eclipse_tt'],w['status'],w['required_first'],
                                                      int(w['long_step'] or 0),int(w['short_step'] or 0),int(w['feasible'] or 0)]
    for w in rows('order_cases'):
        data['sample'].setdefault(w['anchor']+'/'+w['policy'],{})[w['required_years']]=int(w['feasible'])
    for w in rows('assignments'):
        if int(w['k'])!=K1048:
            continue
        group=w['anchor']+'/'+w['policy']
        data['calendar'].setdefault(group,{})[w['rule']]=[w['active_months'],int(w['figure'])]
    folder=p.ROOT/'viewer'
    page=(folder/'evidence.html').read_text()
    for key,part in [('STYLE','evidence.css'),('SCRIPT','evidence.js')]:
        page=page.replace('/* '+key+' */',(folder/part).read_text())
    assert page.count('/* DATA */')==1
    payload=json.dumps(data,separators=(',',':'),ensure_ascii=False).replace('</','<\\/')
    (p.ROOT/'evidence.html').write_text(page.replace('/* DATA */',payload))
    print('Built standalone evidence viewer',len(data['sky']),'time series,',len(cases),'phase scenarios')


if __name__=='__main__':
    build()

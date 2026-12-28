"""Build an offline, English-language explorer from the audited tables."""
import json
from collections import defaultdict
import pilot as p
import restarts as r
from diagnostics import read
from verify import station65

RULES=list(r.RULES)
TARGETS={
    'primary':'1151–1500 · Four sites',
    'area50':'1151–1500 · At least 50% covered',
    'horizon8':'1151–1500 · Sun above 8°',
    'NASA':'1151–1500 · NASA ΔT',
    'late':'1501–1900 · NASA ΔT',
    **{key:'1151–1500 · '+label for key,label in zip(p.SITES,['Chichén Itzá','Uxmal','Tulum','Cozumel'])}
}


def extract():
    events=defaultdict(lambda:defaultdict(list))
    elements={k:e for k,d,e in r.catalog_elements()}
    for w in read('local_sky'):
        k,date,site=int(w['k']),w['date'],w['site']
        h=int(w['horizon'])
        if h==0:
            continue
        e=elements[k]
        shift=p.spline(date)-e[5] if w['curve']=='S5' else 0.
        mag,area,alt,j,flags,radius,distance=dict(p.peaks(e,site,shift,120,discs=True))[h]
        assert abs(p.overlap(1,radius,distance)-float(w['area']))<1e-6
        record=[site,round(area,7),round(alt,5),round(radius,8),round(distance,8)]
        if w['curve']=='NASA':
            events['NASA' if date[:4]<='1500' else 'late'][k].append(record)
        elif h==8:
            events['horizon8'][k].append(record)
        else:
            for target in ['primary',site]+(['area50'] if flags[1] else []):
                events[target][k].append(record)
    scores={(w['period'],w['target'],w['start'],w['mask'],w['policy'],w['rule']):w for w in read('scores')}
    data={}
    for name,label in TARGETS.items():
        period=r.LATE if name=='late' else r.MAIN
        target='NASA' if name=='late' else name
        cases=[]
        lookup={}
        for k,views in sorted(events[name].items()):
            # Pack presence in one byte per event and schedule group.
            cases.append([k,r.ECLIPSES[k],sorted(views,key=lambda x:-x[1])])
        for year,anchor in r.STARTS.items():
            for mask in r.MASKS:
                for policy in r.POLICIES:
                    panel=r.counts(anchor,mask,policy,*r.window(period))
                    outcome=[sum((k in panel[rule])<<i for i,rule in enumerate(RULES)) for k,d,_ in cases]
                    metrics=[]
                    for i,rule in enumerate(RULES):
                        row=scores[period,target,str(year),mask,policy,rule]
                        hits=sum((v>>i)&1 for v in outcome)
                        assert hits==int(row['hits']) and len(cases)==int(row['events'])
                        metrics.append([hits,int(row['warnings']),float(row['expected_at_budget']),int(row['budget'])])
                    lookup[f'{year}-{mask}-{policy}']=[outcome,metrics]
        data[name]=[label,cases,lookup]
    return data


def build():
    r.digest_check()
    stations={int(m):[int(col),page,int(day),kind] for col,page,day,m,kind in p.rows('stations.csv')}
    info={'starts':r.STARTS,'stations':stations,'sets':extract(),'rules':RULES,'suffix':read('case_1048'),
          'blocks':[w for w in read('block_scores') if w['target']=='primary'],
          'blockPairs':[w for w in read('block_pairs') if w['target']=='primary' and w['reference']=='358'],
          'orders':[w for w in read('order_summary') if w['target'] in ('fig2','fig9','S5','union','linear_area')
                    and w['policy']!='agree'],
          'days':[w for w in read('daily') if w['anchor_offset']=='0' and w['tolerance']=='1'],
          'examples':[w for w in read('order_examples') if w['policy']!='agree' and w['target']=='fig9'],
          'ties':[w for w in read('order_equivalence') if w['target']=='fig9' and w['family']=='free'
                  and w['policy']!='agree']}
    folder=p.ROOT/'viewer'
    page=(folder/'index.html').read_text()
    for marker,value in zip(('MODEL','UPPER','JULIAN','TT'),station65()[:4],strict=True):
        token='@@'+marker+'@@'
        assert page.count(token)==1
        page=page.replace(token,format(value,','))
    page=page.replace('/* STYLE */',(folder/'style.css').read_text())
    page=page.replace('/* SCRIPT */',(folder/'app.js').read_text())
    assert page.count('/* DATA */')==1
    page=page.replace('/* DATA */',json.dumps(info,separators=(',',':'),ensure_ascii=False).replace('</','<\\/'))
    (p.ROOT/'explore.html').write_text(page)
    print('Wrote explore.html. Verified all',len(info['sets'])*16*8,'interactive counts and disc overlaps.')


if __name__=='__main__':
    build()

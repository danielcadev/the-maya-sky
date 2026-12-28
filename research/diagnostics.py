"""Exploratory leverage, anchor and elapsed-day checks after the main scores."""
from collections import Counter
from math import comb
from itertools import product, combinations
import csv
import pilot as p
import restarts as r
from orders import delta, path, bits


def read(name):
    with (r.OUT/(name+'.csv')).open() as f:
        return list(csv.DictReader(f))


def suffix():
    rows=[]
    for year in (1076,1083):
        d=r.STARTS[year]-r.LOOKUP['1048-09-10']
        assert min(223*4-d,358*3-d)>405
        for gaps in product((223,358),repeat=3):
            offsets=[sum(gaps[-i:])-d for i in (1,2,3)]
            active=[m for m in offsets if 0<m<=405]
            valid=[m for m in active if m in r.STATIONS and r.STATIONS[m][2]=='I']
            ways=comb(22,5-gaps.count(223))
            rows.append((year,d,*gaps,*offsets,' '.join(map(str,valid)),int(bool(valid)),int(active[0] in valid),ways))
    r.save('case_1048','end distance gap_23 gap_24 gap_25 newest_month prior_month older_month intended_months retain replace orders',rows)


def sensitivity():
    # Fixed cases selected after inspecting the phase disagreements and the 1048 join.
    panel=[]
    study={'0713-03-01','0767-04-03','1048-09-10','1200-07-12','1410-04-04'}
    for k,date,e in sorted(r.catalog_elements()):
        if date not in study:
            continue
        dt=delta(date)
        for label,seconds in [('NASA',e[5]),('S5',dt)]+[(f'S5{v:+d}',dt+v) for v in (-300,-120,-60,60,120,300)]:
            for site in p.SITES:
                visible=dict(p.peaks(e,site,seconds-e[5],15))
                for h in p.HORIZONS:
                    mag,area,alt,local,flags=visible.get(h,(None,None,None,None,[False]*4))
                    panel.append((k,date,label,round(seconds,3),site,h,
                                  *(round(x,7) if x is not None else '' for x in (mag,area,alt)),
                                  *map(int,flags)))
    r.save('case_sensitivity','k date scenario delta_T site horizon magnitude area altitude overlap half_area linear_area linear_magnitude',panel)


def day_intervals():
    source={(int(m),int(day)):(float(frac),cell) for m,day,frac,cell in p.rows('restarts/s1_reset.csv')}
    series={'S2':list(map(int,(p.DATA/'crescents.txt').read_text().split())),
            'NASA_UT':[r.jdn(date) for date in r.MONTHS.values()]}
    out=[]
    for name,days in series.items():
        for m in (223,358,405,1655):
            hist=Counter(y-x for x,y in zip(days,days[m:]))
            for elapsed,n in sorted(hist.items()):
                frac,cell=source.get((m,elapsed),('','')) if name=='S2' else ('','')
                if name=='S2' and m<=405:
                    assert abs(frac-n/hist.total())<1e-12
                out.append((name,m,elapsed,n,hist.total(),round(n/hist.total(),9),cell,frac))
    r.save('lunar_intervals','series months days count total fraction S1_cell S1_fraction',out)


def anchor_control():
    base={int(w['k']) for w in read('early_sky')}
    target={int(w['k']) for w in read('local_sky') if w['curve']=='S5' and w['horizon']=='3'}
    lo,hi=r.window(r.MAIN)
    detail,summary=[],[]
    for k,date,num,kind,gamma in p.rows('restarts/eclipses.csv'):
        if not '1001'<=date[:4]<='1116':
            continue
        k=int(k)
        assert k+405<lo
        g=abs(float(gamma))
        for policy in r.POLICIES:
            panel=r.counts(k,'intended',policy,lo,hi)
            hits=[len(target & c.keys()) for c in panel.values()]
            sizes=[len(c) for c in panel.values()]
            detail.append((date,k,g,int(k in base),policy,*hits,*sizes))
    for group,test in [('all',lambda z:True),('local',lambda z:z[3]),
                       ('low',lambda z:z[2]<.5),('middle',lambda z:.5<=z[2]<1),('high',lambda z:z[2]>=1)]:
        for policy in r.POLICIES:
            sample=[z for z in detail if z[4]==policy and test(z)]
            # Preserve the same minimum-warning budget within each start, as in the main test.
            for a,b in [(0,1),(0,2),(1,2)]+[(base,i) for base in (0,1) for i in range(3,8)]:
                diffs=[s[5+b]-s[5+a] for s in sample]
                paired=[min(s[13:])*(s[5+b]/s[13+b]-s[5+a]/s[13+a]) for s in sample]
                summary.append((group,policy,len(sample),tuple(r.RULES)[a],tuple(r.RULES)[b],
                                sum(d>0 for d in diffs),diffs.count(0),sum(d<0 for d in diffs),
                                round(sum(diffs)/len(sample),5),round(sum(paired)/len(sample),5)))
    r.save('anchor_control','date k abs_gamma local policy '+' '.join(f'hits_{x}' for x in r.RULES)+' '+
           ' '.join(f'warnings_{x}' for x in r.RULES),detail)
    r.save('anchor_contrasts','group policy starts A B B_wins ties B_losses mean_B_minus_A mean_budget_B_minus_A',summary)


def phase_events():
    # A one-row record for every variable month, including empty months.
    rows=[]
    masks=read('phase_offsets')
    world={int(k):(num,t,g) for k,d,num,t,g in p.rows('restarts/eclipses.csv')}
    source={int(w['k']):w for w in read('source_delta')}
    main=read('local_sky')
    early=read('early_sky')
    for policy in r.POLICIES:
        offset={int(w['offset']):[int(w[z]) for z in r.MIX] for w in masks
                if (w['policy'],w['mask'],w['informative'])==(policy,'intended','1')}
        for phase in offset.values():
            assert sum(x!=y for x,y in zip(phase,phase[1:]))==1
        for start,anchor in r.STARTS.items():
            for period in (r.EARLY,r.MAIN,r.LATE):
                lo,hi=r.window(period)
                sites=early if period==r.EARLY else [w for w in main if w['horizon']=='3' and
                                                       w['curve']==('S5' if period==r.MAIN else 'NASA')]
                for k in range(lo,hi+1):
                    d=(k-anchor-1)%1655+1
                    if d not in offset:
                        continue
                    bits=offset[d]
                    cut=next(i for i in range(1,5) if bits[i]!=bits[i-1])
                    views=[w for w in sites if int(w['k'])==k]
                    records=source.get(k,{})
                    rows.append((period,start,policy,k,d,cut,*bits,r.MONTHS[k],r.ECLIPSES.get(k,''),
                                 *world.get(k,('','','')),records.get('fig2','0'),records.get('fig9','0'),
                                 len(views),max((float(w['area']) for w in views),default='')))
    r.save('phase_months','period start policy k residue boundary M1 M2 M3 M4 M5 new_moon_UT eclipse_TD number type gamma fig2 fig9 sites max_area',rows)


def reconcile():
    """Ask whether the reported pair totals alone identify a 145-event list."""
    src=read('source_delta')
    union={int(w['k']) for w in src}
    shared={int(w['k']) for w in src if w['fig2']==w['fig9']=='1'}
    assert len(union)==148 and len(shared)==138
    out=[]
    for keep in (True,False):
        for goal in (24,20):
            targets={669:62,493:42,1162:39,1655:goal}
            losses={g:sum(k+g in union for k in union)-v for g,v in targets.items()}
            allowed=union-shared if keep else union
            # A single deletion cannot destroy more pairs than the total loss allowed.
            candidates=sorted(k for k in allowed if all(
                (k-g in union)+(k+g in union)<=n for g,n in losses.items()))
            count=omits=0
            singles=[]
            for drop in combinations(candidates,3):
                sample=union.difference(drop)
                if not all(sum(k+g in sample for k in sample)==n for g,n in targets.items()):
                    continue
                count+=1
                omits+=r.LOOKUP['1048-09-10'] in drop
                singles.append(sum(n==1 for n in Counter(k%1655 for k in sample).values()))
            out.append((int(keep),goal,comb(len(allowed),3),count,omits,
                        min(singles,default=''),max(singles,default='')))
    r.save('reconciliation','preserve_shared target_1655 possible_subsets fits_all_four fits_omitting_1048 min_1655_singletons max_1655_singletons',out)


def spacing():
    """Sensitivity to ruling out clusters of short steps, after seeing the 1048 case."""
    source=read('source_delta')
    ks={int(w['k']) for w in source if w['fig9']=='1'}
    panels={year:{int(w['k']) for w in source if w[str(year)]=='1'} for year in r.STARTS}
    targets={(y,name):bits(values,a-8275) for y,a in r.STARTS.items()
             for name,values in [('fig9',ks),('own_panel',panels[y])]}
    score=Counter()
    for pos in combinations(range(1,26),5):
        separation=min(b-a-1 for a,b in zip(pos,pos[1:]))
        last,masks=path(pos)
        for (y,name),target in targets.items():
            for policy,mask in zip(r.POLICIES,masks):
                score[y,name,policy,min(separation,4),target.bit_count(),(mask&target).bit_count()]+=1
    result=[]
    for (y,name),target in targets.items():
        for policy in r.POLICIES:
            for distance in range(5):
                dist=Counter()
                for (year,tag,pol,m,n,h),v in score.items():
                    if (y,name,policy)==(year,tag,pol) and m>=distance:
                        dist[h]+=v
                assert dist.total()==comb(25-4*distance,5)
                result.append((y,name,policy,distance,dist.total(),target.bit_count(),len(dist),min(dist),
                               max(dist),dist[target.bit_count()]))
    r.save('order_spacing','end target policy min_long_steps_between_shorts orders events distinct_totals worst best perfect',result)


def decisions():
    comparisons=read('pairs')
    out=[]
    for a,b in [('405','358'),('405','223'),('405','M'),('358','M'),('358','223')]:
        subset=[w for w in comparisons if w['period']==r.MAIN and w['start'] in ('1083','1116')
                and w['target'] in ('primary','NASA') and w['mask']=='intended' and
                w['A']==a and w['B'].startswith(b)]
        hits=[int(w['hit_change_B_minus_A']) for w in subset]
        cost=[float(w['expected_change_B_minus_A']) for w in subset]
        assert len(hits)==(40 if b=='M' else 8)
        out.append((a,b,len(hits),min(hits),max(hits),min(cost),max(cost),
                    int(min(hits)>0 and min(cost)>0),int(max(hits)<0 and max(cost)<0)))
    r.save('decisions','A B scenarios min_hits_B_minus_A max_hits_B_minus_A min_budget_B_minus_A max_budget_B_minus_A B_passes A_passes',out)


def run():
    r.digest_check()
    suffix()
    sensitivity()
    day_intervals()
    anchor_control()
    phase_events()
    reconcile()
    spacing()
    decisions()
    print('Checked independent suffix counts, case geometry, intervals, alternate starts and phase dates.')


if __name__=='__main__':
    run()

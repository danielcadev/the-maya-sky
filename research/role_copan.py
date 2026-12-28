"""Independent Copán lunar control. The article's day labels never set a cutoff."""
from collections import Counter, defaultdict
from math import atan2, degrees, radians, sin, cos, sqrt, floor

from orders import delta
from prepare_copan import FIRST, LAST, SITE
from prepare_restarts import jdn
from role_evidence import C, SIX, FIG, FULL, COL, DATA, OUT, sky, save, text

SRC=DATA/'copan'
CLOCKS=('NASA','S5','S5-300','S5+300','JPL')
WINDOWS={'any':(-2,-1,0,1,2),'inner':(-1,0,1),'greatest':(0,)}
BASE=('NASA','any',0)
ALT=(0,3,8)
MOON={int(w['k']):w for w in sky.rows('lunar',DATA)
      if FIRST<=int(w['k'])<=LAST and w['type'][0] in 'PT'}


def julian(n):
    c=n+32082
    d=(4*c+3)//1461
    e=c-1461*d//4
    m=(5*e+2)//153
    day=e-(153*m+2)//5+1
    month=m+3-12*(m//10)
    year=d-4800+m//10
    date=f'{year:04d}-{month:02d}-{day:02d}'
    assert jdn(date)==n
    return date


def altitude(w, correction, site=SITE):
    """Ellipsoidal parallax, on the same apparent equator as the geocentric direction."""
    lat=radians(site[0])
    e2=1-(1-1/298.257223563)**2
    n=6378.137/sqrt(1-e2*sin(lat)**2)
    u=n*cos(lat)
    v=n*(1-e2)*sin(lat)
    phi=radians(float(w['last_hours'])*15+(site[1]-SITE[1])-sky.SPIN*correction/86400-float(w['ra']))
    dec=radians(float(w['dec']))
    dist=sky.AU*float(w['au'])
    radial=dist*cos(dec)*cos(phi)-u
    polar=dist*sin(dec)-v
    east=-dist*cos(dec)*sin(phi)
    north=polar*cos(lat)-radial*sin(lat)
    up=polar*sin(lat)+radial*cos(lat)
    return degrees(atan2(up,sqrt(east*east+north*north)))


def calculate():
    days, tracks = defaultdict(dict), defaultdict(dict)
    hits=defaultdict(set)
    audit=[]
    raw=sky.rows('moon',SRC)
    assert len(raw)==5*len(MOON)==3920
    for w in raw:
        k,pt=int(w['k']), int(w['point'])
        e=MOON[k]
        s5=delta(e['date_tt'])
        base=float(w['tdb_minus_ut'])
        direct=float(w['altitude'])
        check=altitude(w,0)
        assert abs(check-direct)<0.001
        numbers=[]
        for name,dt in zip(CLOCKS,(float(e['delta_t']),s5,s5-300,s5+300,base)):
            local=float(w['jd_tt'])-dt/86400+SITE[1]/360
            val=altitude(w,dt-base)
            tracks[name,k][pt]=val
            if pt==0:
                days[name][k]=floor(local+.5)
            numbers.append(round(val,6))
        audit.append((k,e['date_tt'],e['type'],e['umbral_magnitude'],pt,w['umbral_minutes'],
                      round(direct,6),round(check-direct,8),*numbers))
    for name in CLOCKS:
        for k in MOON:
            a=tracks[name,k]
            assert set(a)==set(WINDOWS['any'])
            for window,pts in WINDOWS.items():
                for h in ALT:
                    if max(a[i] for i in pts)>h:
                        hits[name,window,h].add(k)
    save('copan_sky','k tt type umbral_magnitude point umbral_minutes horizons_altitude residual_deg '
         'nasa s5 s5_minus_300 s5_plus_300 jpl',audit)
    return hits,days,tracks


def publication(hits,days,tracks):
    rows=[]
    ids=set()
    last=None
    t6=sky.rows('table6',SRC)
    for row in t6:
        d=jdn(row['printed_local'])
        m=int(row['total'])
        matching=[k for k,e in MOON.items() if abs(jdn(e['date_tt'])-d)<=1]
        assert len(matching)<=1
        by_count=FIRST+m
        assert by_count in MOON
        k=matching[0] if matching else by_count
        ids.add(k)
        difference=k-last if last is not None else 0
        step=int(row['interval'])
        width=6*int(row['sixes'])+5*int(row['fives'])
        rows.append((row['printed_local'],step,m,width,matching[0] if matching else '',by_count,
                    MOON[k]['date_tt'],julian(days['NASA'][k]),days['NASA'][k]-d,
                    k-FIRST,difference,step==difference,m==k-FIRST,width==k-FIRST,int(k in hits[BASE]),
                    round(tracks['NASA',k][0],4),round(max(tracks['NASA',k].values()),4)))
        last=k
    assert len(ids)==len(t6)==27
    save('copan_table6','printed_local printed_gap printed_total from_groups k_by_date k_by_total tt '
         'local_maximum local_minus_printed lag previous_gap gap_agrees total_agrees groups_agree '
         'in_primary altitude_at_maximum highest_sample',rows)
    sample, profile=[],[]
    for k,e in MOON.items():
        m=k-FIRST
        if m>428:
            break
        g='base' if m==0 else 'linked' if m in SIX else 'other' if m in C else 'reference' if m in FIG else 'absent'
        sample.append((k,e['date_tt'],julian(days['NASA'][k]),m,COL.get(m,''),g,e['umbral_magnitude'],
                       int(k in ids),int(k in hits[BASE]),round(tracks['NASA',k][0],3),
                       round(max(tracks['NASA',k].values()),3)))
    save('copan_initial','k tt local_maximum lag column group umbral_magnitude in_table6 in_primary '
         'altitude_at_maximum highest_sample',sample)
    for m in C:
        k=FIRST+m
        e=MOON.get(k, {})
        tr=tracks['NASA',k] if e else None
        profile.append((m,COL[m],int(m in SIX),e.get('date_tt',''),julian(days['NASA'][k]) if e else '',
                        e.get('umbral_magnitude',''),int(k in ids),int(k in hits[BASE]),
                        round(tr[0],3) if e else '',round(max(tr.values()),3) if e else '',
                        sum(k in s for s in hits.values())))
    save('copan_connectors','month column linked lunar_tt local_maximum umbral_magnitude in_table6 '
         'in_primary altitude_at_maximum highest_sample settings',profile)
    return ids


def counts(allowed,days):
    links={k for k in allowed if k+88 in allowed}
    starts={k for k in links if k-88 not in links}
    runs=Counter()
    for k in starts:
        d=0
        while k in links:
            d+=1
            k+=88
        runs[d]+=1
    singletons=allowed-(links|{k+88 for k in links})
    assert len(allowed)==len(singletons)+len(starts)+len(links)
    spans=Counter(days[k+88]-days[k] for k in links)
    assert sum(n*v for n,v in runs.items())==len(links)
    return (len(allowed),len(links),len(starts),len(singletons),max(runs,default=0),
            *(spans[n] for n in range(2597,2601)),sum(v for n,v in spans.items() if n<2597 or n>2600),
            round(sum(n*v for n,v in spans.items())/len(links),6) if links else '',
            text(f'{n}x{runs[n]}' for n in sorted(runs)))


def audit(hits,days,ids):
    data, report=[],[]
    literal={k for k,e in MOON.items() if e['date_tt']<='0600-09-02'}
    early={k for k,e in MOON.items() if e['date_tt'][:4]<='0600'}
    assert len(early-literal)==1
    for key,active in sorted(hits.items()):
        for tag,span in [('sep2',literal),('year_end',early)]:
            data.append((*key,tag,*counts(active & span,days[key[0]])))
        local={k for k in active if k<=FIRST+428}
        report.append((*key,len(ids & local),len(local-ids),len(ids-local),
                       text(sorted(k-FIRST for k in local-ids)),text(sorted(k-FIRST for k in ids-local))))
    save('copan_families','rotation samples horizon cutoff events links families isolated longest '
         'd2597 d2598 d2599 d2600 other mean_days length_x_families',data)
    save('copan_coverage','rotation samples horizon common additional missing extra_lags missing_lags',report)


def scan(hits,days):
    target=SIX-{23}
    summary,starts,positions=[],[],[]
    last600=max(k for k,e in MOON.items() if e['date_tt'][:4]<='0600')
    for key,active in sorted(hits.items()):
        windows=[]
        for start in sorted(active):
            if start+405>LAST:
                continue
            seen={k-start for k in active if start<k<=start+405}
            linked=seen&SIX
            rest=seen&(set(C)-SIX)
            ref=len(seen&FIG)
            windows.append((start,linked,rest,ref,seen))
            if key==BASE:
                starts.append((start,julian(days[key[0]][start]),len(seen),ref,len(linked),len(rest),
                               text(sorted(linked)),text(sorted(rest)),text(sorted(seen-FULL))))
        at_first=next((v for v in windows if v[0]==FIRST),None)
        for tag,selection in [('all',windows),('through600',[v for v in windows if v[0]+405<=last600]),
                              ('after600',[v for v in windows if v[0]>last600])]:
            for cond in ('any','same_reference_count'):
                if cond!='any' and not at_first:
                    continue
                rows=[v for v in selection if cond=='any' or v[3]==at_first[3]]
                summary.append((*key,tag,cond,int(bool(at_first)),at_first[3] if at_first else '',
                                at_first[1]==target and not at_first[2] if at_first else '',
                                len(rows),sum(len(a)>=5 for _,a,_,_,_ in rows),
                                sum(len(a)>=5 and not b for _,a,b,_,_ in rows),
                                sum(a==target and not b for _,a,b,_,_ in rows),
                                sum(len(a)==6 for _,a,_,_,_ in rows),
                                sum(23 in a for _,a,_,_,_ in rows)))
                if key==BASE and cond=='any':
                    for m in range(1,406):
                        both=[k for k,_,_,_,seen in rows if m in seen]
                        positions.append((tag,m,COL.get(m,''),len(rows),len(both),
                                          sum(days[key[0]][k+m]-days[key[0]][k]==679 for k in both)
                                          if m==23 else ''))
    save('copan_origins','k local_maximum events reference55 linked6 other8 linked other outside',starts)
    save('copan_windows','rotation samples horizon period condition first_eligible reference_at_first '
         'first_exact windows at_least5 at_least5_without_others exact_five_without_others six with23',summary)
    save('copan_lags','period lag column complete_starts matched pairs_679_days_at23',positions)


def run():
    hits,days,tracks=calculate()
    ids=publication(hits,days,tracks)
    audit(hits,days,ids)
    scan(hits,days)
    print('Copán lunar sample:',len(MOON),'umbral events tested at five times under',len(hits),'settings.')


if __name__=='__main__':
    run()

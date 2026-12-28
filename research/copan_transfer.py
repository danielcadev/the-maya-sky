"""Alternative starts, lunar versus solar targets and structured pair controls."""
from collections import Counter
from itertools import combinations
from math import comb
from statistics import median

from phase_evidence import forecast
from role_copan import (BASE, CLOCKS, FIRST, LAST, MOON, SITE, calculate, julian)
from role_evidence import (C, FIG, FULL, LIMIT, OUT, SELECT, SIX, SLOTS, r, save, sky, text)
from role_models import FIXED, MODELS, expand, compare_list

LO = r.window('0601-0802')[0]
STARTS = range(FIRST,LO-405)
READINGS = ('base55','plus23','plus_linked6','band5','band6','all69')
N=LAST-LO+1


def patterns(hits, days, tracks):
    active=hits[BASE]
    dates, pairs, signatures = [],[],Counter()
    by_month={m:0 for m in FULL}
    epochs=[a for a in sorted(active) if a+405<=LAST]
    for i,a in enumerate(epochs):
        seen={k-a for k in active if a<k<=a+405}
        for m in seen&FULL:
            by_month[m]|=1<<i
        c=seen&set(C)
        signatures[tuple(sorted(c))]+=1
        if len(c)==5 or len(c&SIX)>=5 or a in (FIRST,FIRST+135,FIRST+669):
            dates.append((a,julian(days['NASA'][a]),a-FIRST,(a-FIRST)%223,len(c),len(c&SIX),
                          text(sorted(c)),text(sorted(seen-FULL))))
        if 23 in seen:
            y=a+23
            timing=days['NASA'][y]-days['NASA'][a]
            weak=min(float(MOON[k]['umbral_magnitude']) for k in (a,y))
            pairs.append((a,y,julian(days['NASA'][a]),julian(days['NASA'][y]),timing,
                          MOON[a]['umbral_magnitude'],MOON[y]['umbral_magnitude'],weak,
                          round(tracks['NASA',a][0],4),round(tracks['NASA',y][0],4)))
    save('copan_patterns','k date elapsed_lunations saros_residue n14 n6 connectors outside',dates)
    save('copan_23','k_a k_b first_local second_local days magnitude_a magnitude_b weaker '
         'altitude_a_at_maximum altitude_b_at_maximum',pairs)
    save('copan_signatures','months n14 linked6 windows',((text(sig),len(sig),len(set(sig)&SIX),n)
                                                          for sig,n in sorted(signatures.items())))
    # Enumerate every choice of three nonoverlapping +88 links. Intersect integer
    # bitsets for the 430 origins. Five hits means exactly one of the six is absent.
    links=[(a,a+88) for a in SLOTS if a+88 in FULL]
    same=[]
    for triples in combinations(links,3):
        seq=tuple(x for link in triples for x in link)
        if len(set(seq))!=6:
            continue
        six_hits=(1<<len(epochs))-1
        five_hits=0
        for m in seq:
            value=by_month[m]
            five_hits=(five_hits&value)|(six_hits&~value)
            six_hits &= value
        first=sum(by_month[m]&1 for m in seq)
        same.append((text(seq),int(set(seq)==SIX),first,five_hits.bit_count(),
                     six_hits.bit_count(),(five_hits|six_hits).bit_count()))
    save('copan_link_controls','three_pairs linked_group at_first exactly5 all6 at_least5',same)
    assert len(epochs)==430 and len(pairs)==84
    print('Structured lunar reference:',len(same),'groups of six positions.')


def solar_copan():
    out=[]
    keys=('NASA','S5')
    sets={(curve,h,kind):set() for curve in keys for h in (0,3) for kind in ('all','larger')}
    sky.SITES['Copan']=SITE
    source=sky.tracks()
    for k,d in sorted(r.ECLIPSES.items()):
        if not FIRST<=k<=LAST:
            continue
        track=source[k]
        grid=sky.scan(track)[2]
        for curve in keys:
            dt=sky.clocks(k)[curve]
            obs=sky.Observer(track,'Copan',dt)
            contact=sky.interval(obs,grid)
            for h in (0,3):
                window=sky.limits(obs,contact,h) if contact else None
                if not window:
                    continue
                a,peak,b=window
                disk=obs.disk(peak)
                if disk.magnitude<=0:
                    continue
                out.append((k,d,curve,h,round(dt,4),round(disk.area,8),round(disk.altitude,4)))
                sets[curve,h,'all'].add(k)
                if disk.area>=.25:
                    sets[curve,h,'larger'].add(k)
    save('copan_solar','k eclipse_tt rotation horizon delta_t area sun_altitude',out)
    return sets


def code(target):
    return sum(1<<(k-LO) for k in target if LO<=k<=LAST)


def template(rule, positions):
    length=sum(r.RULES[rule])
    offsets=forecast(rule,positions,'retain')
    repeated=sum(1<<d for d in range(N+length) if d%length in offsets)
    return [(repeated>>i)&((1<<N)-1) for i in range(length)]


def at(values,a):
    return values[(LO-a)%len(values)]


def tally(u,v):
    return (sum(a>b for a,b in zip(u,v)),sum(a==b for a,b in zip(u,v)),
            sum(a<b for a,b in zip(u,v)))


def scores(hits,days):
    solar=solar_copan()
    printed={int(w['k_by_date'] or w['k_by_total']) for w in sky.rows('copan_table6',OUT)}
    assert len(printed)==27 and FIRST in STARTS and FIRST+669 in STARTS
    start_types= ('all','lunar','solar','published')
    settings=[BASE,('S5','any',0),('S5','any',3),('NASA','greatest',0)]
    masks={tag:{m:template(m,SELECT[tag]) for m in MODELS} for tag in READINGS}
    report, individual, grid, contrasts,phase,reference=[],[],[],[],[],[]
    for curve,test,h in settings:
        lunar=hits[curve,test,h]
        sun=solar[curve,h,'all']
        selected={key:[a for a in STARTS if key=='all' or a in epoch] for key,epoch in
                  zip(start_types,(None,lunar,sun,printed))}
        for strength in ('all','larger'):
            lunar_target={k for k in lunar if strength=='all' or float(MOON[k]['umbral_magnitude'])>=.25}
            for kind,goal in (('lunar',lunar_target),('solar',solar[curve,h,strength])):
                target=code(goal)
                key=(curve,test,h,strength,kind,target.bit_count())
                primary=(curve,test,h)==BASE and strength=='all'
                for tag in READINGS:
                    values={}
                    for model in MODELS:
                        cells=masks[tag][model]
                        stats=[((v&target).bit_count(),v.bit_count()) for v in cells]
                        values[model]=stats
                        for a in (FIRST,FIRST+135,FIRST+669):
                            z,w=at(stats,a)
                            report.append((*key,a,julian(days[curve][a]),int(a in lunar),int(a in sun),tag,
                                           model,z,w,target.bit_count()-z,w-z,round(100*z/w,6)))
                        if primary:
                            h0,w0=at(stats,FIRST)
                            phase.append((kind,tag,model,len(stats),min(s for s,_ in stats),
                                          median(s for s,_ in stats),max(s for s,_ in stats),h0,w0,
                                          sum(s>h0 for s,w in stats),sum(s==h0 for s,w in stats)))
                    if primary and tag=='base55':
                        for a in STARTS:
                            individual.append((kind,a,r.MONTHS[a],int(a in lunar),int(a in sun),int(a in printed),
                                               *(x for m in MODELS for x in at(values[m],a))))
                    for starts,pool in selected.items():
                        distributions={m:[at(values[m],a) for a in pool] for m in MODELS}
                        for m,series in distributions.items():
                            z=[x for x,_ in series]
                            top,low=max(z),min(z)
                            grid.append((*key,tag,starts,len(pool),m,low,median(z),top,
                                         round(sum(z)/len(z),6),sum(1 for t in z if t==target.bit_count())))
                        for a,b in [('223','358'),('223','405'),('358','405')]:
                            u,v=distributions[a],distributions[b]
                            counts=tally([x for x,_ in u],[x for x,_ in v])
                            cross=[x*y2-x2*y for (x,y),(x2,y2) in zip(u,v)]
                            contrasts.append((*key,tag,starts,len(pool),a,b,*counts,*tally(cross,[0]*len(cross)),
                                              sum(pair1[0]>pair2[0] and c>0 for pair1,pair2,c in zip(u,v,cross))))
                if primary:
                    reading={}
                    for model in FIXED:
                        cols={m:at(template(model,{m}),FIRST) for m in SLOTS}
                        bits=expand(cols)
                        reading[model]=[((b&target).bit_count(),b.bit_count()) for b in bits]
                    for a,b in [('223','358'),('223','405'),('358','405')]:
                        comp=compare_list(reading[a],reading[b],range(LIMIT))
                        reference.append((kind,a,b,LIMIT,*comp[:9]))
    hdr='rotation samples horizon strength target events '
    save('copan_projection',hdr+'origin local_lunar_day lunar_origin solar_origin selection model '
         'hits warnings misses unmatched hits_per100',report)
    save('copan_anchors',hdr+'selection origins count model min_hits median_hits max_hits mean_hits perfect',grid)
    save('copan_compare',hdr+'selection origins count a b more tied fewer higher_rate tied_rate lower_rate both',contrasts)
    save('copan_all_origins','target origin new_moon_ut lunar_origin solar_origin in_table6 '+
         ' '.join('hits_'+m+' warnings_'+m for m in MODELS),individual)
    save('copan_phases','target selection model phases min_hits median_hits max_hits first_hits first_warnings '
         'more_hits tied_hits',phase)
    save('copan_masks','target a b paired more tied fewer higher_rate tied_rate lower_rate both min_gain max_gain',reference)


if __name__=='__main__':
    hits,days,tracks=calculate()
    patterns(hits,days,tracks)
    scores(hits,days)
    print('Copán comparison on new moons from',r.MONTHS[LO],'to',r.MONTHS[LAST],N,'months.')

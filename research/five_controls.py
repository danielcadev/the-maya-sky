"""Selection effects in long-period and calendar-day comparisons."""
from collections import defaultdict
from fractions import Fraction
from itertools import product
from five_core import (BASE, DAY, FIXED, MONTH, RULES, SCALE, YEARS, forms, issued, issuers,
                       measures, names, r, save, signature, sky)
from five_bricker import FOUR
from five_calendar import calendars
from five_family import marked, moment, site_table, in_cycle
from role_models import pack


def samples():
    lo,hi = r.window(r.MAIN)
    solar = {k for k in site_table() if lo<=k<=hi}
    return {'north':solar, 'unselected':solar-set(marked()),
            'area25':solar&measures()['solar_area25'], 'selected8':set(marked())}


def quotient(h,w):
    return round(100*h/w,6)


def forward_days():
    # Cost counts the union of discrete civil dates. Repeated warning months
    # can have one or more date estimates from overlapping tables.
    days = calendars()
    editions = names('edited')
    matched, counts = [],[]
    def elapsed(n):
        return (n*MONTH+SCALE//2)//SCALE
    for year in YEARS:
        a = r.STARTS[year]
        start = moment(a)
        for (label,sel),rule in product(forms().items(),RULES):
            for period in (r.MAIN,'1301-1520'):
                lo,hi = r.window(period)
                schedule = issued(sel,rule,'retain',a,lo,hi)
                predictions = {k:issuers(k,a,rule,'retain',sel) for k in schedule}
                assert all(issuers_k for issuers_k in predictions.values())
                targets = {tag:q for tag,q in samples().items() if (period==r.MAIN)==(tag!='selected8')}
                for gmt in FOUR:
                    for name,ks in targets.items():
                        agree = set()
                        for k in schedule&ks:
                            if any((in_cycle(moment(k),gmt)-editions[m])%260<3 for m in predictions[k]):
                                agree.add(k)
                        matched.append((period,year,label,rule,gmt,name,len(ks),len(schedule),
                                        len(ks&schedule),len(agree),signature(agree)))
                # Never change the anchor row between successive uses of the table.
                for clock in ('fig1','guthe','direct','block11960'):
                    if clock=='block11960' and rule!='405':
                        continue
                    offsets = {}
                    for k,senders in predictions.items():
                        if clock=='direct':
                            ds = {elapsed(k-a)}
                        elif clock=='block11960':
                            ds = {11960*((k-a-m)//405)+DAY[m] for m in senders}
                        else:
                            ds = {elapsed(k-a-m)+days[clock][m] for m in senders}
                        offsets[k] = {start+t+j for t in ds for j in range(3)}
                    cost = len(set.union(*offsets.values()))
                    assert cost==sum(map(len,offsets.values()))
                    for row in range(3):
                        for name,ks in targets.items():
                            agree = {k for k in ks&schedule if moment(k)+row in offsets[k]}
                            counts.append((period,year,label,rule,clock,row+1,name,len(ks),len(schedule),cost,
                                           len(schedule&ks),len(agree),quotient(len(agree),cost),
                                           signature(agree) if name=='selected8' else ''))
    save('fixed_names','period anchor list rule correlation sample events warnings month_hits '
         'name_hits k_matches',matched)
    save('date_tests','period anchor list rule clock anchor_row sample events warnings warned_days '
         'month_hits date_hits hits_per100_days selected_matches',counts)


def fixed(ks,origin,sel,lo,hi):
    hits, warnings = [],[]
    for rule in FIXED:
        z = issued(sel,rule,'retain',origin,lo,hi)
        hits.append(len(z&ks))
        warnings.append(len(z))
    return hits,warnings


def score_flags(hits,warnings):
    f = [Fraction(h,n) for h,n in zip(hits,warnings)]
    return (int(hits[1]>max(hits[0],hits[2])),int(f[1]>max(f[0],f[2])))


def sensitivity():
    geo,anchor = [],[]
    lo,hi = r.window('1201-1500')
    possible = sorted(k for k in site_table() if '1000'<=r.ECLIPSES[k][:4]<='1150')
    assert len(possible)==52 and lo-max(possible)>405
    for tag,s in forms().items():
        for a in possible:
            base = in_cycle(moment(a))
            for kind in ('solar_north','solar_area25'):
                goal = {k for k in measures()[kind] if lo<=k<=hi}
                h,w = fixed(goal,a,s,lo,hi)
                anchor.append((tag,r.ECLIPSES[a],a,int((base-BASE)%260<3),kind,len(goal),
                               *h,*w,*score_flags(h,w)))
    lo,hi = r.window(r.MAIN)
    targets = defaultdict(set)
    for w in sky.rows('sky'):
        k = int(w['k'])
        if lo<=k<=hi and w['site'] in sky.NORTH and w['overlap']=='1':
            for selector in ('overlap','area25','area50'):
                if w[selector]=='1':
                    targets[w['curve'],w['horizon'],selector].add(k)
    assert len(targets)==18*3
    for (tag,s),year in product(forms().items(),YEARS):
        for (curve,horiz,kind),ks in sorted(targets.items()):
            hits,warnings = fixed(ks,r.STARTS[year],s,lo,hi)
            geo.append((tag,year,curve,horiz,kind,len(ks),*hits,*warnings,*score_flags(hits,warnings)))
    fields = ' events hits223 hits358 hits405 w223 w358 w405 more_hits higher_rate'
    save('origin_scores','list start k base_name_fits584283 kind'+fields,anchor)
    save('geometry_scores','list anchor deltaT horizon kind'+fields,geo)


def rotated():
    # Circular translation preserves the within-sample gaps, including the wrap.
    # The first 4,050 months include ten exact 405-month blocks.
    lo,hi0 = r.window(r.MAIN)
    output, pairs, blocks = [],[],[]
    for hi in (hi0,lo+4050-1):
        n = hi-lo+1
        for kind in ('solar_north','solar_area25'):
            ks = {k for k in measures()[kind] if lo<=k<=hi}
            initial = pack(ks,lo)
            for (tag,s),year in product(forms().items(),YEARS):
                a = r.STARTS[year]
                hist, cost = {},{}
                for rule in FIXED:
                    z = issued(s,rule,'retain',a,lo,hi)
                    q = pack(z,lo)
                    cost[rule] = len(z)
                    target = initial
                    v = []
                    for shift in range(n):
                        v.append((target&q).bit_count())
                        target = (target>>1)|((target&1)<<(n-1))
                    assert target==initial and sum(v)==len(z)*len(ks)
                    hist[rule] = v
                    output.append((n,kind,tag,year,rule,len(ks),len(z),v[0],min(v),max(v),
                                   sum(x>=v[0] for x in v),sum(x==v[0] for x in v)))
                    if n==4050:
                        blocks.append((kind,tag,year,rule,*v[::405]))
                for rival in ('223','405'):
                    gains = [u-v for u,v in zip(hist['358'],hist[rival])]
                    rates = [u*cost[rival]-v*cost['358'] for u,v in zip(hist['358'],hist[rival])]
                    pairs.append((n,kind,tag,year,rival,gains[0],min(gains),max(gains),
                                  sum(z>=gains[0] for z in gains),sum(z>=rates[0] for z in rates),
                                  sum(x>=gains[0] and y>=rates[0] for x,y in zip(gains,rates))))
    save('rotations','months kind list anchor rule events warnings observed minimum maximum '
         'at_least tied',output)
    save('rotation_gains','months kind list anchor rival observed_delta minimum_delta maximum_delta '
         'hit_delta_ge rate_delta_ge both_ge',pairs)
    save('rotation_blocks','kind list anchor rule '+' '.join('s'+str(i*405) for i in range(10)),blocks)


if __name__=='__main__':
    forward_days()
    sensitivity()
    rotated()
    print('Retimed clocks, origin controls, 18 sky scenarios and circular shifts checked.')

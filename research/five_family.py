"""Is the 1 Cimi triplet diagnostic when real months are preserved?"""
from collections import Counter
from itertools import product
from five_core import (BASE, DATA, FULL, GRACE, RULES, YEARS, forms, issuers, measures, names,
                       ordinal, r, rows, save, sign_name, signature, sky, text, wraparound)
from five_madrid import NAMES, in_cycle, site_table
from five_bricker import FOUR

CIMI = ordinal(1,'Cimi')
REF = r.STARTS[1083]
Y = '1301-1520'
FAM = {340,23,111}


def family(m):
    return tuple(wraparound(m+step,405) for step in (-88,0,88))


def moment(k):
    return next(iter(site_table()[k].values()))[0]


def uxmal():
    v = {int(w['k']):float(w['magnitude']) for w in sky.rows('sky')
         if w['site']=='Uxmal' and w['curve']=='S5' and w['horizon']=='3' and w['overlap']=='1'}
    for w in rows('local_sky',r.OUT):
        if w['date'][:4]>'1500' and w['site']=='Uxmal' and w['curve']=='NASA' and w['horizon']=='3':
            v[int(w['k'])]=float(w['magnitude'])
    assert set(v)=={k for k,local in site_table().items() if 'Uxmal' in local}
    return v


def marked():
    return [r.LOOKUP[w['julian_date']] for w in rows('madrid_names',DATA) if w['madrid_page']]


def evidence(magnitudes):
    data, comparisons = [],[]
    masks = forms()
    for w in rows('madrid_names',DATA):
        k = r.LOOKUP[w['julian_date']]
        n = in_cycle(moment(k))
        assert n==ordinal(w['number'],NAMES[int(w['sign_1_imix'])-1])
        assert (n-CIMI)%260<3 if w['madrid_page'] else n==ordinal(3,'Kan')
        m = wraparound(k-REF,405)
        reading = names('edited').get(m)
        data.append((k,r.ECLIPSES[k],sign_name(n),w['madrid_page'],w['magnitude'],magnitudes[k],
                     max(z[2] for z in site_table()[k].values()),m,sign_name(reading) if reading is not None else '',
                     int(m in FAM),(n-CIMI)%260+1 if (n-CIMI)%260<3 else '',
                     *(int(m in s) for s in masks.values())))
    for y,rule,policy in product(YEARS,RULES,GRACE):
        for name,sel in {**masks,'all69':FULL}.items():
            days = marked()
            sets = [issuers(k,r.STARTS[y],rule,policy,sel) for k in days]
            obs = sum(bool(t) for t in sets)
            without = sum(bool(set(t)-{23}) for t in sets)
            fold = sum(23 in t for t in sets)
            agreement = [sum(any((in_cycle(moment(k),gmt)-names('edited')[m])%260<3
                              for m in senders) for k,senders in zip(days,sets)) for gmt in FOUR]
            comparisons.append((y,rule,policy,name,len(days),obs,fold,obs-without,*agreement,
                                *(' '.join(map(str,p)) for p in sets)))
    save('family_dates','k julian name page printed_mag uxmal_mag max_area month405 first_name '
         'in_family day_in_23 base55 band5 band6 upper3',data)
    save('family_models','anchor rule retention list events hits issued23 unique23 '+
         ' '.join('name_'+str(c) for c in FOUR)+' '+' '.join('issuer_'+r.ECLIPSES[k] for k in marked()),comparisons)


def sets_of_three(magnitudes):
    grand, windows, family_profile = [],[],[]
    for era in (Y,r.MAIN):
        lo,hi = r.window(era)
        samples = {'north':set(site_table()),'area25':measures()['solar_area25'],
                   'Uxmal': set(magnitudes),'mag25':{k for k,v in magnitudes.items() if v>.25}}
        for label,candidates in samples.items():
            ks = [k for k in sorted(candidates) if lo<=k<=hi]
            for gmt in FOUR:
                indices = {k:in_cycle(moment(k),gmt) for k in ks}
                mt = {k:wraparound(k-REF,405) for k in ks}
                count = Counter(indices.values())
                window = [sum(count[(j+x)%260] for x in range(3)) for j in range(260)]
                target = {k for k in ks if (indices[k]-CIMI)%260<3}
                actual = {k for k in ks if mt[k] in FAM}
                head = era,label,gmt
                windows.extend((*head,j,sign_name(j),n,signature(m for m,x in names('edited').items() if x==j))
                               for j,n in enumerate(window))
                profiles = []
                for m,d in sorted(names('edited').items()):
                    positions = family(m)
                    listed = int(set(positions)<=FULL)
                    predicted = {k for k in ks if mt[k] in positions}
                    have = {k for k in ks if (indices[k]-d)%260<3}
                    profiles.append((m,len(have),len(predicted),len(predicted&have),listed))
                    family_profile.append((*head,m,sign_name(d),text(positions),listed,len(have),
                                           len(predicted),len(predicted&have),int(have==predicted and bool(have))))
                grand.append((*head,len(ks),len(target),len(actual),len(target&actual),len(target&set(marked())),
                              sum(n>=len(target) for n in window),
                              sum(h>=len(target) for m,h,p,j,b in profiles),
                              sum(b and p==h==j and h>=len(target) for m,h,p,j,b in profiles),
                              signature(target),signature(actual)))
    save('family_windows','period sample correlation ordinal name events columns',windows)
    save('family_controls','period sample correlation center name family written named_events '
         'mapped_events both identical_nonempty',family_profile)
    save('family_totals','period sample correlation sample_size named_events mapped_events both '
         'in_milbrath windows_ge written_ge complete_families_identical_ge named_k mapped_k',grand)


def shifts():
    shifts, positions, links = [],[],[]
    choices = forms()
    goals = marked()
    for j in range(405):
        a = REF+j
        sel = {wraparound(k-a,405) for k in goals}
        positions.append((j,wraparound(23-j,405),signature(sel),int(sel<=FULL),
                          *(int(sel<=s) for s in choices.values())))
    eligible = sorted(k for k in site_table() if '1000'<=r.ECLIPSES[k][:4]<='1150')
    for a in eligible:
        idx = [wraparound(k-a,405) for k in goals]
        for gmt in FOUR:
            base = in_cycle(moment(a),gmt)
            match = [m for k,m in zip(goals,idx) if m in FULL and
                     (in_cycle(moment(k),gmt)-names('edited')[m])%260<3]
            shifts.append((a,r.ECLIPSES[a],gmt,sign_name(base),int((base-BASE)%260<3),a-REF,
                           text(idx),sum(m in FULL for m in idx),len(match),
                           *(sum(m in s for m in idx) for s in choices.values())))
    for delta in (88,135,223,358,405,669):
        for period in (Y,r.MAIN,'0301-1500'):
            lo,hi = r.window(period)
            for sample,ks in [('north',site_table()),('world',r.ECLIPSES)]:
                def d(k):
                    return moment(k) if sample=='north' else r.jdn(r.ECLIPSES[k])
                times = Counter(d(k+delta)-d(k) for k in ks if lo<=k and k+delta<=hi and k+delta in ks)
                for gap,n in sorted(times.items()):
                    links.append((period,sample,delta,gap,(gap+130)%260-130,n))
    save('family_phases','shift center members written base55 band5 band6 upper3',positions)
    save('family_origins','k date correlation name matches_base delta1083 months written_hits '
         'name_hits base55 band5 band6 upper3',shifts)
    save('family_intervals','period sample months gap label_shift pairs',links)


if __name__=='__main__':
    mag=uxmal()
    evidence(mag)
    sets_of_three(mag)
    shifts()
    print('All 260 calendar windows, 405 phases and alternative local starts checked.')

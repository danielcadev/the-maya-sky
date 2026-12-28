"""Compare the selected combination of names and month residues outside its date range."""
from collections import Counter
from five_core import BASE, DATA, FIXED, FULL, forms, names, r, rows, save, sign_name, wraparound
from five_family import CIMI, FAM, FOUR, REF, in_cycle, marked, moment, site_table, uxmal
from five_madrid import jdn
from five_bricker import sources


def test():
    areas, details, rank = [], [], []
    profile = uxmal()
    # Use the same local civil definition for non-eclipse months as for the
    # Bricker check, now extended to every conjunction. A peak is a different clock.
    minutes = {int(w['k']):jdn(w['date'])+int((int(w['ut'][:2])*60+int(w['ut'][3:])-89.77*4)//1440)
               for w in rows('new_moons',DATA.parent/'restarts')}
    assert all(sources()['Uxmal'][k]==t for k,t in minutes.items() if k in r.ECLIPSES)
    samples = {'all_conjunctions':minutes,
               'world_at_conjunction':{k:minutes[k] for k in r.ECLIPSES},
               'north_at_conjunction':{k:minutes[k] for k in site_table()},
               'north_at_peak':{k:moment(k) for k in site_table()},
               'Uxmal_magnitude':{k:moment(k) for k,v in profile.items() if v>.25}}
    week = names('edited')
    for k in sorted(site_table()):
        n = in_cycle(moment(k))
        m = wraparound(k-REF,405)
        if (n-CIMI)%260>=3 and m not in FAM:
            continue
        details.append((k,r.ECLIPSES[k],m,sign_name(n),int((n-CIMI)%260<3),int(m in FAM),
                        (n-week[m])%260+1 if m in FULL and (n-week[m])%260<3 else '',
                        profile.get(k,''),max(a[2] for a in site_table()[k].values()),int(k in marked())))
    for era in ('0301-1082','1083-1300','1301-1520','1521-1900',r.MAIN,'0301-1900'):
        lo,hi = r.window(era)
        for key,dates in samples.items():
            win = {k:t for k,t in dates.items() if lo<=k<=hi}
            mapped = {k for k in win if wraparound(k-REF,405) in FAM}
            for gmt in FOUR:
                nd = {k:in_cycle(t,gmt) for k,t in win.items()}
                named = {k for k,x in nd.items() if (x-CIMI)%260<3}
                larger = {k for k,x in nd.items() if (x-CIMI)%260<13}
                areas.append((era,key,gmt,len(win),len(larger),len(named),len(mapped),
                              len(named&mapped),len(named-mapped),len(mapped-named)))
    for gmt in FOUR:
        for tag in forms():
            for kind in ('solar_north','solar_area25'):
                values = [w for w in rows('origin_scores') if w['list']==tag and w['kind']==kind]
                for required in (0,1):
                    totals = Counter()
                    for w in values:
                        k = int(w['k'])
                        if required and (in_cycle(moment(k),gmt)-BASE)%260>=3:
                            continue
                        hs = {u:int(w['hits'+u]) for u in FIXED}
                        ns = {u:int(w['w'+u]) for u in FIXED}
                        passed = [u for u in FIXED if all(hs[u]>hs[v] and hs[u]*ns[v]>hs[v]*ns[u]
                                                         for v in FIXED if v!=u)]
                        totals[passed[0] if passed else 'other']+=1
                    rank.append((gmt,tag,kind,required,sum(totals.values()),*(totals[k] for k in (*FIXED,'other'))))
    save('triplet_dates','k julian month name in_triplet in_family row_at_month uxmal_magnitude '
         'max_area in_selected8',details)
    save('triplet_transfer','period sample correlation events trecena named family both '
         'named_only family_only',areas)
    save('origin_rank','correlation list sample restrict_base starts best223 best358 best405 other',rank)


if __name__=='__main__':
    test()
    print('Checked the three-day sequence at all conjunctions and later dates.')

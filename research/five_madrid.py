"""Cross-check selected modern associations with the Madrid page ranges and Dresden dates."""
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import accumulate, product
from calendar_evidence import GMTS, NAMES, maya_date
from prepare_restarts import jdn
from five_core import (BASE, DATA, DAY, FIXED, FULL, YEARS, active, forms, issued, measures, names,
                       ordinal, r, rows, save, sign_name, signature, sky, text)

PAGES = rows('madrid_pages',DATA)
PAGE = {i:int(w['page']) for w in PAGES for i in range(int(w['first_offset']),int(w['last_offset'])+1)}
NARROW = {i for i,p in PAGE.items() if p in (12,13,17)}
BROAD = {i for i in PAGE if PAGE[i//13*13] in (12,13,17)}
MARKS = {'pages':NARROW,'trecenas':BROAD,'union':NARROW|BROAD}
DISC = (-7177,-6772,-6766,-6367)
TRIAL = {'0311-01-20':'1311-01-20','1329-07-07':'1329-07-27',
         '1395-02-01':'1394-02-01','1395-07-28':'1394-07-28'}


def in_cycle(day,gmt=584283):
    return (day-gmt+ordinal(4,'Ahau'))%260


def marks(used,rows):
    return {(j-z)%65 for j in used for z in range(rows)}


def longest(allowed,steps):
    def walk(t,stack):
        if t not in allowed:
            return 0
        if t in stack:
            return 1000
        return 1+max(walk((t+h)%65,stack|{t}) for h in steps)
    count = max(walk(j,set()) for j in allowed)
    return count if count<1000 else 'cycle'


def step_runs():
    assert len(PAGE)==65 and len(NARROW)==31 and len(BROAD)==39
    assert [sign_name(i) for i in range(0,260,65)]==['1 Imix','1 Cimi','1 Chuen','1 Cib']
    results, trials, calendar, nulls = [],[],[],[]
    sets = defaultdict(list)
    for (label,marks0),allow,choices in product(MARKS.items(),(1,3),((177,178),(176,177,178,179))):
        marked = marks(marks0,allow)
        four = Counter()
        exact = Counter()
        for steps in product(choices,repeat=4):
            pts = list(accumulate(steps,initial=0))
            starts = [i for i in range(65) if all((i+v)%65 in marked for v in pts)]
            exact_set = [(i,b,z) for i in starts for b,z in product(choices,repeat=2)
                         if (i-b)%65 not in marked and (i+pts[-1]+z)%65 not in marked]
            four[steps] = len(starts)
            exact[steps] = len(exact_set)
            if len(choices)==2:
                trials.append((label,allow,text(steps),pts[-1],len(starts),text(starts),
                               len(exact_set),signature(set(p[0] for p in exact_set))))
        geom = (label,allow,text(choices),len(marked),longest(marked,choices))
        results.append((*geom,len(four)*65,sum(four.values()),len(four)*65*len(choices)**2,sum(exact.values())))
        if len(choices)>2:
            continue
        for head in (76,211):
            labs = names('edited')
            start,seq = labs[head],[labs[head+6*j] for j in range(6)]
            before = [(labs[head]-v)%260 for v in (177,178)]
            tally = []
            for shift in range(65):
                vs = [(v+shift)%65 in marked for v in seq]
                select = sum(vs[:5])
                tally.append(select)
                calendar.append((label,allow,head,shift,text((v+shift)%65 for v in seq),
                                 text(int(v) for v in vs),select,int(select==5 and not vs[5]),
                                 int(select==5 and not vs[5] and any((v+shift)%65 not in marked for v in before))))
            sets[label,allow].append(tally)
    for (label,allow), (left,right) in sets.items():
        assert len(left)==len(right)==65
    # Keep the three lengths, their order and total coverage. Move only blank spaces.
    for lengths in ((13,8,10),(13,13,13)):
        space = 65-sum(lengths)
        control = Counter()
        for g1 in range(space+1):
            for g2 in range(space-g1+1):
                l1,l2,l3 = lengths
                starts = (0,l1+g1,l1+g1+l2+g2)
                include = {s+i for s,n in zip(starts,lengths) for i in range(n)}
                positions = {i for i in include if all((i+h)%65 in include for h in (178,355,532,709))}
                ok = {i for i in positions if (i+886)%65 not in include}
                two = {i for i in ok if (i+DAY[211]-DAY[76])%65 in ok}
                control[len(positions),len(ok),len(two)]+=1
        nulls.extend((text(lengths),*key,n) for key,n in sorted(control.items()))
    save('madrid_sequences','reading day_choices steps marked maximum windows5 all5 windows7 exact5',results)
    save('madrid_steps','reading day_choices steps span count5 starts5 exact_count exact_starts',trials)
    save('madrid_shifts','reading day_choices start_month shift positions mask core_count '
         'five_then_off flanks_possible',calendar)
    save('madrid_controls','lengths all5 five_then_off paired_five_then_off layouts',nulls)


@lru_cache(None)
def site_table():
    by = defaultdict(dict)
    for row in sky.rows('sky'):
        if row['site'] in sky.NORTH and row['curve']=='S5' and row['horizon']=='3' and row['overlap']=='1':
            by[int(row['k'])][row['site']] = (int(row['local_jdn']),row['local_mean_time'],float(row['area']))
    # The prior project uses NASA Besselian results beyond the end of the JPL set.
    for row in rows('local_sky',r.OUT):
        if row['curve']=='NASA' and row['horizon']=='3' and row['date'][:4]>'1500':
            by[int(row['k'])][row['site']] = (int(row['local_jdn']),'',float(row['area']))
    assert set(by)==measures()['solar_north']
    return dict(by)


def reported():
    table, totals, align, hits = [], [], [], []
    history = defaultdict(list)
    for i,w in enumerate(rows('madrid_rows',DATA),1):
        raw = w['date_as_printed']
        use = TRIAL.get(raw,raw)
        assert (raw in r.LOOKUP)==(use==raw)
        k = r.LOOKUP[use]
        lit = ordinal(w['number'],NAMES[int(w['sign_1_imix'])-1])
        d = in_cycle(jdn(use))
        tag = w['tagged_page']
        vis = bool(w['magnitude'])
        derived = str(PAGE[lit%65]) if lit%65 in NARROW else ''
        t = 1 if use[:4]<'1400' else 2
        history[t].append((k,lit,d,vis,bool(tag)))
        table.append((t,i,raw,use,int(raw==use),k,sign_name(lit),sign_name(d),int(lit==d),
                      tag,derived,int(tag==derived),int(vis),int(k in site_table()),
                      int(k in measures()['solar_area25'])))
    for t,batch in history.items():
        start,end = ((1301,1399) if t==1 else (1400,1520))
        assert len({b[0] for b in batch})==len(batch)
        allsolar = {k for k,d in r.ECLIPSES.items() if start<=int(d[:4])<=end}
        totals.append((t,start,end,len(batch),sum(p[3] for p in batch),sum(p[4] for p in batch),
                       sum(p[3] and p[4] for p in batch),sum(p[0] in site_table() for p in batch),
                       len(allsolar),len(allsolar&site_table().keys()),len(allsolar&measures()['solar_area25'])))
        groups = {'printed':[(k,lit) for k,lit,d,vis,tag in batch],
                  'reported_visible':[(k,lit) for k,lit,d,vis,tag in batch if vis],
                  'trial_dates':[(k,d) for k,lit,d,vis,tag in batch],
                  'all_global':[(k,in_cycle(jdn(r.ECLIPSES[k]))) for k in sorted(allsolar)],
                  'all_north':[(k,in_cycle(next(iter(site_table()[k].values()))[0]))
                               for k in sorted(allsolar&site_table().keys())]}
        for key,ls in groups.items():
            for n,z in MARKS.items():
                trials = [sum((d+i)%65 in z for k,d in ls) for i in range(65)]
                align.append((t,key,n,len(ls),trials[0],min(trials),max(trials),
                              sum(c>=trials[0] for c in trials),text(trials)))
        for key,place in [('all',set(r.ECLIPSES)),('geometric',set(site_table())),
                          ('printed_visible',{p[0] for p in batch if p[3]})]:
            target = {k for k,lit,d,vis,tag in batch if k in place}
            for tag,s in forms().items():
                for y,rule in product(YEARS,FIXED):
                    alerts = issued(s,rule,'retain',r.STARTS[y],min(allsolar),max(allsolar))
                    hits.append((t,key,tag,y,rule,len(target),len(alerts&target),len(alerts),
                                 len(allsolar&site_table().keys()&alerts)))
    save('madrid_audit','table row printed candidate exact_join k printed_name computed_name '
         'same_name printed_tag inferred_tag same_tag magnitude_given north area25',table)
    save('madrid_totals','table start end rows visible tagged tagged_visible northern_rows '
         'solar_all north_all north25_all',totals)
    save('madrid_rotations','table sample reading dates aligned minimum maximum rotations_at_least '
         'all_65_scores',align)
    save('madrid_models','table sample list anchor rule selected covered_selected warnings '
         'covered_all_north',hits)


def matches(t,kind='edited'):
    return {m:(t-v)%260+1 for m,v in names(kind).items() if (t-v)%260<3}


def tag_string(arr):
    return text(str(k)+'/'+str(v) for k,v in sorted(arr.items()))


def illustrations():
    audit,month,alignment,geometry = [],[],[],[]
    for k in DISC:
        for site,(day,time,area) in site_table().get(k,{}).items():
            geometry.append((k,r.ECLIPSES[k],site,day,time,area))
        if k not in site_table():
            geometry.append((k,r.ECLIPSES[k],'none','','',''))
        for gmt in (*GMTS,584284):
            for boundary in ('midnight','noon'):
                if not site_table().get(k) and boundary!='midnight':
                    continue
                d = jdn(r.ECLIPSES[k])-int(boundary=='noon')
                idx = in_cycle(d,gmt)
                audit.append((k,r.ECLIPSES[k],gmt,boundary,d,sign_name(idx),idx%65,PAGE[idx%65],
                              tag_string(matches(idx,'raw')),tag_string(matches(idx))))
    for y,shift in product(YEARS,(0,88)):
        a = r.STARTS[y]+shift
        for k in DISC:
            q,m = divmod(k-a,405)
            gap = jdn(r.ECLIPSES[k])-jdn(r.ECLIPSES[a])
            for rule in FIXED:
                all_m = {j for j,step in active(k,a,rule)}
                month.append((y,shift,r.ECLIPSES[a],k,r.ECLIPSES[k],rule,signature(all_m),signature(all_m&FULL),
                              *(signature(all_m&s) for s in forms().values())))
            for gmt in (*GMTS,584284):
                an = in_cycle(jdn(r.ECLIPSES[a]),gmt)
                for bound in ('midnight','noon'):
                    if bound=='noon' and not site_table().get(k):
                        continue
                    sub = int(bound=='noon')
                    dn = in_cycle(jdn(r.ECLIPSES[k])-sub,gmt)
                    av = (an-BASE)%260+1 if (an-BASE)%260<3 else ''
                    mv = matches(dn).get(m,'')
                    assert m in FULL
                    alignment.append((y,shift,a,r.ECLIPSES[a],k,r.ECLIPSES[k],q,m,gmt,bound,
                                      sign_name(an),av,sign_name(dn),mv,int(bool(av and mv)),gap-sub,
                                      gap-sub-q*11960-DAY[m],gap-sub-q*11959-DAY[m]))
    save('madrid_geometry','k date_tt site local_jdn local_mean_time fraction_area',geometry)
    save('madrid_labels','k date_tt correlation day_boundary day_number name offset65 page raw_matches '
         'edited_matches',audit)
    save('madrid_issuers','anchor shift date_start k date_tt rule all_origins listed base55 band5 band6 upper3',month)
    save('madrid_405','anchor shift k_start date_start k date_tt cycles station correlation boundary '
         'start_name start_row end_name end_row rows_both elapsed residual11960 residual11959',alignment)


def recurrence():
    out,summary,labels = [],[],[]
    source = site_table()
    for k in sorted(source):
        u = k+405
        if u not in source:
            continue
        a,b = source[k],source[u]
        assert len({d for d,time,area in a.values()})==len({d for d,time,area in b.values()})==1
        d,e = next(iter(a.values()))[0],next(iter(b.values()))[0]
        common = a.keys()&b.keys()
        s25 = {q for q in common if min(a[q][2],b[q][2])>=.25}
        x,y = in_cycle(d),in_cycle(e)
        out.append((k,r.ECLIPSES[k],u,r.ECLIPSES[u],e-d,sign_name(x),sign_name(y),
                    int(x==y),int(bool(common)),int(bool(s25)),text(sorted(common)),text(sorted(s25))))
    for period in ('0301-1500',r.MAIN,'0301-1900'):
        lo,hi = r.window(period)
        for sub in ('union','same_site','same_site25'):
            pool = [w for w in out if lo<=w[0] and w[2]<=hi and
                    (sub=='union' or w[8 if sub=='same_site' else 9])]
            same = [w for w in pool if w[7]]
            assert all(w[4]==11960 for w in same)
            ctr = Counter(w[5] for w in same)
            summary.append((period,sub,len(pool),len(same),len(ctr),ctr['1 Cimi'],ctr['13 Chicchan'],
                            sum(k+405 in r.ECLIPSES for k in r.ECLIPSES if lo<=k and k+405<=hi)))
            labels.extend((period,sub,sign_name(i),ctr[sign_name(i)],tag_string(matches(i))) for i in range(260))
    save('same_405','k1 date1 k2 date2 day_gap label1 label2 equal same_site same_site25 sites sites25',out)
    save('same_totals','period sample pairs same_label distinct_labels one_cimi thirteen_chicchan all_global_pairs',summary)
    save('same_labels','period sample label count edited_matches',labels)


if __name__=='__main__':
    step_runs()
    reported()
    illustrations()
    recurrence()
    print('Madrid page ranges, published rows and selected dates checked.')

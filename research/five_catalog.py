"""Out-of-period checks on the geometry of Eclipse Table fives."""
from collections import Counter
from itertools import combinations
from five_core import FIG,FULL,ROOT,rows,save,signature
from five_lunar_case import FIVE,LIMITS

PERIODS={'early':(-1999,300),'central':(301,1900),'late':(1901,3000),'all':(-1999,3000)}
LEFT=tuple(76+j for j in FIVE)
RIGHT=tuple(211+j for j in FIVE)
FLANKS=(70,106,205,241)
CENTERS=tuple(sorted({0,6,12,29,70,106,205,241,340}|(FULL-FIG)))


def joined(kind):
    raw=rows(kind,ROOT/'data/catalog')
    raw+=rows('lunar' if kind=='LE' else 'eclipses',ROOT/('data/roles' if kind=='LE' else 'data/restarts'))
    z=sorted((int(w['k']),int(w['number']),int(w['year'] if 'year' in w else
         (w['date_tt'] if kind=='LE' else w['date'])[:4]),w['type'][0],
         float(w['umbral_magnitude']) if kind=='LE' else 0.) for w in raw)
    assert [t[1] for t in z]==list(range(1,1+{'LE':12064,'SE':11898}[kind]))
    assert len({t[0] for t in z})==len(z)
    if kind=='LE':
        assert all((w[4]>=0)==(w[3]!='N') for w in z)
        assert sum(w[3]=='N' for w in z)==4378
    return z


def run():
    info,summary,subsets,test,events,frequencies,displaced=[],[],[],[],[],[],[]
    for code in ('LE','SE'):
        z=joined(code)
        for tag,(start,stop) in PERIODS.items():
            vals=[v for v in z if start<=v[2]<=stop]
            notes={k:(n,y,t,u) for k,n,y,t,u in vals}
            lo,hi=vals[0][0],vals[-1][0]
            totals=Counter(t for k,n,y,t,u in vals)
            info.append((tag,start,stop,code,lo,hi,len(vals),*(totals[x] for x in 'PTNAH')))
            samples={'solar':set(notes)} if code=='SE' else {
                'all_lunar':set(notes),**{('umbral' if not mag else 'min'+str(mag)):
                     {k for k,(n,y,t,u) in notes.items() if t!='N' and u>=mag} for mag in LIMITS}}
            for kind,s in samples.items():
                equal={k for k in s if all(k+j in s for j in FIVE)}
                bounded={k for k in equal if k>=lo+6 and k+30<=hi and k-6 not in s and k+30 not in s}
                gap={k for k in s if k+5 in s}
                mixed={k for k in s if all(k+j in s for j in (6,12,17,23))}
                starts={k-76 for k in equal if lo+76<=k<=hi-329 and k+135 in equal}
                both={k-76 for k in bounded if k+135 in bounded}
                exact={k for k in starts if all(k+m not in s for m in FLANKS)}
                assert exact=={k for k in both if lo<=k<=hi-405}
                head=(tag,kind)
                summary.append((*head,len(s),len(gap),len(mixed),len(equal),len(bounded),
                    sum(k+29 in bounded for k in bounded),len(both),len(starts),len(exact),
                    *(sum(k+m in s for k in exact) for m in (0,23,29,158,293))))
                if kind=='umbral':
                    for k in sorted(gap):
                        events.append((*head,k,notes[k][0],notes[k][1],notes[k][3],notes[k+5][0],
                                       notes[k+5][1],notes[k+5][3],int(k-12 in mixed),
                                       int(k-24 in bounded and k+5 in bounded)))
                for k in sorted(exact):
                    active=sorted(q for q in range(406) if k+q in s)
                    test.append((*head,k,notes[k+76][0],notes[k+76][1],
                                 *(int(k+m in s) for m in (0,23,29,158,293)),len(active),
                                 signature(set(active)&(FULL-FIG)),signature(set(active)-FULL-{0})))
                for count in range(5):
                    for focus in combinations(FLANKS,count):
                        values=({k for k in starts if all(k+j not in s for j in focus)}
                                if count else starts)
                        subsets.append((*head,count,signature(focus),len(values),sum(k+23 in s for k in values)))
                for scope,origins in [('core',starts),('bounded',exact)]:
                    for j in CENTERS:
                        yes=sum(k+j in s for k in origins)
                        frequencies.append((*head,scope,len(origins),j,yes,len(origins)-yes))
                if kind=='umbral':
                    # Descriptive transfer with the separation varied and the
                    # whole-table boundary held fixed for each tested start.
                    for g in range(29,300):
                        a={k-76 for k in bounded if lo+76<=k<=hi-329 and k+g in bounded}
                        displaced.append((*head,g,len(a),sum(k+23 in s for k in a)))
    save('catalog_sources','sample start_year stop_year catalog lo hi events P T N A H',info)
    save('catalog_pairs','sample target events gaps5 mixed five_windows exact5 doubles29 doubles135 '
         'full405_core full405_exact at0 at23 at29 at158 at293',summary)
    save('catalog_flanks','sample target constraints excluded starts at23',subsets)
    save('catalog_origins','sample target origin_k number76 year76 at0 at23 at29 at158 at293 events '
         'connectors outside_table',test)
    save('catalog_five_months','sample target k number1 year1 magnitude1 number2 year2 magnitude2 '
         'inside_mixed inside_double',events)
    save('catalog_offsets','sample target group origins station hits missing',frequencies)
    save('catalog_separation','sample target separation starts at23',displaced)
    print('Joined all 12,064 lunar and 11,898 solar eclipse numbers and checked four period definitions.')


if __name__=='__main__':
    run()

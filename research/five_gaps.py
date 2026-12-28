"""A five-month step across overlapping tables. No eclipse year is needed for the bound."""
from collections import defaultdict
from itertools import combinations, product
from five_core import (CYCLE, FIXED, FULL, GRACE, NODE, RULES, SCALE, TICKS, WIDTH, YEARS,
                       active, forms, measures, positions, r, rows, save, text)
from five_bricker import OFFSETS, ORIGIN, sources
from five_calendar import calendars, phase
from five_bbw import MARKS, ECLIPSES

GAPS=tuple(map(int,FIXED))
SIGNALS={'pair':(0,5),'mixed':OFFSETS}
LISTS=forms()
FAMILIES={'labels':('base55','band5','band6'),'guthe':('base55','band6','upper3')}
SOURCE='clock node rule pattern restriction assignments least_days origins station_months shared_ok split_least split_ok'
# The origins in each witness are relative to the first event, in months.


def spans(months,values):
    pts=sorted(set(values[m]%CYCLE for m in months if m in values))
    if not pts: return 0
    return CYCLE-max(b-a for a,b in zip(pts,pts[1:]+[CYCLE+pts[0]]))


def clocks(step):
    return {**{k:phase(d,step) for k,d in calendars().items()},
            **{k:positions(k,step) for k in ('raw','bridge')}}


def options(when,period,prev,offsets,grace=405):
    # Event zero occurs 'when' months after the latest strictly earlier launch.
    # The next two launches and the second predecessor cannot affect these dates.
    launched=((-when-prev,prev),(-when,period),(-when+period,405))
    return tuple(tuple((b,t-b) for b,gap in launched if t-b in FULL and t-b<=gap+grace)
                 for t in offsets)


def layouts(gaps,offsets):
    # Collapse equivalent origins for the same event. Each column is an allowable
    # issuer. Witnesses that differ only in an unused launch are counted once.
    return {assignment for p,g in product(gaps,repeat=2) for m in range(1,g+1)
            for assignment in product(*options(m,g,p,offsets))}


def split_cost(choice,v):
    tables=defaultdict(set)
    for b,m in choice: tables[b].add(m)
    return max(spans(s,v) for s in tables.values())


def costs(options,v):
    return [(spans((m for b,m in assignment),v),split_cost(assignment,v),assignment)
            for assignment in options]


def audit():
    data,exceptions=[],[]
    for label,gaps in [(str(x),(x,)) for x in GAPS]+[('any',GAPS)]:
        for signal,offsets in SIGNALS.items():
            sets=layouts(gaps,offsets)
            assert all(len(set(b for b,m in q))<=2 for q in sets)
            for step in TICKS:
                for clock,v in clocks(step).items():
                    scores=costs(sets,v)
                    for test in ['any','uses23','ends23','without23']:
                        use=[(width,sep,q) for width,sep,q in scores if
                             test=='any' or test=='ends23' and q[-1][1]==23 or test=='uses23' and
                             any(m==23 for b,m in q) or test=='without23' and all(m!=23 for b,m in q)]
                        head=(clock,step/SCALE,label,signal,test,len(use))
                        if not use:
                            data.append((*head,'','','',0,'',0))
                            continue
                        least,_,w=min(use)
                        sep=min(z[1] for z in use)
                        data.append((*head,least/SCALE,text(b for b,m in w),text(m for b,m in w),
                                     sum(x<=WIDTH for x,y,q in use),sep/SCALE,sum(y<=WIDTH for x,y,q in use)))
                        if test=='any' and label=='any':
                            for x,y,q in sorted(use):
                                if x==least or x<=WIDTH:
                                    exceptions.append((clock,step/SCALE,signal,x/SCALE,y/SCALE,
                                         text(b for b,m in q),text(m for b,m in q),int(x<=WIDTH)))
    save('gap_limits',SOURCE,data)
    save('gap_witnesses','clock node pattern days split_days origins months fits',exceptions)


def choices(rule,a,policy):
    return tuple(tuple((t-m,m) for m,g in active(ORIGIN+t,a,rule) if m in FULL and m<=g+GRACE[policy])
                 for t in OFFSETS)


def changes(options,clock):
    launches=sorted({b for pp in options for b,m in pp})
    feasible=[]
    for labels in product(FAMILIES[clock],repeat=len(launches)):
        lists={b:LISTS[t] for b,t in zip(launches,labels)}
        sources=[[m for b,m in pp if m in lists[b]] for pp in options]
        if not all(sources):continue
        feasible.append((len(set(labels)),text(launches),text(labels),
                         text('+'.join(map(str,v)) for v in sources),
                         int(any(s==[23] for s in sources)),int(23 in sources[-1])))
    return sorted(feasible)


def switching():
    data,actual,swaps=[],[],[]
    for family in FAMILIES:
        for rule in RULES:
            for policy in GRACE:
                n=sum(r.RULES[rule])
                possible=[]
                for k in range(n):
                    opts=choices(rule,ORIGIN-k,policy)
                    if not all(opts):continue
                    for row in changes(opts,family):
                        possible.append((k,*row))
                data.append((family,rule,policy,n,len(set(q[0] for q in possible)),
                    len({q[0] for q in possible if q[1]==1}),len({q[0] for q in possible if q[-2]}),
                    len({q[0] for q in possible if q[-1]})))
                swaps.extend((family,rule,policy,*t) for t in possible)
                for y in YEARS:
                    opts=choices(rule,r.STARTS[y],policy)
                    combos=changes(opts,family)
                    score=costs(list(product(*opts)),clocks(NODE)[family])
                    code=['+'.join(str(m) for b,m in row) or '-' for row in opts]
                    actual.append((family,y,rule,policy,text(code),sum(map(bool,opts)),len(score),
                                   min((x for x,y,c in score),default=0)/SCALE if score else '',
                                   min((y for x,y,c in score),default=0)/SCALE if score else '',
                                   len(combos),*(combos[0][1:] if combos else ['']*5)))
    save('gap_switches','clock rule retention phases possible same_list sole23 last23',data)
    save('gap_changes','clock rule retention residue n_lists origins labels issuers sole23 last23',swaps)
    save('gap_backcast','clock anchor rule retention possible_issuers hits69 assignments common_min '
         'split_min switched_matches example_origins example_lists example_issuers sole23 last23',actual)


def calendar_tests():
    nine,omit,tally=[],[],[]
    marks=sorted(MARKS)
    a=rows('bbw_cases')
    for w in a:
        if not (w['clock']=='catalog' and w['gmt']=='584283' and w['pattern']=='mixed_allow_extra'
                and int(w['max_error'])<=2): continue
        k=int(w['k1'])
        elapsed=k-ORIGIN
        repeat,offset=divmod(elapsed,405)
        allk=[k+i for i in range(24) if k+i in r.ECLIPSES]
        extra=set(q-k for q in allk)-set(OFFSETS)
        target={k+i for i in OFFSETS}
        i,j=ECLIPSES.index(k),ECLIPSES.index(k+23)
        d=sources()['catalog']
        base=sources()['catalog'][k]-20-int(w['errors'].split()[0])
        distances=[min(abs((d[ECLIPSES[t]]-base-m+32)%65-32) for m in marks) for t in [i-1,j+1]]
        last=[rule+'_'+str(y) for rule in RULES for y in YEARS
              if any(m==23 for m,g in active(k+23,r.STARTS[y],rule))]
        nine.append((w['first'],k,elapsed,repeat,offset,offset//88 if offset%88==0 else '',
                     w['errors'],w['first_pop'],w['first_yax'],w['seasonal_wide'],int(not extra),
                     text(sorted(extra)),w['eclipses_in_three_passes'],len(target&measures()['solar_north']),
                     *distances,text(last)))
    for c in ('catalog','Uxmal'):
        cases=[w for w in rows('bbw_calendar') if w['clock']==c and w['gmt']=='584283']
        for era in ['0301-1500','0900-1500']:
            series=[w for w in cases if era[:4]<=w['start'][:4]<=era[-4:]]
            for length in range(1,6):
                for subset in combinations(range(5),length):
                    for tol in (0,1,2,3):
                        possible=[w for w in series if all(int(w['nearest'].split()[j])<=tol for j in subset)]
                        omit.append((c,era,len(series),length,text(j+1 for j in subset),tol,len(possible),
                                     text(w['start'] for w in possible)))
        for year in YEARS:
            for rule in RULES:
                for tag,s in {**LISTS,'all69':FULL}.items():
                    opts=choices(rule,r.STARTS[year],'retain')
                    issuers=[[m for b,m in z if m in s] for z in opts]
                    if c!='catalog':continue
                    tally.append((year,rule,tag,sum(map(bool,issuers)),
                                  text('+'.join(map(str,g)) or '-' for g in issuers),
                                  int(any(23 in g for g in issuers)),int(23 in issuers[-1])))
    save('gap_nine','first k delta runs405 remainder n88 errors pop yax seasonal consecutive '
         'intervening count780 four_sites prior_distance following_distance last23_in',nine)
    save('gap_subsets','clock years seasonal_windows required positions tolerance solutions start_dates',omit)
    save('gap_issuers','anchor rule list hits issuers uses23 last23',tally)


if __name__=='__main__':
    audit()
    switching()
    calendar_tests()
    print('Checked free and anchored five-month gaps, changing lists and calendar redundancy.')

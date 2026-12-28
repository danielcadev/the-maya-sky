"""Compare broad solar-season screens with exact fives and the written months."""
from collections import Counter
from itertools import product

from five_calendar import calendars
from five_core import (COL,FIXED,FULL,ROOT,SLOTS,YEARS,cycle_runs,issued,measures,
                       r,rows,save,scores,signature)
from five_pairs import clocks
from month_models import RATIOS,day_function,words

ARC=set(range(150,185))|set(range(323,355))|set(range(497,521))|set(range(1,12))
BROAD={c+j for c in (167,340,514) for j in range(-18,19)}
MASKS={'arcs102':{v%520 for v in ARC},'solar111':{v%520 for v in BROAD}}
assert [len(s) for s in MASKS.values()]==[102,111]
HOPS=(0,6,12,17,23)
FIVE=(0,6,12,18,24)
EPOCHS={926:-13275,**{y:r.STARTS[y] for y in YEARS}}


def teeple():
    d=calendars()
    audit=[]
    for m,w in zip((0,*SLOTS),rows('teeple8',ROOT/'data/monuments'),strict=True):
        col=COL.get(m,0)
        assert int(w['group'])==col
        total=int(w['printed_total'])
        day=int(w['tzolkin_day'])
        assert (day-168-d['fig1'][m])%520==0
        assert (day-168-total)%520==int(col>=23)
        k=EPOCHS[1116]+m
        audit.append((col,m,total,day,d['labels'][m],d['fig1'][m],d['guthe'][m],
                      (day-168-total)%520,
                      w['oppolzer_day'],w['star'],k,int(k in r.ECLIPSES),
                      int(k in measures()['solar_north']),*(int(day%520 in s) for s in MASKS.values())))
    save('teeple8','column month total day lifted fig1 upper residue_error oppolzer star '
         'k1116 global_solar solar_north arcs102 solar111',audit)


def phase():
    table,summary,report,robust=[],[],[],[]
    lo,hi=r.window(r.MAIN)
    targets={n:{k for k in measures()[n] if lo<=k<=hi} for n in ('solar_north','solar_area25','solar_world')}
    def case(a,s):
        return all(a+h in s for h in FIVE) and a-6 not in s and a+30 not in s
    # The extra clock is elapsed time rounded to a full day for all months 0 to 405.
    clocks={**calendars(),'arithmetic405':{j:(2953059*j+50000)//100000 for j in range(406)}}
    for (label,d),(kind,mask) in product(clocks.items(),MASKS.items()):
        counts=Counter()
        outcomes=Counter()
        unique=set()
        cache={}
        for t in range(520):
            selected={j for j,days in d.items() if (days+t)%520 in mask}
            s=selected-{0}
            if tuple(sorted(s)) not in cache:
                cache[tuple(sorted(s))]=tuple(len(u) for u in cycle_runs(s,405))
            lengths=cache[tuple(sorted(s))]
            f1,f2=case(76,s),case(211,s)
            if 23 in s:unique.add(tuple(sorted(s)))
            cases=(0 in selected,23 in s,65 in s,{23,65}<=s,{23,106,241}<=s,
                   set(HOPS)<=selected,f1,f2,f1 and f2,f1 and f2 and 23 in s,
                   lengths.count(5)>0,len(s)==55,len(s)==55 and 23 in s,FULL<=s)
            table.append((label,kind,t,len(s),*map(int,cases),lengths.count(5),
                          signature(FULL-s) if t==168 else '',signature(s-FULL) if t==168 else ''))
            counts.update(i for i,yes in enumerate(cases) if yes)
            if not s: continue
            for year,a in EPOCHS.items():
                key=year,tuple(sorted(s))
                if key not in outcomes:
                    score={}
                    for rule in FIXED:
                        z=issued(s,rule,'retain',a,lo,hi)
                        score[rule]=scores(z,targets['solar_north'])
                    outcomes[key]=score
                b=outcomes[key]
                if t==168:
                    for rule,target in product(FIXED,targets):
                        z=issued(s,rule,'retain',a,lo,hi)
                        report.append((label,kind,t,len(s),year,rule,target,*scores(z,targets[target])))
                for gate in ('active','allows23','keeps_every_column'):
                    if gate=='allows23' and 23 not in s:continue
                    if gate=='keeps_every_column' and not FULL<=s:continue
                    for metric,j in [('hits',1),('rate',5)]:
                        best=max(q[j] for q in b.values())
                        rules=[p for p,q in b.items() if q[j]==best]
                        counts[year,gate,metric,rules[0] if len(rules)==1 else 'tied']+=1
        summary.append((label,kind,len(cache),len(unique),*(counts[j] for j in range(len(cases)))))
        for yr,gate,metric in product(EPOCHS,('active','allows23','keeps_every_column'),('hits','rate')):
            robust.append((label,kind,yr,gate,metric,*(counts[yr,gate,metric,j] for j in (*FIXED,'tied'))))
    fields='zero at23 at65 both23_65 all23_106_241 opening first5 second5 paired paired_with23 any5 size55 size55_with23 covers69'
    save('broad_phase','clock screen day0 selected '+fields+' fives missing_at168 extras_at168',table)
    save('broad_counts','clock screen distinct_sets distinct_with23 '+fields,summary)
    save('broad_scores','clock screen day0 positions start rule target opportunities hits warnings '
         'missed unmatched hits_per100',report)
    save('broad_rank','clock screen start filter metric win223 win358 win405 ties',robust)


def widths():
    sources=[(key,z) for key,unit,z,start in clocks() if unit==1]
    w=next(words(*RATIOS[0]))[0]
    # Check all rotations of the 49-month prescription by using a repeated word.
    sources.append(('49',tuple(day_function(w)(i) for i in range(49+36))))
    data=[]
    for name,days in sources:
        six=[y-x for x,y in zip(days,days[6:])]
        values=Counter(tuple(days[i+h]-days[i] for h in range(0,37,6)) for i in range(len(days)-36))
        limit=max(t[-1] for t in values)-1040
        assert min(six)>174 and limit<37
        for kind,mask in MASKS.items():
            # Compare all 520 rotations by intersecting the allowed starting-day sets.
            witness=found=possible=0
            for ticks,c in values.items():
                base={v for v in range(520) if all((v+d)%520 in mask for d in ticks[1:-1])}
                ends={v for v in base if v not in mask and (v+ticks[-1])%520 not in mask}
                found+=len(ends)*c
                possible+=len(base)*c
                witness+=bool(ends)*c
            data.append((name,kind,len(days)-36,len(values),min(six),max(six),
                         min(t[-1] for t in values),limit+1040,limit,possible,found,witness))
    save('broad_limits','clock screen windows distinct min6 max6 min36 max36 '
         'max_phase_change core_pairs exact_pairs windows_exact',data)


if __name__=='__main__':
    teeple()
    phase()
    widths()
    print('Rechecked Table 8 and the 520 positions of the double Tzolkin.')

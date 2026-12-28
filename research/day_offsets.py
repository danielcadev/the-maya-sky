"""After the day control, distinguish date differences at shared months from gaps."""
from collections import defaultdict
from itertools import accumulate
import restarts as r
from phase_evidence import FIG,MIX,K790,K1048,text,sources
from calendar_evidence import G
from independent_sky import NORTH,save,rows

# Each pair contains the length of a short and a long step. 'station' and
# 'Guthe' keep the station date even when it differs from the new base date.
READINGS={'literal':(6586,10572),'rounded':(6585,10572),
          'station':(6585,10572),'Guthe':(6585,10572)}


def template(rule,name):
    steps=r.RULES[rule]
    lengths=dict(zip((223,358),READINGS[name]))
    times=[lengths[g] for g in steps]
    out=defaultdict(set)
    for b,j,g in zip(accumulate(steps,initial=0),accumulate(times,initial=0),steps):
        for month in FIG:
            col,d,_=r.STATIONS[month]
            if name=='Guthe':
                d=int(G[col-1]['upper_edited'])
            elif name in r.CLOCKS and month==g:
                d=lengths[g]
            cycles,m=divmod(b+month,1655)
            out[m].add(j+d-cycles*sum(times))
    if name in r.CLOCKS:
        a=r.STARTS[1116]
        first=r.jdn(r.ECLIPSES[a])
        compare=defaultdict(set)
        for k,j,_,_ in r.issue(a,rule,'intended','retain',a-1655,a+3309,name):
            repeat,t=divmod(k-a,1655)
            compare[t].add(j-first-repeat*sum(times))
        assert compare==out
    return out


def labels(offsets):
    return [text(sorted(q)) for q in offsets]


def audits():
    counts,report,details,shift_test=[],[],[],[]
    catalogs=sources()
    event=defaultdict(set)
    for w in rows('sky'):
        if (w['site'] in NORTH and w['curve']=='S5' and w['horizon']=='3' and
            w['linear_area']=='1' and '0356'<=w['date'][:4]<='1500'):
            event[int(w['k'])].add(int(w['local_jdn']))
    for clock,(short,long) in READINGS.items():
        P=[template(rule,clock) for rule in MIX]
        sets=list(map(set,P))
        joint=set.intersection(*sets)
        some=set.union(*sets)
        common_day=common_band=changed=separated=0
        for v in sorted(some):
            dates=[q[v] for q in P]
            diff=int(any(x!=dates[0] for x in dates))
            shared=set.intersection(*dates)
            band=set.intersection(*({j+d for j in x for d in (-1,0,1)} for x in dates))
            if v in joint:
                common_day+=bool(shared)
                common_band+=bool(band)
                changed+=diff
                separated+=int(diff and not shared)
            report.append((clock,v,int(v in joint),diff,text(sorted(shared)),text(sorted(band)),*labels(dates)))
        assert len(joint)==223 and len(some)==231
        counts.append((clock,4*long+short,len(joint),len(some-joint),changed,separated,common_day,common_band))
        for y,a in r.STARTS.items():
            observations={**event,K790:{r.jdn(r.ECLIPSES[K790])},K1048:{r.jdn(r.ECLIPSES[K1048])}}
            shifts={k:[] for k in observations}
            classes=defaultdict(set)
            for k in sorted(observations):
                if k==a:
                    continue
                jdn=observations[k]
                assert len(jdn)==1
                cycles,v=divmod(k-a,1655)
                b=r.jdn(r.ECLIPSES[a])+cycles*(4*long+short)
                offsets=[{b+dd-next(iter(jdn)) for dd in q[v]} for q in P]
                available=sum(bool(q) for q in offsets)
                at_zero=[i+1 for i,q in enumerate(offsets) if any(abs(d)<=1 for d in q)]
                classes['all'].add(k)
                if available==5:
                    classes['common'].add(k)
                if not available:
                    status='miss'
                elif available<5:
                    status='variable'
                elif len(at_zero)==0:
                    status='late_or_early'
                elif len(at_zero)<5:
                    status='day_split'
                else:
                    status='shared'
                for q in offsets:
                    shifts[k].append({-v+i for v in q for i in (-1,0,1)})
                details.append((y,clock,r.ECLIPSES[k],k,v,cycles,next(iter(jdn)),int(k in catalogs['fig2']),
                                int(k in catalogs['fig9']),status,text(at_zero),*labels(offsets)))
            classes['790_1048']={K790,K1048}
            classes['790_1048_580_981']={K790,K1048,r.LOOKUP['0580-04-29'],r.LOOKUP['0981-09-30']}
            for sample,ks in classes.items():
                for j in range(5):
                    allowed={-1,0,1}
                    for k in ks:
                        allowed&=shifts[k][j]
                    hits=tuple(sum(s in shifts[k][j] for k in ks) for s in (-1,0,1))
                    shift_test.append((y,clock,sample,len(ks),j+1,*hits,text(sorted(allowed))))
    save('day_offsets','reading offset common different shared_days shared_within_one '+' '.join(MIX),report)
    save('day_offset_counts','reading cycle_days common variable common_changed no_shared_day shared_day shared_within_one',counts)
    save('day_events','anchor reading date_tt k offset cycle local_jdn fig2 fig9 status within_one '+' '.join(MIX),details)
    save('day_shifts','anchor reading sample events phase minus_one zero plus_one universal_shifts',shift_test)
    print('Common day offsets',counts)


if __name__=='__main__':
    audits()


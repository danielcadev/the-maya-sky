"""Calendar constraints independent of an eclipse ephemeris or absolute chronology."""
from collections import Counter
from math import comb

from independent_sky import DATA, rows, save
import pilot as p
import restarts as r

G=rows('guthe_1921',DATA)
NAMES='Imix Ik Akbal Kan Chicchan Cimi Manik Lamat Muluc Oc Chuen Eb Ben Ix Men Cib Caban Eznab Cauac Ahau'.split()
FULL=set(r.STATIONS)
FIG={m for m,v in r.STATIONS.items() if v[2]=='I'}
INTERVALS={'narrow':((147,148),(177,178)), 'wide':((145,150),(174,180)),
           'stress':((143,152),(172,182))}
SLOTS=tuple(r.STATIONS)
ENFORCE=(18,153,288)
GMTS=(584283,584285,584286)


def ordinal(c,s):
    """0 is 1 Imix. Treat Guthe's Enzab and Eznab as the same ordinal."""
    i=NAMES.index(s.replace('Enzab','Eznab'))
    return next(t for t in range(i,260,20) if t%13+1==int(c))


def sign_name(t):
    return f'{t%13+1} {NAMES[t%20]}'


def lc(n):
    return '.'.join(str((n//u)%b) for u,b in ((144000,20),(7200,20),(360,20),(20,18),(1,20)))


def maya_date(jdn,gmt):
    n=jdn-gmt
    haab=(n+348)%365
    names='Pop Uo Zip Zotz Tzec Xul Yaxkin Mol Chen Yax Zac Ceh Mac Kankin Muan Pax Kayab Cumku Uayeb'.split()
    return lc(n),sign_name(n+ordinal(4,'Ahau')),f'{haab%20} {names[haab//20]}'


def read_raw(w,use_inferred=False):
    c,s=w['coefficient_raw'],w['sign_raw']
    if use_inferred:
        c,s=c.strip('()'),s.strip('()')
    c=int(c) if c.isdigit() else None
    s=None if s[0] in '(?' else NAMES.index(s.replace('Enzab','Eznab'))
    return c,s


def plate():
    values=[]
    prev=None
    prev_d=None
    for i,(w,m) in enumerate(zip(G,SLOTS),1):
        assert i==int(w['column']) and round(int(w['upper_edited'])/29.53059)==m
        u=int(w['upper_raw']) if w['upper_raw'].isdigit() else None
        c,s=read_raw(w)
        d=ordinal(c,NAMES[s]) if c and s is not None else None
        observed=(d-prev_d)%260 if d is not None and prev_d is not None else ''
        delta=u-prev if u and prev else ''
        col,days,kind=r.STATIONS[m]
        values.append((col,w['page'],m,kind,m-(SLOTS[i-2] if i>1 else 0),days,w['upper_edited'],
                       w['upper_raw'],round(u/29.53059) if u else '',delta,w['lower_raw'],
                       w['coefficient_raw'],w['sign_raw'],observed))
        prev,prev_d=u,d
    save('registers','column page month class gap fig1_days guthe_edited raw_upper nearest_month upper_difference lower coefficient sign raw_day_difference',values)
    return values


def transition_costs(band,channel):
    ranges={g:list(range(lo,hi+1)) for g,(lo,hi) in zip((5,6),INTERVALS[band])}
    edges={}
    for i,w in enumerate(G,1):
        c,s=read_raw(w,channel=='inferred')
        costs=[int((c is not None and t%13+1!=c) or (s is not None and t%20!=s))
               if channel in ('day','inferred','joint') else 0 for t in range(260)]
        for q in range(max(0,i-60),min(9,i)+1):
            m=6*i-q
            for g in (5,6):
                base=0
                if channel in ('lower','joint'):
                    base+=int(int(w['lower_raw']) not in ranges[g])
                if channel in ('upper','joint') and w['upper_raw'].isdigit():
                    base+=int(abs(int(w['upper_raw'])-29.53059*m)>3)
                edges[i,q,g]=[(v+base) for v in costs]
    return edges,ranges


def audit(band,channel):
    """Minimum conflicting entries over all 69-step paths totaling 405 months.

    A state records the number of five-month steps and the day modulo 260.
    Combine forward and backward minima to force a month in any column.
    No inferred day is required at column 0. Remain agnostic about its sign.
    """
    costs,ranges=transition_costs(band,channel)
    phases=range(260) if channel not in ('upper','lower') else range(1)
    mod=len(phases)
    if mod==1:
        ranges={g:(0,) for g in ranges}
    f=[{(0,t):0 for t in phases}]
    for i in range(1,70):
        step={}
        for (q,t),v in f[-1].items():
            for g in (5,6):
                nxt=q+(g==5)
                if (i,nxt,g) not in costs:
                    continue
                charge=costs[i,nxt,g]
                for d in ranges[g]:
                    u=(t+d)%mod
                    k=nxt,u
                    candidate=v+charge[u]
                    if candidate<step.get(k,999):
                        step[k]=candidate
        f.append(step)
    best=min(f[-1].values())
    b=[{} for _ in f]
    b[-1]={k:0 for k in f[-1]}
    for i in range(69,0,-1):
        for (q,u),v in b[i].items():
            for g in (5,6):
                last=q-(g==5)
                if last<0 or last>i-1:
                    continue
                candidate=v+costs[i,q,g][u]
                for d in ranges[g]:
                    k=last,(u-d)%mod
                    if k in f[i-1] and candidate<b[i-1].get(k,999):
                        b[i-1][k]=candidate
    assert best==min(b[0].values())
    forces={}
    alternatives=[]
    optimal_columns={}
    for i in range(1,70):
        for (q,t),v in f[i].items():
            m=6*i-q
            v+=b[i][q,t]
            forces[m]=min(v,forces.get(m,999))
            if v==best:
                optimal_columns.setdefault(i,set()).add(m)
        a=optimal_columns[i]
        if len(a)>1:
            alternatives.append(i)
    # Count different gap patterns, never multiple day assignments to one pattern.
    states={(0,tuple(t for t in phases if b[0][0,t]==best)):1}
    for i in range(1,70):
        layer=Counter()
        for (q,ts),count in states.items():
            for g in (5,6):
                nxt=q+(g==5)
                if (i,nxt,g) not in costs:
                    continue
                c=costs[i,nxt,g]
                us=set()
                for t in ts:
                    for d in ranges[g]:
                        u=(t+d)%mod
                        if f[i-1][q,t]+c[u]+b[i][nxt,u]==best:
                            us.add(u)
                if us:
                    layer[nxt,tuple(sorted(us))]+=count
        states=layer
    agrees=all(m in optimal_columns[i] for i,m in enumerate(SLOTS,1))
    return (band,channel,best,sum(states.values()),len(alternatives),' '.join(map(str,alternatives)),
            int(agrees),*[forces[m]-best for m in ENFORCE]),forces,optimal_columns


def calendar_checks():
    values=plate()
    details=[]
    for i in (3,26,49):
        for j in (i,i+1):
            v=values[j-1]
            for model,g in [('listed',v[4]),('swap',11-v[4])]:
                lo,hi=INTERVALS['wide'][g-5]
                def slack(x):
                    return max(lo-int(x),0,int(x)-hi) if x!='' else ''
                details.append((i,j,model,g,lo,hi,v[9],slack(v[9]),v[10],slack(v[10]),v[13],slack(v[13])))
    save('gap_swaps','center column model gap min_days max_days upper_step upper_outside lower_step lower_outside day_step day_outside',details)
    tests=[('wide','day'),('narrow','day'),('stress','day'),('wide','inferred'),
           ('wide','upper'),('wide','lower'),('wide','joint')]
    summaries,forced,opts=[],[],[]
    for band,channel in tests:
        s,d,columns=audit(band,channel)
        summaries.append(s)
        print('calendar',s,flush=True)
        forced.extend((band,channel,m,v,v-s[2],int(m in FULL)) for m,v in sorted(d.items()))
        opts.extend((band,channel,i,SLOTS[i-1],' '.join(map(str,sorted(c)))) for i,c in columns.items())
    save('calendar_constraints','band evidence min_conflicts optimal_gap_patterns ambiguous_columns ambiguous_column_ids fig1_possible_by_column extra_18 extra_153 extra_288',summaries)
    save('forced_months','band evidence month conflicts extra_conflicts in_figure',forced)
    save('admissible_columns','band evidence column fig1 optimal_months',opts)
    crescents=list(map(int,(p.DATA/'crescents.txt').read_text().split()))
    spans=[]
    for gap in (5,6,17,18,152,153,287,288):
        vals=Counter(v-u for u,v in zip(crescents,crescents[gap:]))
        spans.extend((gap,w,n) for w,n in sorted(vals.items()))
    save('crescent_spans','months days count',spans)
    assert comb(69,9)>10**9


if __name__=='__main__':
    calendar_checks()

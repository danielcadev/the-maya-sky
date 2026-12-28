"""Exploratory solar audit. Python 3.10+, CPU only, offline, standard library."""
from collections import Counter
from pathlib import Path
from math import (pi, sin, cos, tan, atan, asin, acos, hypot, radians, degrees, floor)
import csv

ROOT=Path(__file__).resolve().parent
DATA, OUT = ROOT/'data',ROOT/'results'
SITES={'Chichen':(20.68,-88.57),'Uxmal':(20.36,-89.77),
       'Tulum':(20.21,-87.43),'Cozumel':(20.50,-86.95)}
BASES=['1043-06-09','1076-03-07','1083-04-19','1116-01-16']
RULES=['geometry','area50','linear_area','linear_magnitude']
HORIZONS=(0,3,8)

def rows(name):
    with (DATA/name).open() as f:
        return list(csv.reader(f))[1:]

def write(name,head,values):
    with (OUT/name).open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(head.split())
        w.writerows(values)

def overlap(r,s,d):
    """Intersection of two discs divided by the area of the first."""
    if d>=r+s: return 0.
    if d<=abs(r-s): return min(1.,(s/r)**2)
    a=acos(max(-1,min(1,(d*d+r*r-s*s)/(2*d*r))))
    b=acos(max(-1,min(1,(d*d+s*s-r*r)/(2*d*s))))
    return (a*r*r+b*s*s-d*r*sin(a))/(pi*r*r)

def spline(date):
    # Morrison et al. (2021), Table S5, rows 4–7. Fractional Julian calendar year.
    y,m,d=map(int,date.split('-'))
    assert 1000<=y<=1500
    leap=int(y%4==0)
    doy=sum([31,28+leap,31,30,31,30,31,31,30,31,30,31][:m-1])+d-.5
    year=y+doy/(365+leap)
    if year>=1500:
        t=(year-1500)/100
        return 292.343+t*(-192.841+t*(-6.572+16.197*t))
    if year>=1300:
        t=(year-1300)/200
        return 681.149+t*(-421.345+t*(61.953-29.414*t))
    if year>=1150:
        t=(year-1150)/150
        return 1056.647+t*(-459.628+t*(108.771-24.641*t))
    t=(year-1000)/150
    return 1650.393+t*(-753.210+t*(184.811-25.346*t))

def peaks(e,site,shift,step,sites=SITES,discs=False):
    # Besselian fundamental plane. East-positive longitude at sea level.
    jd,t0,lo,hi,_,dt,x0,x1,x2,x3,y0,y1,y2,y3,d0,d1,d2,m0,m1,m2,a0,a1,a2,b0,b1,b2,f1,f2=e
    lat,lon=map(radians,sites[site])
    u=atan(.99664719*tan(lat))
    p,q=.99664719*sin(u),cos(u)
    sl,cl=sin(lat),cos(lat)
    offset=lon-(dt+shift)/13713.44
    origin=round(jd-.5-t0/24)+.5+t0/24
    assert abs(origin-jd)<.05
    def at(t):
        d=radians(d0+t*(d1+t*d2))
        h=radians(m0+t*(m1+t*m2))+offset
        sd,cd,ch=sin(d),cos(d),cos(h)
        z=p*sd+q*cd*ch
        x=x0+t*(x1+t*(x2+t*x3))-q*sin(h)
        y=y0+t*(y1+t*(y2+t*y3))-p*cd+q*sd*ch
        a=a0+t*(a1+t*a2)-z*f1
        b=b0+t*(b1+t*b2)-z*f2
        dist=hypot(x,y)
        return (a-dist)/(a+b),degrees(asin(sd*sl+cd*cl*ch)),a,b,dist
    # Coarse scan followed by constrained peak refinement for each horizon.
    best={}
    for second in range(int(lo*3600),int(hi*3600)+1,step):
        t=second/3600
        mag,alt,*_=at(t)
        if mag<-.02 or alt<0: continue
        for horizon in HORIZONS:
            if alt>=horizon and (horizon not in best or mag>best[horizon][0]):
                best[horizon]=mag,t
    for horizon,(mag,t) in best.items():
        left,right=max(lo,t-step/3600),min(hi,t+step/3600)
        def score(t):
            mag,alt,*_=at(t)
            return mag if alt>=horizon else -10.
        for _ in range(32):
            l,r=(2*left+right)/3,(left+2*right)/3
            if score(l)<score(r): left=l
            else: right=r
        t=max((t,left,right,(left+right)/2),key=score)
        mag,alt,a,b,dist=at(t)
        if mag<=0: continue
        if dist<abs(b): mag=(a-b)/(a+b)  # NASA convention for central eclipses
        area=overlap((a+b)/2,(a-b)/2,dist)
        limit=.25+.69*alt/90
        jdn=floor(origin+t/24-(dt+shift)/86400+lon/(2*pi)+.5)
        values=(mag,area,alt,jdn,(True,area>=.5,area>=limit,mag>=limit))
        if discs:
            # Moon radius and center separation in projected solar radii.
            values+=((a-b)/(a+b),2*dist/(a+b))
        yield horizon,values

def load():
    stations={int(k):(int(i),int(days),label) for i,page,days,k,label in rows('stations.csv')}
    assert len(stations)==69 and stations[405]==(69,11959,'I')
    assert Counter(b-a for a,b in zip([0]+list(stations),stations))=={5:9,6:60}
    assert Counter(x[2] for x in stations.values())=={'I':55,'C':14}
    events={int(k):(date,tuple(map(float,fields))) for date,k,*fields in rows('nasa.csv')}
    assert len(events)==262 and max(events)-min(events)==1303
    for k,(_,e) in events.items():
        assert abs((e[0]-events[min(events)][1][0])/29.53059-(k-min(events)))<.1
    return stations,events

def lunar():
    a=list(map(int,(DATA/'crescents.txt').read_text().split()))
    counts=Counter(b-a for a,b in zip(a,a[405:]))
    assert len(a)==8052 and sum(counts.values())==7647
    out=[]
    for days,f in rows('s1.csv'):
        n=counts[int(days)]
        assert abs(n/7647-float(f))<1e-12
        out.append((days,n,7647,n/7647,f))
    write('supplement.csv','days n total calculated_fraction s1_fraction',out)

def run(step=120):
    OUT.mkdir(exist_ok=True)
    lunar()
    stations,events=load()
    lookup={date:k for k,(date,e) in events.items()}
    fig={}
    for date in (DATA/'fig2.txt').read_text().split():
        # Pair 2 Dec 1062 in Fig. 2 with 3 Dec in the canon explicitly.
        k=lookup['1062-12-03' if date=='1062-12-02' else date]
        fig[k]=date
    assert len(fig)==21
    # Cross-check figures before applying any visibility filters.
    audit=[]
    for base,months in rows('fig9.csv'):
        zero=lookup[base]
        f9=set(map(int,months.split()))
        f2={k-zero for k in fig if zero<=k<=zero+405}
        for m in sorted(f2|f9):
            i,d,label=stations.get(m,('','','base' if m==0 else 'outside'))
            audit.append((base,m,i,label,int(m in f9),fig.get(zero+m,''),events[zero+m][0]))
    write('figure_crosscheck.csv','base month column class in_fig9 fig2_date nasa_date',audit)
    patterns=[]
    details,summary,controls,calendar,compare,local=[],[],[],[],[],[]
    uniform={round(i*405/69) for i in range(1,70)}
    diff=[]
    for base in BASES:
        zero=lookup[base]
        for m in sorted(stations.keys()|uniform):
            k=zero+m
            diff.append((base,m,stations.get(m,('','',''))[2],int(m in uniform),
                         events.get(k,('',))[0],int(k in fig)))
    write('models.csv','base month dresden_class regular nasa_date in_fig2',diff)
    for shift in (0,-60,60,'S5'):
        vis={h:{} for h in HORIZONS}
        for k,(date,e) in events.items():
            for site in SITES:
                adj=spline(date)-e[5] if shift=='S5' else shift
                for h,obs in peaks(e,site,adj,step):
                    vis[h].setdefault(k,{})[site]=obs
                    m,a,alt,j,flags=obs
                    local.append((date,k,site,shift,h,round(e[5]+adj,2),round(m,6),round(a,6),round(alt,4),j,*map(int,flags)))
        for h in HORIZONS:
            for ri,rule in enumerate(RULES):
                good={k:{s:o[3] for s,o in v.items() if o[4][ri]} for k,v in vis[h].items()}
                good={k:v for k,v in good.items() if v}
                if shift==h==0:
                    for k in sorted(set(fig)|set(good)):
                        compare.append((rule,events[k][0],fig.get(k,''),' '.join(good.get(k,{}))))
                for base in BASES:
                    zero=lookup[base]
                    seen={k-zero:v for k,v in good.items() if zero<k<=zero+405}
                    hits=seen.keys() & stations.keys()
                    near=sum('Chichen' in seen[k] for k in hits)
                    intended=sum(stations[k][2]=='I' for k in hits)
                    head=(base,shift,h,rule)
                    summary.append((*head,near,len(hits)-near,len(hits),69-len(hits),
                                    len(seen)-len(hits),intended,len(hits)-intended,len(seen),int(zero in good),
                                    len(seen.keys() & uniform),len(hits-uniform),
                                    len((seen.keys() & uniform)-stations.keys())))
                    if shift!=0 or h!=0: continue
                    for k in sorted(stations.keys()|seen.keys()):
                        idx,day,label=stations.get(k,('','',''))
                        code='outside_table' if not idx else 'unmatched'
                        if k in hits:
                            code='local' if 'Chichen' in seen[k] else 'network_only'
                        details.append((base,rule,k,idx,label,day,events.get(zero+k,('',))[0],
                                        ' '.join(seen.get(k,{})),code))
                    # Rotate labels over the 68 interior columns, including the identity.
                    labels=[v[2] for v in stations.values()][:-1]
                    ix=[stations[k][0]-1 for k in hits if k!=405]
                    scores=[sum(labels[(i+s)%68]=='I' for i in ix) for s in range(68)]
                    controls.append((base,rule,len(ix),scores[0],min(scores),max(scores),
                                     sum(x>=scores[0] for x in scores),68))
                    # Schedules with equal alert budgets and common endpoints.
                    seq=[b-a for a,b in zip([0]+list(stations),stations)]
                    def score_table(gaps):
                        m=n=0
                        for gap in gaps:
                            m+=gap
                            n+=int(m in seen and m!=405)
                        assert m==405
                        return n
                    rotations=[score_table(seq[i:]+seq[:i]) for i in range(69)]
                    even=sum(round(i*405/69) in seen for i in range(1,69))
                    patterns.append((base,rule,len(seen)-int(405 in seen),rotations[0],even,
                                     min(rotations),max(rotations),sum(n>=rotations[0] for n in rotations)))
                    # Date sensitivity relative to the Julian catalog day of the anchor.
                    j0=floor(events[zero][1][0]+.5)
                    for delta in (-2,-1,0,1,2):
                        for window in (0,1,2):
                            match={k for k in hits if any(abs(j-j0-stations[k][1]-delta)<=window
                                                          for j in seen[k].values())}
                            calendar.append((base,rule,delta,window,len(match),len(hits)-len(match)))
    write('visibility.csv','nasa_date k site dt_scenario horizon_deg dt_s magnitude area altitude local_jdn '+' '.join(RULES),local)
    write('summary.csv','base dt_scenario horizon_deg rule local network_only network unmatched missed I C network_events anchor_visible regular_hits dresden_exclusive regular_exclusive',summary)
    write('detail.csv','base rule month column class days nasa_date sites outcome',details)
    write('schedule_control.csv','base rule interior_events dresden regular minimum maximum rotations_ge_of_69',patterns)
    write('label_control.csv','base rule interior_hits in_I minimum maximum rotations_ge total',controls)
    write('calendar.csv','base rule offset_days tolerance_days matches lost',calendar)
    write('figure2.csv','rule nasa_date fig2_date sites',compare)
    for r in summary[:16]: print(*r)

if __name__=='__main__':
    run()

"""Independent DE441 disk geometry from bundled geocentric Horizons samples.

TT hours relative to a mean lunation center. Distances in km. Angles inside
the vector functions in radians. Local coordinates use north and east positive.
"""
from collections import defaultdict
import csv
from functools import lru_cache
from math import asin, acos, atan2, cos, sin, pi, radians, degrees, hypot, sqrt, remainder, floor
from typing import NamedTuple

import pilot as p
import restarts as r
import orders
from prepare_evidence import center, SITES as DIRECT_SITES

AU=149597870.7
SPIN=360.98564736629
D2R=pi/180
R2D=180/pi
HORIZONS=(0,3,8)
NORTH=dict(p.SITES)
EXTRA={'USAC':(18.,-90.5),'PocoUinic':DIRECT_SITES['PocoUinic']}
GRID={f'N{lat}W{-lon}':(lat,lon) for lat in (14,16,18,20,22) for lon in (-94,-92,-90,-88,-86)}
SITES=NORTH|EXTRA|GRID
RULES=('overlap','area25','area50','linear_area','linear_magnitude','any_linear_area')
CASES=(-14959,-11772,-11766,-12435,-11097,-15916,-15247,-12259,-11937,-12606)
OUT=p.OUT/'evidence'
DATA=p.DATA/'evidence'
ELEMENTS={k:e for k,date,e in r.catalog_elements()}
SCENARIOS=('S5','NASA','S5-120','S5+120','S5-300','S5+300')


def rows(name,folder=OUT):
    with (folder/(name+'.csv')).open() as f:
        return list(csv.DictReader(f))


def save(name,header,records):
    OUT.mkdir(parents=True,exist_ok=True)
    with (OUT/(name+'.csv')).open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(header.split())
        for row in records:
            assert len(row)==len(header.split()),(name,row)
            w.writerow(row)


def clocks(k):
    d=orders.delta(r.ECLIPSES.get(k,r.MONTHS[k]))
    return {'S5':d,**({'NASA':ELEMENTS[k][5]} if k in ELEMENTS else {}),
            **{f'S5{s:+}':d+s for s in (-120,120,-300,300)}}


def poly(values):
    """Newton coefficients on the 11 consecutive indices -5 to +5."""
    ret=[]
    for j in range(1,12):
        ret.append(values[0])
        values=[(b-a)/j for a,b in zip(values,values[1:])]
    return ret


def evaluate(c,u):
    v=c[-1]
    for j in range(9,-1,-1):
        v=v*(u-j)+c[j]
    return v


def vector(ra,dec,diam,au):
    a,d=ra*D2R,dec*D2R
    distance=au*AU
    return (distance*cos(d)*cos(a),distance*cos(d)*sin(a),distance*sin(d),distance*sin(diam*D2R/7200))


class Track:
    """Hold out all observations between the 6-hour knots."""
    def __init__(self,k,records):
        self.k=k
        self.t0=center(k)
        self.validation={h:v for h,v in records.items() if h%6}
        parts=[]
        for h in range(-30,31,6):
            v=records[h]
            # Unwrap RA differences about the middle. Remove daily rotation
            # before interpolation. The TDB minus TT term is below 2 ms.
            vals=list(v[:8])
            for ii in (0,4):
                vals[ii]=records[0][ii]+remainder(vals[ii]-records[0][ii],360)
            g=v[8]*15+SPIN*(v[9]/86400-h/24)
            mid=records[0][8]*15+SPIN*records[0][9]/86400
            vals.extend([mid+remainder(g-mid,360),v[9]])
            parts.append(vals)
        self.coeff=[poly(x) for x in zip(*parts)]

    def sample(self,h):
        assert abs(h)<=30.000001,h
        u=h/6+5
        vals=[evaluate(c,u) for c in self.coeff]
        vals[8]+=SPIN*h/24
        return vals

    def position(self,h):
        a=self.sample(h)
        return vector(*a[:4]),vector(*a[4:8]),a[8]*D2R

    def separation(self,h):
        s,m,_=self.position(h)
        return angle(*s[:3],*m[:3])*R2D


@lru_cache(maxsize=1)
def tracks():
    raw=defaultdict(dict)
    for w in p.rows('evidence/de441.csv'):
        k,h=int(w[0]),int(w[1])
        assert abs(float(w[2])-center(k)-h/24)<1e-8 and h not in raw[k]
        raw[k][h]=tuple(map(float,w[3:]))
    return {k:Track(k,v) for k,v in sorted(raw.items())}


def angle(a,b,c,x,y,z):
    return atan2(hypot(b*z-c*y,c*x-a*z,a*y-b*x),a*x+b*y+c*z)


def cap(x):
    """Unit disk segment with chord at signed distance x from center."""
    x=min(1.,max(-1.,x))
    return acos(x)-x*sqrt(max(0.,1-x*x))


def obscuration(ratio,d):
    if d>=1+ratio:
        return 0.
    if d<=abs(1-ratio):
        return min(1.,ratio**2)
    a=(1+d*d-ratio*ratio)/(2*d)
    return (cap(a)+ratio*ratio*cap((d-a)/ratio))/pi


class Disk(NamedTuple):
    magnitude: float
    area: float
    altitude: float
    azimuth: float
    dx: float
    dy: float
    ratio: float

    @property
    def margin(self):
        return self.area-.25-.69*self.altitude/90


@lru_cache(maxsize=64)
def frame(site):
    lat,lon=SITES[site]
    s,c=sin(radians(lat)),cos(radians(lat))
    e2=1-(1-1/298.257223563)**2
    n=6378.137/sqrt(1-e2*s*s)
    return s,c,n*c,n*(1-e2)*s,lon


class Observer:
    def __init__(self,track,site,delta):
        self.track=track
        self.site=site
        self.delta=delta
        self.s,self.c,self.q,self.z,self.lon=frame(site)
        self.rotation=D2R*(self.lon-SPIN*delta/86400)

    def local(self,h):
        return self.track.t0+h/24-self.delta/86400+self.lon/360

    def direct(self,h,target):
        """Reconstruct requested Horizons quantities for an external check."""
        sun,moon,theta=self.track.position(h)
        x,y,z,radius=sun if target==10 else moon
        t=theta+self.rotation
        x-=self.q*cos(t)
        y-=self.q*sin(t)
        z-=self.z
        u=x*cos(t)+y*sin(t)
        e=y*cos(t)-x*sin(t)
        n=z*self.c-u*self.s
        up=u*self.c+z*self.s
        dist=hypot(x,y,z)
        return (degrees(atan2(y,x))%360,degrees(asin(z/dist)),degrees(atan2(e,n))%360,
                degrees(asin(up/dist)),degrees(t)%360,degrees(asin(radius/dist))*7200,dist/AU)

    def disk(self,h):
        return self.project(self.track.position(h))

    def project(self,position,quick=False):
        sun,moon,theta=position
        t=theta+self.rotation
        st,ct=sin(t),cos(t)
        a,b,c,sr=sun
        x,y,z,mr=moon
        xx,yy=self.q*ct,self.q*st
        a-=xx
        b-=yy
        c-=self.z
        x-=xx
        y-=yy
        z-=self.z
        ds,dm=hypot(a,b,c),hypot(x,y,z)
        u=a*ct+b*st
        alt=asin((u*self.c+c*self.s)/ds)*R2D
        if quick and alt < -3:
            return -100.,alt
        sep=angle(a,b,c,x,y,z)
        rs,rm=asin(sr/ds),asin(mr/dm)
        mag=(rs+rm-sep)/(2*rs)
        if quick:
            return mag,alt
        # x points toward increasing azimuth, y toward the zenith.
        east=b*ct-a*st
        north=c*self.c-u*self.s
        az=atan2(east,north)
        v=x*ct+y*st
        me=y*ct-x*st
        mn=z*self.c-v*self.s
        mu=v*self.c+z*self.s
        ex=me*cos(az)-mn*sin(az)
        ey=mu*cos(alt*D2R)-(me*sin(az)+mn*cos(az))*sin(alt*D2R)
        d,ratio=sep/rs,rm/rs
        f=d/(hypot(ex,ey) or 1)
        return Disk(mag,obscuration(ratio,d),alt,az*R2D%360,ex*f,ey*f,ratio)


def maximum(fn,left,right,steps=27):
    """Bounded search, including endpoints."""
    a,b=left,right
    phi=.6180339887498949
    x=b-phi*(b-a)
    y=a+phi*(b-a)
    fx,fy=fn(x),fn(y)
    for _ in range(steps):
        if fx>fy:
            b,y,fy=y,x,fx
            x=b-phi*(b-a)
            fx=fn(x)
        else:
            a,x,fx=x,y,fy
            y=a+phi*(b-a)
            fy=fn(y)
    return max((left,x,y,right),key=fn)


def cross(fn,a,b):
    fa,fb=fn(a),fn(b)
    assert fa*fb<=0,(a,b,fa,fb)
    if fa==0 or fb==0:
        return a if fa==0 else b
    for _ in range(30):
        c=(a+b)/2
        if (fn(c)>0)==(fa>0):
            a=c
        else:
            b=c
    return (a+b)/2


def scan(track,minutes=8):
    t=maximum(lambda h:-track.separation(h),-30,30)
    sep=track.separation(t)
    assert abs(t)<23,(track.k,t)
    if sep>1.72:
        return t,sep,[]
    half=int(6*60/minutes)
    lo,hi=t-half*minutes/60,t+half*minutes/60
    assert min(track.separation(lo),track.separation(hi))>1.72
    return t,sep,[(t+i*minutes/60,track.position(t+i*minutes/60)) for i in range(-half,half+1)]


def interval(obs,grid):
    """Resolve all airless local contacts before applying altitude cutoffs."""
    # A margin of 0.25 in magnitude and 3 degrees covers half of an 8 min step.
    # The grid is refined to 1 min in the resolution audit.
    candidates=[]
    for h,g in grid:
        mag,alt=obs.project(g,True)
        if mag>-.25 and alt>=-3:
            candidates.append((mag,h))
    if not candidates:
        return None
    # If the peak is still below the horizon, continue to bracket it.
    lo,hi=grid[0][0],grid[-1][0]
    depth=lambda t:obs.disk(t).magnitude
    peak=maximum(depth,lo,hi)
    if depth(peak)<=0:
        return None
    left=cross(depth,lo,peak)
    right=cross(depth,peak,hi)
    return left,peak,right


def limits(obs,contacts,horizon):
    left,peak,right=contacts
    height=lambda t:obs.disk(t).altitude-horizon
    a,b=height(left),height(right)
    if max(a,b)<0:
        return None
    if a<0:
        left=cross(height,left,right)
    if b<0:
        right=cross(height,left,right)
    if right-left<1e-8:
        return None
    return left,max(left,min(peak,right)),right


def best_margin(obs,window):
    """Maximize the linear area proxy anywhere in the visible interval."""
    a,peak,b=window
    fn=lambda t:obs.disk(t).margin
    # A maximum may be at a horizon crossing instead of the deepest overlap.
    n=max(4,int((b-a)*8)+1)
    step=(b-a)/n
    t=max([a+i*step for i in range(n+1)]+[peak],key=fn)
    return maximum(fn,max(a,t-step),min(b,t+step),22)


def classify(disk,best):
    line=.25+.69*disk.altitude/90
    return tuple(map(int,(disk.magnitude>0,disk.area>=.25,disk.area>=.5,
                          disk.area>=line,disk.magnitude>=line,best>=0)))


def time_text(jd):
    seconds=round(((jd+.5)%1)*86400)%86400
    return f'{seconds//3600:02}:{seconds//60%60:02}:{seconds%60:02}'

def duration(obs,window,test,inside):
    a,peak,b=window
    if test(obs.disk(inside))<=0:
        return 0.
    fn=lambda t:test(obs.disk(t))
    if fn(a)<0:
        a=cross(fn,a,inside)
    if fn(b)<0:
        b=cross(fn,inside,b)
    return round(60*(b-a),4)


def case_row(key,obs,contacts,window,summit,disk):
    a,t,b=window
    lmt=lambda h:time_text(obs.local(h))
    n=obs.track.t0
    return (*key,lmt(contacts[0]),lmt(contacts[1]),lmt(contacts[2]),
            lmt(a),lmt(t),lmt(b),round((b-a)*60,4),
            duration(obs,window,lambda d:d.area-.25,t),
            duration(obs,window,lambda d:d.area-.5,t),
            duration(obs,window,lambda d:d.margin,summit),
            lmt(summit),round(obs.disk(summit).margin,7),round(n+t/24,8),
            round(disk.magnitude,7),round(disk.area,7),round(disk.altitude,5),round(disk.azimuth,5),
            round(disk.dx,7),round(disk.dy,7),round(disk.ratio,7))


def geometry():
    sky,calendar,detail=[],[],[]
    for index,(k,track) in enumerate(tracks().items()):
        t,sep,grid=scan(track)
        date=r.ECLIPSES.get(k,'')
        count=0
        for curve,dt in clocks(k).items():
            if not grid:
                break
            for site in (SITES if curve=='S5' else NORTH|EXTRA):
                obs=Observer(track,site,dt)
                contacts=interval(obs,grid)
                if not contacts:
                    continue
                for h in HORIZONS:
                    view=limits(obs,contacts,h)
                    if not view:
                        continue
                    a,peak,b=view
                    d=obs.disk(peak)
                    if d.magnitude<=0:
                        continue
                    summit=best_margin(obs,view)
                    margin=obs.disk(summit).margin
                    key=(k,date,curve,round(dt,4),site,h)
                    sky.append((*key,floor(obs.local(peak)+.5),time_text(obs.local(peak)),
                                round((b-a)*60,4),round(d.magnitude,7),round(d.area,7),
                                round(d.altitude,5),round(d.azimuth,5),round(margin,7),*classify(d,margin)))
                    if k in CASES and site not in GRID:
                        detail.append(case_row(key,obs,contacts,view,summit,d))
                    count+=1
        calendar.append((k,r.MONTHS[k],date,round(track.t0+t/24,8),round(sep,7),count))
        if (index+1)%500==0:
            print('DE441 processed',index+1,'months',flush=True)
    head='k date curve delta_T site horizon '
    save('sky',head+'local_jdn local_mean_time minutes magnitude area altitude azimuth best_margin '+' '.join(RULES),sky)
    save('tracks','k new_moon_ut nasa_date closest_tt geocentric_deg qualifying_settings',calendar)
    save('circumstances',head+'first_contact_lmt unrestricted_peak_lmt last_contact_lmt start_lmt peak_lmt end_lmt minutes minutes_over_25 minutes_over_50 minutes_linear_area best_margin_lmt best_margin peak_tt magnitude area altitude azimuth dx dy moon_radius',detail)
    print('DE441 tracks, positive site-scenarios and detailed cases',len(calendar),len(sky),len(detail))


if __name__=='__main__':
    geometry()

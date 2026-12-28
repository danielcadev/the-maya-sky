"""Independent interval screening using NASA Besselian coefficients.

Rectangles span either TT, hour angle and latitude, or TT and Delta T at a
fixed site. We expand each interval operation slightly for rounding.
"""
from collections import deque
from math import sin,cos,atan,tan,radians,degrees,asin,hypot,pi
import pilot as p
import restarts as r
from independent_sky import ELEMENTS, NORTH, clocks, save, rows

EPS=1e-11


def add(a,b):
    return a[0]+b[0]-EPS,a[1]+b[1]+EPS


def sub(a,b):
    return a[0]-b[1]-EPS,a[1]-b[0]+EPS


def mul(a,b):
    values=a[0]*b[0],a[0]*b[1],a[1]*b[0],a[1]*b[1]
    return min(values)-EPS,max(values)+EPS


def trig(fn,a):
    v=fn((a[0]+a[1])/2)
    half=(a[1]-a[0])/2+EPS
    return max(-1.,v-half),min(1.,v+half)


def poly(c,t):
    result=c[-1],c[-1]
    for x in reversed(c[:-1]):
        result=add((x,x),mul(result,t))
    return result


def observer(lat):
    b=[atan(.99664719*tan(x)) for x in lat]
    return ((.99664719*sin(b[0])-EPS,.99664719*sin(b[1])+EPS),
            (cos(b[1])-EPS,cos(b[0])+EPS))


def conditions(el,box,lon):
    t,rotation,lat=box
    x,y=poly(el[6:10],t),poly(el[10:14],t)
    rd=pi/180
    d=mul(poly(el[14:17],t),(rd,rd))
    if lon is None:
        h=rotation
    else:
        mu=add(poly(el[17:20],t),(lon,lon))
        h=sub(mul(mu,(rd,rd)),(rotation[0]/13713.44,rotation[1]/13713.44))
    sd,cd=trig(sin,d),trig(cos,d)
    sh,ch=trig(sin,h),trig(cos,h)
    alt=add(mul(trig(sin,lat),sd),mul(mul(trig(cos,lat),cd),ch))
    if alt[1]<0:
        return -1.,0.
    u,v=observer(lat)
    loc=mul(v,ch)
    z=add(mul(u,sd),mul(loc,cd))
    X=sub(x,mul(v,sh))
    Y=add(sub(y,mul(u,cd)),mul(loc,sd))
    a=sub(poly(el[20:23],t),mul(z,(el[26],el[26])))
    b=sub(poly(el[23:26],t),mul(z,(el[27],el[27])))
    solar=mul(add(a,b),(.5,.5))
    lunar=mul(sub(a,b),(.5,.5))
    def near(v):
        return max(0.,v[0],-v[1])
    distance=max(0.,hypot(near(X),near(Y))-EPS)
    if distance>solar[1]+lunar[1]:
        return -1.,0.
    upper=p.overlap(1.,lunar[1]/solar[0],distance/solar[1])
    return upper+EPS,max(0.,degrees(asin(max(-1.,min(1.,alt[0])))))


def point(el,t,h,phi,lon):
    def at(i,n=3):
        return sum(el[i+j]*t**j for j in range(n))
    d=radians(at(14))
    if lon is not None:
        h=radians(at(17)+lon)-h/13713.44
    alt=sin(phi)*sin(d)+cos(phi)*cos(d)*cos(h)
    if alt<0:
        return -1.,-1.
    angle=atan(.99664719*tan(phi))
    u,v=.99664719*sin(angle),cos(angle)
    z=u*sin(d)+v*cos(d)*cos(h)
    distance=hypot(at(6,4)-v*sin(h),at(10,4)-u*cos(d)+v*cos(h)*sin(d))
    a=at(20)-z*el[26]
    b=at(23)-z*el[27]
    return p.overlap((a+b)/2,(a-b)/2,distance),degrees(asin(alt))


def can_reach(k,site,threshold):
    """Return yes with a witness, no with every box excluded, or unresolved."""
    e=ELEMENTS[k]
    if site=='rectangle':
        # Varying longitude is exactly equivalent to another hour-angle shift.
        lon=-90.
        s=clocks(k)['S5']
        spread=300+radians(4)*13713.44
        root=((e[2],e[3]),(s-spread,s+spread),(radians(14),radians(21)))
    elif site:
        lat,lon=NORTH[site]
        s=clocks(k)['S5']
        root=((e[2],e[3]),(s-300,s+300),(radians(lat),radians(lat)))
    else:
        lon=None
        root=((e[2],e[3]),(-pi,pi),(radians(14),radians(21)))
    weights=(.6,1/13713.44 if site else 1.,1.)
    stack=deque([(root,0)])
    n=0
    while stack:
        box,depth=stack.popleft()
        n+=1
        top,low=conditions(e,box,lon)
        limit=.25+.69*low/90 if threshold=='linear' else threshold
        if top<limit:
            continue
        t,h,lat=[(a+b)/2 for a,b in box]
        area,alt=point(e,t,h,lat,lon)
        if area>(.25+.69*alt/90 if threshold=='linear' else threshold)+1e-11:
            return 'yes',n,round(t,9),round(h,8),round(degrees(lat),6),round(area,9),round(alt,6)
        if depth>=66 or n>=200000:
            return 'unresolved',n,'','','','',''
        i=max(range(3),key=lambda j:(box[j][1]-box[j][0])*weights[j])
        a,b=box[i]
        mid=(a+b)/2
        for part in ((a,mid),(mid,b)):
            stack.append((box[:i]+(part,)+box[i+1:],depth+1))
    return 'no',n,'','','','',''


def run():
    table=[]
    for k,limit in ((-11772,0.),(-11766,.49),(-11937,0.),(-12435,.15)):
        res=can_reach(k,None,limit)
        assert res[0]=='no',(k,res)
        table.append((k,r.ECLIPSES[k],'band',limit,*res))
    fields='k date site criterion status boxes tt_from_t0 delta_T_or_hour_angle latitude area altitude'
    save('bessel_band',fields,table)
    selected=sorted({int(w['k']) for w in rows('phase_catalog')})
    out=[]
    for k in selected:
        if k not in ELEMENTS:
            continue
        for site in NORTH:
            for threshold in (0.,.25,.50,'linear'):
                res=can_reach(k,site,threshold)
                out.append((k,r.ECLIPSES[k],site,threshold,*res))
    for k in selected:
        if k not in ELEMENTS:
            continue
        for site in ('rectangle',None):
            for threshold in (0.,.25,.50,'linear'):
                res=can_reach(k,site,threshold)
                out.append((k,r.ECLIPSES[k],site or 'band',threshold,*res))
    save('bessel_phase',fields,out)
    print('Besselian search',len(out),'tests,',sum(w[4]=='unresolved' for w in out),'unresolved')


if __name__=='__main__':
    run()

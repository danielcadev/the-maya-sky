"""A continuous sky-model bound without a choice of longitude, UT or Delta T.

This is a conservative numerical enclosure for the interpolated tracks, with
explicit padding. It is not an interval-arithmetic certification of DE441 itself.
"""
from math import pi, radians, sin, cos, asin, hypot
from independent_sky import AU, D2R, NORTH, tracks, frame, angle, obscuration, save, Observer, scan, clocks, limits, interval

# A padding of 0.1 arcsec is applied to each apparent direction bound.
PAD=radians(.1/3600)


def bounds(coeff):
    """Absolute rate of a Newton polynomial for u=h/6+5, 0<=u<=10.

    Bound the product and its derivative by repeated use of the product rule.
    The last two guards exceed double-precision roundoff for this input.
    """
    val=abs(coeff[-1])
    deriv=0.
    for j in range(9,-1,-1):
        factor=max(j,10-j)
        deriv=deriv*factor+val
        val=val*factor+abs(coeff[j])
    return (deriv/6+1e-13)*1.00001


def rates(tr):
    result=[]
    for i in (0,4):
        da,dd,diam,dr=map(bounds,tr.coeff[i:i+4])
        radius=tr.sample(0)[i+3]+30*dr
        # Geocentric speed is bounded by radial speed plus angular motion.
        vmax=AU*(dr+radius*D2R*(da+dd))
        result.append((vmax,dr*AU,diam*D2R/7200))
    return result


def enclose(tr,site,cut,latitude=None,half_width=0.):
    """Split the largest source of positional uncertainty until all boxes pass.

    Each box independently spans TT and the absolute terrestrial orientation
    of an observer on a fixed parallel. This contains every rotation history.
    """
    if latitude is None:
        latitude=NORTH[site][0]
        sl,cl,q,z,_=frame(site)
    else:
        sl,cl=sin(radians(latitude)),cos(radians(latitude))
        e2=1-(1-1/298.257223563)**2
        n=6378.137/(1-e2*sl*sl)**.5
        q,z=n*cl,n*(1-e2)*sl
    alpha=radians(half_width)
    # A meridian arc has length at most 6400 km times its angle in radians.
    lat_pad=6400*alpha
    (vs,rs,aspeed),(vm,rm,mspeed)=rates(tr)
    weight=vm+vs*.004
    stack=[(0.,30.,0.,pi,0)]
    nodes=night=outside=covered=0
    maximum_bound=0.
    max_depth=0
    while stack:
        h,ht,th,w,depth=stack.pop()
        nodes+=1
        max_depth=max(depth,max_depth)
        assert depth<64
        vec=tr.sample(h)
        sun,moon,_=tr.position(h)
        x,y=q*cos(th),q*sin(th)
        a,b,c=sun[0]-x,sun[1]-y,sun[2]-z
        e,f,g=moon[0]-x,moon[1]-y,moon[2]-z
        ds,dm=hypot(a,b,c),hypot(e,f,g)
        # The observer moves at most q*w from the planet orientation at the midpoint.
        es=vs*ht+q*w+lat_pad+.001
        em=vm*ht+q*w+lat_pad+.001
        if es<ds and em<dm:
            us=asin(es/ds)+PAD
            um=asin(em/dm)+PAD
            alt=asin((cl*(a*cos(th)+b*sin(th))+sl*c)/ds)
            # Unit outward normal rotates by at most the longitude half-width.
            if alt+w+us+alpha<0:
                night+=1
                continue
            lower=max(0.,angle(a,b,c,e,f,g)-us-um)
            # Bound physical radii using distance and angular diameter separately.
            gs,gm=vec[3]*AU,vec[7]*AU
            s0,m0=vec[2]*D2R/7200,vec[6]*D2R/7200
            sm=(gs-ht*rs)*sin(s0-aspeed*ht)
            sp=(gs+ht*rs)*sin(s0+aspeed*ht)
            mp=(gm+ht*rm)*sin(m0+mspeed*ht)
            assert 0<sm<=sp and 0<mp<dm-em
            small_sun=asin(sm/(ds+es))-PAD
            large_sun=asin(sp/(ds-es))+PAD
            large_moon=asin(mp/(dm-em))+PAD
            if lower>=large_sun+large_moon:
                outside+=1
                continue
            # Area in units of the solar disk increases with radius ratio
            # and decreases with separation expressed in solar radii.
            upper=obscuration(large_moon/small_sun,lower/large_sun)
            if upper<cut-1e-6:
                covered+=1
                maximum_bound=max(maximum_bound,upper)
                continue
        if ht*weight>=q*w:
            stack.extend((h+t*ht/2,ht/2,th,w,depth+1) for t in (-1,1))
        else:
            stack.extend((h,ht,th+t*w/2,w/2,depth+1) for t in (-1,1))
    assert nodes==2*(night+outside+covered)-1
    return (tr.k,site,latitude,half_width,cut,nodes,night,outside,covered,max_depth,
            round(maximum_bound,8),round(vs,4),round(vm,4))


def run():
    results=[]
    for k,cut in [(-11766,.49),(-12435,.15),(-11772,0.),(-11937,0.)]:
        tr=tracks()[k]
        for site in NORTH:
            row=enclose(tr,site,cut)
            print('Rotation bound',row,flush=True)
            results.append(row)
        # WGS84 sea-level parallels covering an entire latitude band with no gaps.
        for j in range(56):
            results.append(enclose(tr,'band',cut,14+(j+.5)/8,1/16))
    save('rotation_bound','k site latitude half_width area_cap boxes night_leaves no_overlap_leaves bounded_leaves depth highest_leaf_bound sun_km_per_h moon_km_per_h',results)

    # A counterexample to extending the claim to the whole grid. This point is at sea.
    tr=tracks()[-11766]
    grid=scan(tr)[2]
    check=[]
    for dt in (clocks(tr.k)['S5'],clocks(tr.k)['S5-300'],800.):
        obs=Observer(tr,'N22W86',dt)
        peak=limits(obs,interval(obs,grid),3)[1]
        d=obs.disk(peak)
        check.append((tr.k,obs.site,round(dt,4),round(d.area,7),round(d.altitude,5)))
    assert check[-1][3]>.5
    save('latitude_control','k site delta_T area altitude',check)


if __name__=='__main__':
    run()

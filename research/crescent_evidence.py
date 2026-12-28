"""Can the proposed day adjustment arise from consistent local lunar clocks?"""
from collections import defaultdict,Counter
from itertools import accumulate,product
from math import asin,cos,sin,hypot,floor,remainder,pi

import restarts as r
from independent_sky import (Observer,Track,DATA,NORTH,R2D,SPIN,angle,rows,
                             clocks,cross,save,poly,evaluate,time_text,center)
from phase_evidence import MIX,text
from day_witnesses import K,SAMPLES,shifts,errors
from prepare_crescents import endpoints

# Local evening date labels, with no extra one-day shift for a new lunar month.
CRES=('Yallop_A','Yallop_AB','Odeh_A','Odeh_AB')
JL=('JL_signed','JL_absolute')
LAST=tuple('last_'+name for name in CRES)
KINDS=('NASA_UT','midnight','sunset')+CRES+JL+('sunrise',)+LAST
SPECIAL=(-12811,-12588)
EPOCHS=endpoints()


def load():
    raw={k:{} for k in EPOCHS}
    for name in ('de441','de441_twilight','de441_dawn'):
        for row in r.p.rows('evidence/'+name+'.csv'):
            k,h=map(int,row[:2])
            if k in raw:
                assert h not in raw[k] and abs(float(row[2])-center(k)-h/24)<1e-7
                raw[k][h]=tuple(map(float,row[3:]))
    return raw


class LongTrack:
    def __init__(self,k,raw):
        self.k=k
        self.t0=center(k)
        self.chunks={off:Track(k,{h:raw[h+off] for h in range(-30,31,6)}) for off in (-78,-48,0,48,78)}

    def sample(self,h):
        off=(0 if abs(h)<=24 else 48 if abs(h)<=66 else 78)*(1 if h>=0 else -1)
        return self.chunks[off].sample(h-off)

    def position(self,h):
        off=(0 if abs(h)<=24 else 48 if abs(h)<=66 else 78)*(1 if h>=0 else -1)
        return self.chunks[off].position(h-off)


def conjunctions():
    annual={int(w['year']):int(w['phase_table_delta_T']) for w in rows('phase_clocks',DATA)}
    diff=defaultdict(dict)
    for w in rows('conjunctions',DATA):
        v=float(w['moon_lon'])-float(w['sun_lon'])
        diff[int(w['k'])][int(w['offset_hours'])]=remainder(v,360)
    ut={int(k):r.jdn(date)-.5+(int(t[:2])+int(t[3:])/60)/24
        for k,date,t in r.p.rows('restarts/new_moons.csv')}
    result={}
    table=[]
    for k in EPOCHS:
        diffs=[diff[k][h] for h in range(-30,31,6)]
        assert all(a<b for a,b in zip(diffs,diffs[1:]))
        coef=poly(diffs)
        t=cross(lambda h:evaluate(coef,h/6+5),-30,30)
        result[k]=t
        tt=center(k)+t/24
        delta=annual[int(r.MONTHS[k][:4])]
        raw=(tt-ut[k])*86400
        table.append((k,r.MONTHS[k],round(tt,9),round(t,7),delta,clocks(k)['NASA'],
                      round(raw-clocks(k)['NASA'],4),round(raw-delta,4)))
    save('conjunction_times','k nasa_ut jd_tt tt_hours_from_center phase_dt jsex_dt diff_jsex_seconds diff_phase_seconds',table)
    print('Largest new-moon clock difference in seconds',max(abs(w[-1]) for w in table))
    return result


def limb(observer,h,body,sign):
    # Aim for the upper limb at the horizon, with 34 arcminutes of refraction.
    def f(u):
        pos=observer.direct(u,body)
        return pos[3]+pos[5]/7200+34/60
    a,b=sorted((h-3*sign,h+5*sign))
    assert f(a)*sign>0 and f(b)*sign<0,(observer.track.k,h,body,f(a),f(b))
    return cross(f,a,b)


def score(obs,t):
    s,m,theta=obs.track.position(t)
    sun,moon=obs.direct(t,10),obs.direct(t,301)
    st=theta+obs.rotation
    c,sn=cos(st),sin(st)
    def geoh(v):
        x,y,z,_=v
        return asin(((x*c+y*sn)*obs.c+z*obs.s)/hypot(x,y,z))
    # Yallop 1997, eqs 3.8 to 3.10. Geocentric separation and arc of vision.
    g_elong=angle(*s[:3],*m[:3])
    g_arc=(geoh(m)-geoh(s))*R2D
    parallax=asin(6378.137/hypot(*m[:3]))
    sd=.27245*parallax*R2D*60*(1+sin(geoh(m))*sin(parallax))
    wy=sd*(1-cos(g_elong))
    poly_w=lambda w: -6.3226*w+.7319*w*w-.1018*w**3
    q=(g_arc-(11.8371+poly_w(wy)))/10
    # Odeh eq 2. Airless topocentric arc and topocentric crescent width.
    def local(v):
        return v[0]-obs.q*c,v[1]-obs.q*sn,v[2]-obs.z
    t_elong=angle(*local(s),*local(m))
    t_arc=moon[3]-sun[3]
    wo=moon[5]/120*(1-cos(t_elong))
    v=t_arc-(7.1651+poly_w(wo))
    return (q,v,t_arc,wo,g_arc,wy,t_elong*R2D),(q>.216,q>-.014,v>=5.65,v>=2)


def lunar_clocks(obs,conj,detail):
    # Positive sign walks forward through evenings, negative walks back through mornings.
    jd=obs.local(conj)
    j=floor(jd+.5)
    found={'NASA_UT':r.jdn(r.MONTHS[obs.track.k]),'midnight':j}
    for sign,categories in ((1,CRES),(-1,LAST)):
        required=categories+JL if sign==1 else categories
        for i in range(4):
            day=j+i*sign
            h=conj+(day+sign*.25-jd)*24
            sun=limb(obs,h,10,sign)
            if day==j:
                if sign==1:
                    found['sunset']=j+int(sun<=conj)
                else:
                    found['sunrise']=j-int(sun>conj)
            if (sun-conj)*sign<=0:
                continue
            moon=limb(obs,h,301,sign)
            if (moon-sun)*sign<=0:
                continue
            t=sun+(moon-sun)*4/9
            a,ok=score(obs,t)
            for kind,yes in zip(categories,ok):
                if yes:
                    found.setdefault(kind,day)
            extra=['']*4
            if sign==1:
                # The signed expression follows Justeson and Lowry (2026).
                instant=cross(lambda u:obs.direct(u,10)[3]+4,sun,sun+1)
                body=obs.direct(instant,301)
                daz=remainder(body[2]-obs.direct(instant,10)[2],360)
                margins=[body[3]-3.55-1.67*sin(delta*pi/21) for delta in (daz,abs(daz))]
                for name,margin in zip(JL,margins):
                    if margin>0:
                        found.setdefault(name,day)
                extra=[round(q,7) for q in (body[3],daz,*margins)]
            if detail is not None:
                detail.append((('evening' if sign==1 else 'morning'),day,time_text(obs.local(sun)),
                               time_text(obs.local(moon)),time_text(obs.local(t)),
                               round(t-conj,4),round((moon-sun)*60,4),*(round(x,7) for x in a),
                               *map(int,ok),*extra))
            if all(name in found for name in required):
                break
    assert set(found)==set(KINDS),(obs.track.k,found)
    return found


def compute():
    raw=load()
    conjunction=conjunctions()
    days,twilight,check=[],[],[]
    calendar=defaultdict(dict)
    for k in EPOCHS:
        tr=LongTrack(k,raw[k])
        for h in (-75,-63,-51,-39,39,51,63,75):
            actual=raw[k][h]
            est=tr.sample(h)
            error=max(abs(remainder(est[j]-actual[j],360))*3600 for j in (0,1,4,5))
            clock=abs(remainder(est[8]-actual[8]*15-SPIN*actual[9]/86400,360))*3600
            assert error<.001 and clock<.02,(k,h,error,clock)
            check.append((k,h,round(error,9),round(clock,9)))
        for curve,dt in clocks(k).items():
            for site in NORTH:
                ob=Observer(tr,site,dt)
                detail=[] if k in SPECIAL else None
                found=lunar_clocks(ob,conjunction[k],detail)
                days.append((k,r.ECLIPSES[k],site,curve,time_text(ob.local(conjunction[k])),
                             *(found[kind] for kind in KINDS)))
                for rule,day in found.items():
                    calendar[site,curve,rule][k]=day
                if detail is not None:
                    twilight.extend((k,r.ECLIPSES[k],site,curve,*row) for row in detail)
    save('twilight_checks','k hour max_position_error_arcsec rotation_error_arcsec',check)
    save('lunar_days','k date_tt site curve conjunction_lmt '+' '.join(KINDS),days)
    save('twilight','k date_tt site curve side local_jdn solar_limb_lmt lunar_limb_lmt test_lmt signed_age_hours signed_lag_minutes q V top_arc W_odeh geo_arc W_yallop top_elongation '+' '.join(CRES)+' moon_at_minus4 delta_az JL_signed_margin JL_absolute_margin',twilight)
    return calendar


def test(calendar):
    intervals,totals=[],[]
    for y,phase in product((1083,1116),MIX):
        a=r.STARTS[y]
        steps=r.RULES[phase]*5
        ks=tuple(accumulate(steps,initial=a-8275))
        for (site,curve,rule),dates in sorted(calendar.items()):
            if rule=='NASA_UT' and (site,curve)!=('Chichen','S5'):
                continue
            label=('all','NASA') if rule=='NASA_UT' else (site,curve)
            durations=tuple(dates[v]-dates[u] for u,v in zip(ks,ks[1:]))
            shorts=[d for d,m in zip(durations,steps) if m==223]
            longs=[d for d,m in zip(durations,steps) if m==358]
            exceptions=[i for i,(d,m) in enumerate(zip(durations,steps),1) if d!=r.CLOCKS['rounded'][m]]
            intervals.append((y,phase,*label,rule,text(shorts),min(longs),max(longs),len(exceptions),
                              text(exceptions),text(durations)))
            for reading in ('figure','Guthe'):
                err=errors(a,phase,reading,durations)
                core=shifts(err,SAMPLES['repeat'],1)
                high=shifts(err,SAMPLES['high'],1)
                allsix=shifts(err,SAMPLES['all'],1)
                totals.append((y,phase,*label,rule,reading,text(core),text(high),text(allsix),
                               *(text(err[n]) for n in sorted(K))))
    save('lunar_intervals','anchor phase site curve rule short_durations min_long max_long changes changed_steps durations',intervals)
    save('lunar_tests','anchor phase site curve rule reading shifts_repeat shifts_high shifts_all '+text(sorted(K)),totals)
    for rule in KINDS:
        count=Counter(int(q[5].split()[3])
                      for q in intervals if q[0]==1116 and q[1]=='M5' and q[4]==rule)
        passed=Counter(q[5] for q in totals if q[0]==1116 and q[1]=='M5' and q[4]==rule and q[8])
        print('M5 step 20',rule,count,'all six',passed)


if __name__=='__main__':
    test(compute())


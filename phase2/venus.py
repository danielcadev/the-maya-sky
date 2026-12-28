"""D24 morning returns at Chichen Itza. The Mars test shares only the JPL reader."""
import hashlib
from urllib.parse import urlencode
from urllib.request import urlopen

import numpy as np


def horizons(body, first, last):
    """Daily JDUT. JPL target 4 is the Mars barycenter, 10 the Sun and 299 Venus."""
    mars = body == 4
    settings = dict(COMMAND=body, CENTER='500@399' if mars else 'coord@399',
                    SITE_COORD='-88.57,20.68,0', STEP_SIZE='1d', QUANTITIES='31,23' if mars else '2,7',
                    CAL_FORMAT='JD', CSV_FORMAT='YES', ANG_FORMAT='DEG', OBJ_DATA='NO')
    data = []
    for start in range(int(first), int(last)+1, 25000):
        stop = min(start+24999, int(last))
        offset = first-int(first)
        settings.update(START_TIME=f'JD{start+offset:.6f}', STOP_TIME=f'JD{stop+offset:.6f}')
        url = 'https://ssd.jpl.nasa.gov/api/horizons.api?format=text&' + urlencode(
            {k: f"'{v}'" for k,v in settings.items()})
        with urlopen(url, timeout=160) as f:
            raw = f.read().decode()
        if '$$EOE' not in raw or 'DE441' not in raw:
            raise ValueError(raw[:450])
        lines = raw.split('$$SOE')[1].split('$$EOE')[0].strip().splitlines()
        assert len(lines) == stop-start+1
        for i,line in enumerate(lines):
            cells = line.split(',')
            assert abs(float(cells[0])-(start+offset+i)) < 1e-6
            data.append([float(x) for x in cells[3:6]])
    a = np.array(data, dtype='<f8')
    print('JPL', body, len(a), hashlib.sha256(a.tobytes()).hexdigest(), flush=True)
    return a.T


def dawn(first, last):
    # Interpolate apparent position from noon UT to the instant the Sun reaches -6°.
    sun, venus = [horizons(body, first, last) for body in (10,299)]
    lat = np.radians(20.68)
    def at(x,t):
        step = (np.roll(x,-1)-x+180)%360-180
        return x + t*np.where(t<0, np.roll(step,1), step)
    t = np.zeros_like(sun[0])
    for _ in range(3):
        dec = np.radians(at(sun[1],t))
        h = -np.degrees(np.arccos((np.sin(np.radians(-6))-np.sin(lat)*np.sin(dec)) /
                                (np.cos(lat)*np.cos(dec))))
        t = (h+at(sun[0],t)-15*sun[2]+180)%360-180
        t /= 360.985647
    dec = np.radians(at(venus[1],t))
    hour = np.radians(15*sun[2]+360.985647*t-at(venus[0],t))
    return np.degrees(np.arcsin(np.sin(lat)*np.sin(dec)+np.cos(lat)*np.cos(dec)*np.cos(hour)))


def intervals(rises, gap, cut):
    # Pair returns directly, so the chosen Long Count origin cancels.
    span = rises[gap:]-rises[:-gap]
    return tuple(int(sum(abs(span-rule))) for rule in
                 (584*gap,round(583.92*gap),584*gap-cut))


def ritual(rises):
    """All 260-day multiples within half a nominal cycle of each observable gap."""
    out = {}
    for n in range(1,len(rises)):
        for days in range(((584*n-292+259)//260)*260,584*n+293,260):
            errors = abs(rises[:-n]+days-rises[n:])
            out[n,days-584*n] = (abs(100*days-58392*n)/100, float(errors.mean()),
                                 float(errors[:61].mean()) if n<=65 else None)
    for j,limit in [(0,65),(1,65),(2,65),(0,125),(1,125)]:
        ranking = sorted((v[j],*k) for k,v in out.items() if k[0]<=limit)
        print(('mean period','dawn pairs','matched starts')[j],limit,
              [(n,c,round(x,5)) for x,n,c in ranking[:4]])
    return out


def run():
    n = np.arange(122,248)
    base = 9*144000 + 9*7200 + 9*360 + 16*20
    dates = base+584283+584*n
    first = int(dates[0]-65)
    alt = dawn(first, int(dates[-1]+65))
    corr = np.where(n<183,8,12)
    for horizon in (0,3):
        up = alt >= horizon+3
        rises = first+1+np.flatnonzero(~up[:-1] & up[1:])
        assert len(rises)==126 and max(abs(rises-dates))<60
        for g in (584283,584285):
            error = dates + (g-584283) - rises
            loss = lambda c: int(np.abs(error-c).sum())
            trials = [loss(np.roll(corr,s)) for s in range(len(corr))]
            yield (g,horizon,loss(0),loss(np.rint(.08*n)),loss(corr),
                   sum(v<=trials[0] for v in trials),trials.count(trials[0])), rises


if __name__ == '__main__':
    for row,rises in run():
        print('GMT, horizon, absolute day sums (584, mean, D24), rank, ties:',row)
        if row[0]==584283:
            print('57 and 61 elapsed sums (584, mean, D24):',intervals(rises,57,8),intervals(rises,61,4))
            ritual(rises)

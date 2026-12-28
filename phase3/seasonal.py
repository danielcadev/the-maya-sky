"""D61–69. Fixed historical reading, 91-day control and common rotations."""
from datetime import date
from hashlib import sha256
from itertools import accumulate
from math import floor
from urllib.parse import urlencode
from urllib.request import urlopen

J0 = 1721425  # Add to proleptic Gregorian ordinal to get the Julian day number.
A = [9,5,1,10,6,2,11,7,3,12,8,4,13]
B = [11,13,11,1,8,6,4,2,13,6,6,8,2]
BASE = 10*144000 + 6*7200 + 360 + 20 + 5 + 584283
UPPER = BASE + 91
LOWER = UPPER + 218
MARCH = UPPER + sum(A) + sum(B[:9])  # D68a, column 23
JUNE = LOWER + sum(B[:3])           # D66b, column 4
WIDTH = (B[9], B[3])
DRIFT = 5*(365.2422-364)
# Bricker & Bricker (1988), Table 1, rows 2–14. Row 11 occurs in both formats.
BASES = """8.11.7.13.5 8.16.3.12.3 8.16.14.9.3 8.16.14.11.5 9.17.8.8.5 9.18.4.8.4
10.3.11.6.4 10.4.6.15.14 10.6.1.1.5 10.6.10.6.3 10.7.4.3.5 10.8.5.0.6 10.11.5.14.5""".split()
MARKS = [set(accumulate(row[:-1],initial=0)) for row in (A+B,B+A)]
WINDOW = [range(MARCH-UPPER,MARCH-UPPER+6),range(JUNE-LOWER,JUNE-LOWER+1)]


def solar_data(first=date(950,1,1).toordinal()+J0,last=date(960,1,1).toordinal()+J0):
    params = dict(COMMAND=10, CENTER='500@399', QUANTITIES='2,31', ANG_FORMAT='DEG', STEP_SIZE='6h',
                  START_TIME=f'JD{first}', STOP_TIME=f'JD{last}', TIME_TYPE='UT',
                  CAL_FORMAT='JD', CSV_FORMAT='YES', OBJ_DATA='NO')
    url = 'https://ssd.jpl.nasa.gov/api/horizons.api?format=text&' + urlencode(
        {key: f"'{value}'" for key,value in params.items()})
    with urlopen(url, timeout=160) as response:
        raw = response.read().decode()
    if '$$EOE' not in raw or 'DE441' not in raw or 'ObsEcLon' not in raw:
        raise ValueError(raw[:500])
    lines = raw.split('$$SOE')[1].split('$$EOE')[0].strip().splitlines()
    rows = [line.split(',') for line in lines]
    data = [(float(r[0]),float(r[5]),float(r[4])) for r in rows]
    assert len(data)==4*(last-first)+1 and all(t==first+i/4 for i,(t,x,d) in enumerate(data))
    digest = sha256(''.join(f'{t:.2f} {x:.7f} {d:.7f}\n' for t,x,d in data).encode()).hexdigest()
    print('JPL DE441, JDUT, longitude, declination', first, len(data), digest, flush=True)
    return data


def crossings(data, register=None):
    """Interpolate the apparent geocentric longitude through each quadrant boundary."""
    events = []
    for (t,x,_),(u,y,_) in zip(data,data[1:]):
        step = (y-x)%360
        assert 0.9*(u-t) < step < 1.1*(u-t)
        if x//90 != y//90 and (register is None or int(y//90)%2==register):
            if register is None:
                assert int(y//90)==len(events)%4
            events.append(t+(u-t)*(90-x%90)/step)
    if register is None:
        assert len(events)==40
    return events


def zeniths(data):
    """Local dates when apparent solar declination crosses the latitude of Chichen Itza."""
    return days([t+(u-t)*(20.68-x)/(y-x) for (t,_,x),(u,_,y) in zip(data,data[1:])
                 if (x<20.68)!=(y<20.68)])


def days(events, longitude=-88.57):
    return [floor(t+0.5+longitude/360) for t in events]


def score(dates, june=JUNE, shift=0, tolerance=0):
    """Keep March/September and June/December paired. Shift both registers together."""
    hits = [0]*4
    for i,d in enumerate(dates):
        k = i%2
        phase = (d-(MARCH,june)[k]-shift+tolerance)%182
        hits[i%4] += phase < WIDTH[k]+2*tolerance
    return tuple(hits)


def compare(dates, **options):
    totals = [sum(score(dates,shift=s,**options)) for s in range(182)]
    return score(dates,**options), sum(t>=totals[0] for t in totals), sum(totals)/182


def rotations(dates, marks):
    phases = {m%182 for m in marks}
    return [sum((d-s)%182 in phases for d in dates) for s in range(182)]


def zenith_test(data):
    dates = zeniths(data)
    for label,rows in [('D65–69',MARKS),('91 days',[range(0,182,91)]*2),
                       ('Weekly',[range(0,182,7)]*2)]:
        marks = [t+d for t,row in zip((UPPER,LOWER),rows) for d in row]
        hits = rotations(dates, marks)
        yield label,hits[0],sum(n>=hits[0] for n in hits),sum(hits)/182


def restart_trials():
    """Compare each fresh entry with the preceding clock in the same register."""
    prior = {}
    for lc in BASES:
        base = 584283+sum(int(v)*w for v,w in zip(lc.split('.'),(144000,7200,360,20,1)))
        k = {3:0,13:1}[(base-584283+3)%13+1]  # upper or lower register
        old = prior.get(k)
        prior[k] = base
        if old is None or base==BASE:  # first in each series and the original 949 example
            continue
        sky = solar_data(base+90,base+182+1830)
        for name,dates,marks in [('solstice' if k else 'equinox',days(crossings(sky,k)),WINDOW[k]),
                                 ('zenith',zeniths(sky),MARKS[k])]:
            for offset in (91,182):
                entry = base+offset
                sample = [d for d in dates if d>=entry][:10]
                assert len(sample)==10
                hits = rotations(sample,[entry+m for m in marks])
                yield offset,name,entry,old+offset,sample,hits


def gains(trials):
    """Apply the same rotation to all new and continued schedules, preserving their gaps."""
    for offset in (91,182):
        for kind in ('season','zenith'):
            group = [(hits,old-entry) for n,name,entry,old,_,hits in trials
                     if n==offset and (name=='zenith')==(kind=='zenith')]
            new = [sum(h[s] for h,gap in group) for s in range(182)]
            gain = [new[s]-sum(h[(s+gap)%182] for h,gap in group) for s in range(182)]
            yield offset,kind,new[0],new[0]-gain[0],sum(x>=new[0] for x in new),sum(x>=gain[0] for x in gain)


def run(events):
    local = days(events)
    for j in (0,20):
        dates = local[j:j+20]
        print('Five years from',950+j//4,'(March, June, September, December), rank / 182, null mean')
        print('Published',compare(dates),'Equal quarters',compare(dates,june=MARCH+91))
        for label, offsets in [('One day either side',dict(tolerance=1)),('584285',dict(shift=2))]:
            print(label,score(dates,**offsets),'Equal quarters',score(dates,june=MARCH+91,**offsets))
        print('UT',score(days(events,0)[j:j+20]))
    print('Modern reset after 1,820 days',round(DRIFT),score(local[20:],shift=round(DRIFT)))
    print('Five-year excess over 1,820 days', [round(events[i+20]-events[i]-1820,5) for i in range(4)])


if __name__ == '__main__':
    data = solar_data()
    run(crossings(data))
    print('Zenith, hits, rank, mean',list(zenith_test(data)))
    print('Offset, test, fresh, continued, hit rank, gain rank',list(gains(list(restart_trials()))))

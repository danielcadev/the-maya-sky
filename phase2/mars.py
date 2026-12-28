"""D43b–45b, fixed 3 Lamat base. Compare like-for-like placements on a 260-day calendar."""
import numpy as np
from venus import horizons

BASE = 9*144000 + 19*7200 + 7*360 + 15*20 + 8 + 584283
FIRST = (2141461-BASE+779)//780  # First complete run after 1 Jan 1151 Julian
STOP = (2269299-BASE)//780       # Exclusive, before 1 Jan 1501 Julian


def sky(a,b):
    # Geocentric apparent positions near 23:30 mean solar time in Chichen Itza.
    jd = BASE + .725
    lon, _, sep = horizons(4, jd+a*780-1, jd+b*780)
    speed = (np.diff(lon)+180)%360-180
    prev, after = speed[:-1], speed[1:]
    near = sep[1:-1] > 90
    first = (prev>=0) & (after<0)
    last = (prev<0) & (after>=0)
    peak = (sep[1:-1]>=sep[:-2]) & (sep[1:-1]>sep[2:]) & near
    assert np.all(near[first|last])
    return (after<0).reshape(-1,780), [np.flatnonzero(v) for v in (first,peak,last)]


def run():
    loop, anchor = sky(0,1)
    retro, events = sky(FIRST,STOP)
    entry = retro.sum(axis=0)
    marks = np.array([0,19,38,57])  # 19 + 19 + 19 + 21, repeated ten times
    phases = np.arange(78)
    gap = abs((phases[:,None]-marks+39)%78-39).min(axis=1)
    # Rotating by 260 leaves ritual dates and number of forecasts unchanged.
    shifts = np.array([0,260,520])
    print('818 offsets: start, greatest elongation, end', [v.tolist() for v in anchor],
          'entry retrograde', bool(loop[0,78]))
    print('Complete cycles, retrograde entries by ritual placement, rank / 780:',
          len(retro),entry[(78+shifts)%780],int(sum(entry>=entry[78])))
    score = sum(np.bincount(ev%78,minlength=78) @ gap[(phases[:,None]-phases)%78] for ev in events)
    print('Events by type, summed absolute days by ritual placement, rank / 78:',
          list(map(len,events)),score[shifts%78],int(sum(score<=score[0])))
    return anchor, retro, events, score


if __name__ == '__main__':
    run()

"""Run from the workspace with python3 -B phase3/verify_phase3.py. Internet required."""
from datetime import date
import seasonal as s

if not __debug__:
    raise SystemExit('Assertions must be enabled.')

assert sum(s.A)==sum(s.B)==91 and 20*91==5*364==7*260
assert (s.MARCH,s.JUNE,s.WIDTH)==(2068119,2068212,(6,1))
assert [date.fromordinal(d-s.J0) for d in (s.BASE,s.UPPER,s.LOWER)] == [
    date(949,7,12),date(949,10,11),date(950,5,17)]
data = s.solar_data()
events = s.crossings(data)
daily = s.crossings(data[::4])
assert max(abs(x-y)*86400 for x,y in zip(events,daily)) < 8
assert s.days(events)==s.days(daily)
first,second = s.days(events)[:20],s.days(events)[20:]
assert [d-2068119-364*y+1 for y,d in enumerate(first[::4])]==[1,2,4,5,6]
assert all(6.20<events[i+20]-events[i]-1820<6.24 for i in range(4))

# Independently expand the calendar into actual sets of Julian day numbers.
for june,rank in [(2068212,7),(2068210,6)]:
    for block,expected in [(first,(5,0,1,0)),(second,(0,0,0,0))]:
        for shift in range(182):
            eq = {2068119+shift+182*i+k for i in range(-1,20) for k in range(6)}
            sol = {june+shift+182*i for i in range(-1,20)}
            hits = tuple(sum(d in (eq,sol)[k%2] for d in block[k::4]) for k in range(4))
            assert hits==s.score(block,june,shift)
        assert s.compare(block,june=june)==(expected,rank if block==first else 182,70/182)
assert s.score(first,tolerance=1)==(5,1,2,1) and s.score(first,2068210,tolerance=1)==(5,0,2,0)
assert s.score(first,shift=2)==(3,1,3,1) and s.score(first,2068210,2)==(3,0,3,0)
assert s.score(second,shift=round(s.DRIFT))==(5,0,1,0)
assert s.score(s.days(events,0))==(5,0,1,0)
s.run(events)
print('Verified all 40 solar events and both sets of 182 rotations.')

z = s.zeniths(data)
assert z==s.zeniths(data[::4]) and len(z)==20
assert [date.fromordinal(d-s.J0).month for d in z]==[5,7]*10
zenith = list(s.zenith_test(data))
assert [r[1:] for r in zenith]==[(5,131,980/182),(0,182,80/182),(6,104,1040/182)]
print('Zenith, hits, rank, mean',zenith)

# Independently recover the two chronological series from Table 1's Gregorian column.
series = ['0266-02-23 0371-07-03 0779-05-25 0795-03-01 0900-07-08 0915-10-28 '
          '0949-07-12 0972-04-22 0992-11-04 1052-09-30','0360-09-16 0371-05-22 0958-09-01']
predecessor = {}
for k,row in enumerate(series):
    bases = [date.fromisoformat(d).toordinal()+s.J0 for d in row.split()]
    predecessor.update({b:(a,k) for a,b in zip(bases,bases[1:]) if b!=s.BASE})
trials = list(s.restart_trials())
assert len(trials)==40 and {e-n for n,_,e,*_ in trials}==set(predecessor)
for n,name,entry,old,sample,hits in trials:
    previous,k = predecessor[entry-n]
    assert old-n==previous and entry<=min(sample)<max(sample)<entry+1830
    row = (s.A+s.B,s.B+s.A)[k]
    marks = [sum(row[:i]) for i in range(26)] if name=='zenith' else (range(160,166),[35])[k]
    check = [0]*182
    for day in sample:
        for m in marks:
            check[(day-entry-m)%182] += 1
    assert check==hits
results = list(s.gains(trials))
assert results==[(91,'season',2,0,88,61),(91,'zenith',12,15,165,153),
                 (182,'season',2,11,87,178),(182,'zenith',15,11,79,23)]
print('Verified ten candidate resets. Offset, test, fresh, continued, hit rank, gain rank',results)

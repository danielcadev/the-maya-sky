"""Run with python3 -B phase2/verify_phase2.py. Needs NumPy and live NASA Horizons."""
from hashlib import sha256
from statistics import mean
import numpy as np
import lunar, venus, mars

if not __debug__:
    raise SystemExit('Assertions must be enabled.')

for name in ('restart_inputs','role_inputs','outputs'):
    for line in (lunar.V1/(name+'.sha256')).read_text().splitlines():
        expected,path = line.split()
        assert sha256((lunar.V1/path).read_bytes()).hexdigest()==expected, path

months,sun,moon,peak,station,counts = lunar.run()
assert len(months)==4329 and len(sun)==127 and len(moon)==326
assert [m for m in station if station[m]=='C' and counts[m]]==[17,23,111,152,158,246,287,293,381]
assert sum(v>0 for v in counts.values())==32
# Generate alerts directly from successive tables, including overlaps.
def alerts(group):
    return {start+m for start in range(-11338,max(months)+1,358) for m in station
            if station[m]==group and start+m in months}
old,extra = alerts('I'),alerts('C')
assert not old & extra and len(old)==593 and len(extra)==157
for a, totals in [(old-sun,(470,117,91,56)),(extra-sun,(155,58,47,18))]:
    offsets = {(k+11338)%358 for k in a}
    rates = []
    for shift in range(358):
        b = {k for k in months-sun if (k+11338-shift)%358 in offsets}
        rates.append(len(b & moon)/len(b))
    assert (len(a),len(a & moon),len(a & peak),sum(x>=rates[0] for x in rates))==totals

expected = [(619,2471,1879),(435,2219,1627),(905,2765,2173),(661,2513,1921)]
for (result,rises),target in zip(venus.run(),expected,strict=True):
    g,h,plain,arithmetic,corrected,rank,ties = result
    assert (plain,arithmetic,corrected)==target and rank==126
    start = 1364360+g
    schedule = [start+t+584*i for t,size in [(71240,61),(106860,65)] for i in range(size)]
    assert sum(abs(x-y) for x,y in zip(schedule,rises,strict=True))==corrected
    assert sum(abs(start+round(583.92*i)-r) for i,r in enumerate(rises,122))==arithmetic
    print('Venus',result,flush=True)
    if g==584283:
        for gap,cut in [(57,8),(61,4)]:
            checks = [int(sum(abs(b-a-t) for a,b in zip(rises,rises[gap:])))
                      for t in (584*gap,round(583.92*gap),584*gap-cut)]
            assert tuple(checks)==venus.intervals(rises,gap,cut)
            print('Elapsed',gap,checks,flush=True)

        tab = venus.ritual(rises)
        assert len(tab)==282 and sum(n<=65 for n,c in tab)==147
        for metric in (0,2):
            ranked = sorted((v[metric],n,c) for (n,c),v in tab.items() if n<=65)
            assert [(n,c) for x,n,c in ranked[:2]]==[(61,-4),(57,-8)]
            assert ranked[1][0]<ranked[2][0]
        assert [round(x*61) for x,n,c in ranked[:2]]==([102,218] if h==0 else [134,215])
        full = sorted(tab,key=lambda k:tab[k][1])
        assert (full[0],full[1],full[3])==((122,-8),(61,-4),(57,-8)) and tab[full[0]][1]==1.5
        for n in range(1,126):
            spans = rises[n:]-rises[:-n]
            assert max(abs(spans-584*n))<120
            for c in range(-292,293):
                if (584*n+c)%260==0:
                    theoretical,paired,common = tab[n,c]
                    err = [abs(int(d)-584*n-c) for d in spans]
                    assert theoretical==abs(100*c+8*n)/100 and mean(err)==paired
                    if n<=65: assert mean(err[:61])==common
                    if n in (57,61) and c!={57:-8,61:-4}[n]:
                        assert min(err)>max(abs(spans-(33280 if n==57 else 35620)))
        for gmt in (584283,584285):
            idx = np.flatnonzero((rises-1364360-gmt)%260==0)
            assert len(idx)==0
            print('Exact 1 Ahau starts',gmt,h,idx.tolist(),flush=True)

anchor,retro,events,score = mars.run()
assert [v.tolist() for v in anchor]==[[53],[85],[118]]
assert retro.shape==(163,780) and retro[:,[78,338,598]].sum(axis=0).tolist()==[162,0,0]
assert sum(retro.sum(axis=0)>=162)==16 and [len(v) for v in events]==[163]*3
ticks = np.arange(-78,858,78)[:,None]+[0,19,38,57]
days = np.concatenate(events)%780
for shift in range(78):
    assert sum(abs(days[:,None]-ticks.ravel()-shift).min(axis=1))==score[shift]
assert score[[0,26,52]].tolist()==[2527,2248,2352] and sum(score<=score[0])==71
print('Verified all three tests.')

"""Regional lunar opportunities during v1's 1083, 358-month retained schedule."""
import csv
from math import comb
from pathlib import Path

V1 = Path(__file__).resolve().parents[1]/'research'


def rows(name):
    with (V1/(name+'.csv')).open() as f:
        return list(csv.DictReader(f))


def hyper(N,K,n,x):
    return sum(comb(K,j)*comb(N-K,n-j) for j in range(x,min(n,K)+1))/comb(N,n)


def run():
    months = {int(r['k']) for r in rows('data/restarts/new_moons') if '1151'<=r['date'][:4]<='1500'}
    anchor = next(int(r['k']) for r in rows('data/restarts/eclipses') if r['date']=='1083-04-19')
    solar = {int(r['k']) for r in rows('results/restarts/local_sky')
             if r['curve']=='S5' and r['horizon']=='3'} & months
    kinds = {int(r['k']):r['type'][0] for r in rows('data/roles/lunar') if r['type'][0] in 'PT'}
    visible, peak = set(), set()
    for r in rows('results/roles/transfer_lunar_sky'):
        k = int(r['k'])
        if k not in months or r['site'] not in ('Chichen','Uxmal','Tulum','Cozumel'):
            continue
        if max(float(r[j]) for j in ('start','early','greatest','late','end'))>3:
            visible.add(k)
        if float(r['greatest'])>3:
            peak.add(k)
    quiet = months-solar
    station = {int(r['lunation']):r['class_fig1'] for r in rows('data/stations')}
    intended = {m%358 for m in station if station[m]=='I'}
    extra = {m%358 for m in station if station[m]!='I'}
    buckets = [{k for k in quiet if (k-anchor)%358==i} for i in range(358)]
    print('Months, solar, umbral visible, visible at maximum:',len(months),len(solar),len(visible),len(peak))
    for label,mask in [('55',intended),('added',extra-intended)]:
        shifts = [set().union(*(buckets[(i+s)%358] for i in mask)) for s in range(358)]
        sample = shifts[0]
        n, x = len(sample), len(sample & visible)
        total = sum(kinds[k]=='T' for k in sample & visible)
        rates = [len(b & visible)/len(b) for b in shifts]
        N,K,M = len(quiet & kinds.keys()), len(quiet & visible), len(sample & kinds.keys())
        print(label,'n, hits, total-type, at peak:',n,x,total,len(sample & peak))
        print('Rotation mean count at n, rank / 358:',n*sum(rates)/358,sum(v>=rates[0] for v in rates))
        print('Conditional N,K,M, expectation, upper tail:',N,K,M,M*K/N,hyper(N,K,M,x))
    counts = {m:len(buckets[m%358]&visible) for m in station}
    added = {m:x for m,x in counts.items() if station[m]!='I'}
    x,K = sum(v>0 for v in added.values()),sum(v>0 for v in counts.values())
    print('Extra stations by month:',added,'overlap residues:',extra & intended)
    print('Station types with matches, out of 14 and 69, random 14 mean, upper tail:',
          x,K,14*K/69,hyper(69,K,14,x))
    return months,solar,visible,peak,station,counts


if __name__ == '__main__':
    run()

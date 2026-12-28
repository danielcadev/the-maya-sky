"""Repeat the fixed restart comparison with different lifetimes for the old table."""
from collections import Counter
from five_core import GRACE, NODE, save, r, positions, WIDTH, signature
from five_layouts import CHECK, OPTIONS, half, packed_targets, columns


def run():
    results, examples = [], []
    target = packed_targets(r.MAIN)['north']
    for policy in GRACE:
        cols = [columns(r.MAIN,year,policy,k) for year,k in CHECK]
        v = [positions('raw', NODE)]
        left,right = half(OPTIONS[:4],v,cols), half(OPTIONS[4:],v,cols)
        totals = Counter()
        worst = {}
        for size in sorted(left):
            for one,n1,a,b,i1,range1,first in left[size]:
                inc = int(23 in one)
                lo,hi = range1[0]
                for two,n2,c,d,i2,range2,second in right[55-size]:
                    l,h = range2[0]
                    match = int(max(h,hi)-min(l,lo)<=WIDTH)
                    nf = n1+n2
                    tests = []
                    for off,year in ((0,1083),(3,1116)):
                        m1 = first[off]|second[off]
                        m2 = first[off+1]|second[off+1]
                        m3 = first[off+2]|second[off+2]
                        a1,a2,a3 = (m1&target).bit_count(),(m2&target).bit_count(),(m3&target).bit_count()
                        b1,b2,b3 = m1.bit_count(),m2.bit_count(),m3.bit_count()
                        absdiff = a2-max(a1,a3)
                        pctdiff = min(a2*b1-a1*b2,a2*b3-a3*b2)
                        tests.extend(((absdiff>0)-(absdiff<0),(pctdiff>0)-(pctdiff<0)))
                        if pctdiff<=0:
                            key = (inc,year,match)
                            score = a2/b2-max(a1/b1,a3/b3)
                            if key not in worst or score<worst[key][0]:
                                worst[key] = (score,a1,b1,a2,b2,a3,b3,signature(one|two))
                    totals[inc,nf,match,*tests] += 1
        assert sum(totals.values())==1008270
        results.extend((policy,*key,n) for key,n in sorted(totals.items()))
        examples.extend((policy,*key,round(100*w[0],6),*w[1:]) for key,w in sorted(worst.items()))
        print(policy, 'wins over both rivals at both starts',
              [sum(n for k,n in totals.items() if k[i]==1 and k[i+2]==1) for i in [3,4]],
              'raw', [sum(n for k,n in totals.items() if k[2] and k[i]==1 and k[i+2]==1) for i in [3,4]])
    save('retention','retention includes23 fives raw hits1083 rate1083 hits1116 rate1116 lists',results)
    save('retention_examples','retention includes23 anchor raw rate_margin_pp hits223 w223 hits358 w358 '
         'hits405 w405 months',examples)


if __name__=='__main__':
    run()

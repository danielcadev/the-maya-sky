"""Post-protocol test of fixed day labels versus recalculated dates."""
from collections import defaultdict
from calendar_evidence import G, NAMES, ordinal, sign_name, read_raw, maya_date
from role_evidence import C, COL, DAY, FIG, FULL, OUT, PRIMARY, r, save, sky, solar, text
from role_models import FIXED, PRIORITY
from phase_evidence import K790, active
from prepare_restarts import jdn


def dist(day, start):
    if start is None:
        return ''
    return min(abs((start+j-day+130)%260-130) for j in range(3))


def run():
    delta0 = jdn(r.ECLIPSES[K790])
    anchor = ordinal(5, 'Cib')
    locations = defaultdict(dict)
    for w in sky.rows('sky'):
        if w['site'] in sky.NORTH and w['curve']=='S5' and w['horizon']=='3' and w['overlap']=='1':
            locations[int(w['k'])][w['site']] = int(w['local_jdn'])
    # A local event is counted once per issuer. Show all possible site-date differences.
    unique, detail, test = {}, [], []
    for year,a in r.STARTS.items():
        for step in FIXED:
            for k in sorted(solar()[PRIMARY]):
                if k <= a or r.MONTHS[k][:4] > '1500':
                    continue
                for m,_ in active(k,a,step):
                    if m not in FULL or k-m<a:
                        continue
                    w = G[COL[m]-1]
                    coeff, idx = read_raw(w)
                    first = ordinal(coeff,NAMES[idx]) if coeff and idx is not None else None
                    edited = ordinal(int(w['coefficient_edited']),w['sign_edited'])
                    group = 'C' if m in C else 'I'
                    assert (k-m-a)%int(step)==0
                    for day in sorted(set(locations[k].values())):
                        sites = text(s for s,d in locations[k].items() if d==day)
                        actual = (anchor + day-delta0)%260
                        assert sign_name(actual)==maya_date(day,584286)[1]
                        unique[k,m,day] = group
                        diffs = sorted({day-d for s,d in locations[k-m].items() if locations[k].get(s)==day})
                        detail.append((year,step,(k-m-a)//int(step),k-m,k,r.ECLIPSES[k],sites,day,m,COL[m],
                                       group,text(diffs),DAY[m],sign_name(first) if first is not None else '',
                                       sign_name(edited),sign_name(actual),dist(actual,first),dist(actual,edited),
                                       *(dist(actual+n,edited) for n in (1,3))))
    save('day_signs','anchor step block origin_k k eclipse_tt sites local_jdn month column group '
         'interval_from_local_origin fig1_days raw_first edited_first projected_790 raw_error '
         'edited_error edited_error_584285 edited_error_584283',detail)
    for m in C:
        selected = [row for row in detail if row[8]==m]
        by_date = {(w[4],w[7]):w for w in selected}
        for mode,i in [('raw_790',16), ('edited_790',17),('edited_584285',18),('edited_584283',19)]:
            digits = [row[i] for row in by_date.values() if row[i]!='']
            test.append((m,mode,len(by_date),len(digits),digits.count(0),sum(x<=1 for x in digits),
                         text(sorted({w[5] for w in by_date.values() if w[i]==0}))))
    save('day_sign_summary', 'month test dates readable exact within_one matching_dates',test)
    print('Fixed-sign checks:',len(unique),'distinct event, month and local day combinations.')


if __name__=='__main__':
    run()

"""Read-only check of D53 and the 934-lunation test. Standard library only.

No imports from the rest of the project. No I/C labels, day totals, table
epochs or eclipse scores enter the common-window test.
"""
import csv
from pathlib import Path

DATA = Path(__file__).resolve().parent / 'data'
NAMES = ('Imix Ik Akbal Kan Chicchan Cimi Manik Lamat Muluc Oc Chuen Eb Ben Ix '
         'Men Cib Caban Eznab Cauac Ahau').split()


def read(name):
    with (DATA / name).open() as f:
        return list(csv.DictReader(f))


def run():
    columns = {int(w['lunation']): int(w['column']) for w in read('stations.csv')}
    dates = {w['date']:int(w['k']) for w in read('restarts/eclipses.csv')}
    rows = {int(w['column']):w for w in read('evidence/guthe_1921.csv')}
    first = {}
    for i, row in rows.items():
        coeff = row['coefficient_raw']
        sign = row['sign_raw'].replace('Enzab', 'Eznab')
        if coeff.isdigit() and sign in NAMES:
            first[i] = next(t for t in range(260) if NAMES[t%20]==sign and 1+t%13==int(coeff))

    def span(x,y,spacing=17330906):
        # Integers in units of 0.00001 day. Look for the closest multiple of 260 days.
        i, j = columns[x], columns[y]
        if i not in first or j not in first:
            return None
        d = (first[j]-first[i])*100000 - (j-i)*spacing
        return min(abs(d+26000000*b) for b in range(-48,49))

    assert (columns[23],columns[241])==(4,41)
    assert (first[41]-first[4])%260==198 and span(23,241)==2556478
    assert span(381,241)==2541744
    print('D53 · minimum spread for 23 and 241 is 25.56478 days. For 381 and 241 it is 25.41744.')
    print('The comparison width is 23.55 days. With two days added, using 173.31 gives',
          span(23,241,17331000)/100000, 'against 25.55.')

    start = dates['1116-01-16']
    def issuers(date):
        return [m for m in columns if (dates[date]-start-m)%358==0]
    assert issuers('1048-09-10')==[241] and issuers('1494-03-07')==[23,381]
    print('358 from 1116 needs 241 for September 1048 and either 23 or 381 for March 1494.')

    gap = dates['1048-09-10'] - dates['0973-03-07']
    assert gap==934
    pairs = []
    for x in columns:
        for y in columns:
            d = gap+x-y
            for long in range(d//358+1):
                if (d-long*358)%223==0:
                    pairs.append((long,(d-long*358)//223,x,y))
    known = [span(x,y) for _,_,x,y in pairs if span(x,y) is not None]
    assert len(pairs)==55 and len(known)==49 and min(known)>2355000
    assert {columns[x] for pair in pairs for x in pair[2:] if columns[x] not in first}=={18,19}
    print('973 to 1048 · 55 assignments. The 49 with both day labels exceed the width.')
    # Infer one missing component on each side using only local information.
    first[18]=(first[17]+int(rows[18]['lower_raw']))%260
    first[19]=(first[20]-int(rows[20]['lower_raw']))%260
    assert first[18]%13+1==int(rows[18]['coefficient_raw'])==8
    assert NAMES[first[19]%20]==rows[19]['sign_raw']=='Chicchan'
    assert (first[19]-first[18])%260==int(rows[19]['lower_raw'])==148
    costs = [span(x,y) for _,_,x,y in pairs]
    assert None not in costs and min(costs)==2441744
    rescued = [row for row, cost in zip(pairs,costs) if cost<=2455000]
    assert sorted(rescued)==[(3,0,152,12),(3,0,211,71),(3,0,246,106)]
    print('Filling columns 18 and 19 gives a minimum of 24.41744 days.')
    print('One more day admits exactly three assignments. Each needs three steps of 358.')
    for long,short,x,y in rescued:
        print(f'{long} x 358 + {short} x 223 + {y} - {x} = {gap}')


if __name__=='__main__':
    run()

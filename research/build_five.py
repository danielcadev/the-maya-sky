"""Build a single offline field guide to the maximal-run test."""
import json
from five_core import FIXED, GRACE, ROOT, YEARS, forms, measures, r, rows

VIEW = ROOT / 'viewer'
TARGETS = ('solar_north','solar_area25','region','lunar_Copan','solar_world')


def payload():
    lo, hi = r.window(r.MAIN)
    def candidates(pattern):
        return [w for w in rows('bbw_cases') if w['pattern']==pattern and w['gmt']=='584283'
                and w['clock']=='catalog' and w['first_year']=='0900-1500' and int(w['max_error'])<=3]
    consecutive={w['k1'] for w in candidates('mixed')}
    return dict(bounds=[lo,hi], rules=list(map(int,FIXED)), grace=GRACE,
                anchors={755:-15388,926:-13275,**{y:r.STARTS[y] for y in YEARS}},
                candidates=[[int(w['first'][:4]),int(w['max_error']),w['k1'] in consecutive,
                             66<=int(w['first_pop'])<=78,int(w['distance_yax'])]
                            for w in candidates('mixed_allow_extra')],
                lunar={year:[[w['site'],int(w['month']),float(w['magnitude']),float(w['greatest']),
                          max(float(w[c]) for c in ('start','early','greatest','late','end'))]
                         for w in rows(name)]
                       for year,name in [(755,'epoch_sky'),(926,'handoff_samples')]},
                returns={sample:[[int(w[c]) for c in ('rule','eligible','repeated_core','repeated_exact')]
                                 for w in rows('catalog_returns') if w['sample']==sample]
                         for sample in ('all','early','central','late')},
                copan=[[int(w[c]) for c in ('days','allow147','at23','groups','dated','match_day1919')]
                       for w in rows('period_short_days')],
                lists={t:sorted(s) for t,s in forms().items()},
                targets={t:sorted(k for k in measures()[t] if lo<=k<=hi) for t in TARGETS},
                dates=[{k:w[k] for k in ('julian','name','month405','first_name')}
                       for w in rows('family_dates') if w['in_family']=='1'],
                madrid=[w['uxmal_gregorian'] for w in rows('bricker_dates')])


def build():
    html = (VIEW/'five.html').read_text(encoding='utf8')
    data = json.dumps(payload(), ensure_ascii=False, sort_keys=True, separators=(',',':'))
    assert '<' not in data
    for key,value in [('CSS',(VIEW/'five.css').read_text(encoding='utf8')),
                      ('JS',(VIEW/'five.js').read_text(encoding='utf8')),('DATA',data)]:
        mark = '{{'+key+'}}'
        assert html.count(mark)==1
        html = html.replace(mark,value.strip())
    path = ROOT/'five.html'
    path.write_text(html, encoding='utf8')
    print('Built',path.name,path.stat().st_size,'bytes')


if __name__ == '__main__':
    build()

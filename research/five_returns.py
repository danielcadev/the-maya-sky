"""Recurrence of the catalog counterexamples and the next block of 405 months."""
from collections import Counter
from five_catalog import PERIODS, joined, LEFT, RIGHT, FLANKS
from five_core import FIXED, ROOT, forms, issued, rows, save, scores, signature

SOURCES=ROOT/'data/catalog'
FIELDS='opportunities hits warnings missed unmatched hit_rate'


def run():
    z=joined('LE')
    by={k:(n,y,t,u) for k,n,y,t,u in z}
    stats,detail,shifts,exceptions = [],[],[],[]
    for tag,(lo,hi) in PERIODS.items():
        span={k for k,n,y,t,u in z if lo<=y<=hi}
        sky={k for k in span if by[k][2] in 'PT'}
        exact={int(w['origin_k']) for w in rows('catalog_origins')
               if w['sample']==tag and w['target']=='umbral'}
        eligible={a for a in exact if a+810<=max(span)}
        assert all(min(span)<=k and k+405<=max(span) for k in exact)
        rare={a for a in eligible if a+23 in sky}
        if tag=='all':
            for a in sorted(rare):
                for m in sorted((0,23,*FLANKS,*LEFT,*RIGHT)):
                    n,y,t,u=by[a+m]
                    start=y-(y-1)%100
                    url=next(w['url'] for w in rows('sources',SOURCES)
                             if w['kind']=='LE' and int(w['start'])==start)
                    exceptions.append((a,m,a+m,n,y,t,u,url))
        for rule in FIXED:
            g=int(rule)
            copies={a for a in eligible if a+g in exact}
            partial={a for a in eligible if all(a+g+m in sky for m in LEFT+RIGHT)}
            subsequent={a for a in eligible if a+g+23 in sky}
            shifts.append((tag,rule,len(eligible),len(rare),len(partial),len(copies),
                           len(subsequent),len(copies&subsequent),len(rare&copies&subsequent),
                           signature(copies),signature(rare&copies&subsequent)))
            for label,s in forms().items():
                future=issued(s,rule,'retain',0,406,810)
                hits=Counter()
                overall=set()
                alerts=set()
                for a in sorted(eligible):
                    opp={k for k in range(a+406,a+811) if k in sky}
                    pred={a+m for m in future}
                    overall|=opp
                    alerts|=pred
                    value=scores(pred,opp)
                    hits.update(dict(enumerate(value[:5])))
                    detail.append((tag,rule,label,a,int(a in rare),*value))
                stats.append((tag,rule,label,len(eligible),*(hits[j] for j in range(5)),
                              round(100*hits[1]/hits[2],6),*scores(alerts,overall)))
    save('catalog_returns','sample rule eligible original23 repeated_core repeated_exact '
         'future23 future_both both_with_original23 repeated_origins rare_repeated',shifts)
    save('catalog_scores','sample rule list origin_k at23 '+FIELDS,detail)
    save('catalog_transfer','sample rule list origins '+FIELDS+' '+
         ' '.join('union_'+w for w in FIELDS.split()),stats)
    save('catalog_exceptions','origin_k station k number year type umbral_magnitude source',exceptions)


if __name__=='__main__':
    run()
    print('Scored the following block at every eligible global lunar origin.')

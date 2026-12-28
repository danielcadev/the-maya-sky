"""Test the two 49-month residues from the dated 797–1048 constraints."""

from collections import defaultdict
from calendar_corrections import datasets
from independent_sky import rows,save,NORTH
from month_models import day_function
import restarts as r


def run():
    ref=r.LOOKUP['0931-06-18']
    fit=(-1655,0,1074,1450)
    # Control dates are the remaining pair endpoints, the other feasible issuer
    # and the two principal anchors. Treat these as dates only.
    extra=(-1743,-1338,-1250,405,1121,1878,2283)
    targets=datasets()['union']
    assert len(targets)==90
    other={k-ref:v for k,v in sorted(targets.items()) if k-ref not in fit}
    checks=defaultdict(list)
    for w in rows('sky'):
        z=int(w['k'])-ref
        if w['site'] in NORTH and z in fit+extra:
            checks[z].append(int(w['local_jdn']))
    j0=r.jdn(r.ECLIPSES[ref])
    selected={}
    for z in fit+extra:
        j=r.jdn(r.ECLIPSES[ref+z])
        assert checks[z]==[j]*72
        assert j==other.get(z,j)
        selected[z]=j
    dates=selected|other
    inputs=[]
    for z,j in sorted(dates.items()):
        inputs.append((ref+z,r.ECLIPSES[ref+z],z,j,j-j0,int(z in fit),int(z in extra),
                       int(z in other),len(checks[z]) if z in selected else ''))
    save('route_targets','k event_tt month local_jdn days fit extra other_sky checks',inputs)
    b_map={int(w['sequence']):int(w['b']) for w in rows('month_intercepts')}
    out=[]
    for row in rows('month_patterns'):
        m=int(row['months'])
        i=int(row['sequence'])
        f=day_function([30 if x=='L' else 29 for x in row['word']])
        err={z:f(z)+j0-j for z,j in dates.items()}
        stats=[]
        for group in (fit,extra,other):
            stats+=[sum(abs(err[z])<=tol for z in group) for tol in (0,1)]
        b=b_map[i] if m==49 else ''
        if m==49:
            assert all(f(z)==(1447*z+b)//49 for z in dates)
            assert (stats[0]==4)==(b in (6,7))
        out.append((m,i,int(row['same_as_floor']),b,*stats,*(err[z] for z in fit+extra),
                    ' '.join(str(z) for z in other if abs(err[z])>1)))
    save('route_residues','months sequence floor b_at_931 fit_exact fit_one extra_exact extra_one '
         'other_exact other_one e797 e931 e1018 e1048 e790 e823 e830 e964 e1022 e1083 e1116 '
         'other_outside_one',out)
    for m in (49,81,149):
        group=[w for w in out if w[0]==m]
        exact=[w for w in group if w[4]==4]
        near=[w for w in group if w[5]==4]
        print('Periods',m,'fit exact',len(exact),'extra exact',sum(w[6]==7 for w in exact),
              'fit near',len(near),'other events',len(other),'near',sum(w[9]==len(other) for w in near))


if __name__=='__main__':
    run()

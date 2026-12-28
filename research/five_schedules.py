"""The written template, a periodic warning stream, and a geometric opportunity are separate."""
from collections import Counter
from itertools import product
from five_core import (ADD, COL, DAY, FIG, FIXED, FULL, GRACE, GROUPS, ROOT, RULES, TAGS, YEARS,
                       actual_runs, cycle_runs, forecast, forms, issued, issuers, measures, origins,
                       r, rows, save, scores, signature, text, wraparound)

METRICS = 'opportunities hits warnings misses unmatched hits_per100'
PLACES = ('solar_north','solar_area25','solar_area50','solar_world','region','region25',
          'lunar_Copan','lunar_north','lunar_world')


def variants():
    result = forms()
    for label,s in forms().items():
        result[label+'_minus23'] = s-{23}
        result[label+'_plus23'] = s|{23}
        for m in sorted(ADD[label]):
            result[label+'_plus'+str(m)] = s|{m}
        result[label+'_complete'] = s|ADD[label]
    result['all69'] = FULL
    return {tag: s for tag,s in result.items()
            if not (tag=='base55_minus23' or tag in ('band5_plus23','band6_plus23','upper3_plus23'))}


def template():
    dates, counts = [], []
    for tag,s in forms().items():
        groups = cycle_runs(s,405)
        for i,g in enumerate(groups):
            start = g[0]
            end = wraparound(g[-1],405)
            prior = wraparound(groups[i-1][-1],405)
            after = groups[(i+1)%len(groups)][0]
            span = DAY[end] - DAY[start] + (11959 if end < start else 0)
            gap = (start-prior)%405
            ordered = [wraparound(q,405) for q in g]
            assert set(ordered)<=set(GROUPS[i])
            dates.append((tag,i+1,len(g),start,end,text(ordered),text(COL[m] for m in ordered),
                          prior,gap,(DAY[start]-DAY[prior])%11959,after,(after-end)%405,
                          g[-1]-g[0],span,int(g[-1]>405),int(23 in g)))
        for rule in RULES:
            period = sum(r.RULES[rule])
            for policy in GRACE:
                z = forecast(rule,s,policy)
                cc = cycle_runs(z,period)
                ch = Counter(map(len,cc))
                for n,g in enumerate(cc):
                    previous = cc[n-1][-1]
                    gap = (g[0]-previous)%period
                    new = (g[0]-6)%period
                    assert new not in z and (g[-1]+6)%period not in z
                    ids = ['+'.join(map(str,issuers(k,0,rule,policy,s))) for k in g]
                    counts.append((tag,rule,policy,period,len(z),len(cc),ch[5],g[0],g[-1],
                                   len(g),int(g[-1]>period),gap,text(g),text(ids)))
    save('groups','list group size first last months columns preceding gap_before days_before following '
         'gap_after span_months span_days crosses405 includes23',dates)
    save('streams','list rule retention period warnings runs fives first last_unwrapped '
         'length crosses_period gap_before months_unwrapped sources',counts)


def stream_comparison():
    table, extra, changes, detailed = [], [], [], []
    for tag, s in variants().items():
        for rule,policy in product(RULES,GRACE):
            if tag not in TAGS and (policy!='retain' or rule not in FIXED):
                continue
            ref = forms()[tag.split('_')[0]] if tag!='all69' else FIG
            for era in (r.MAIN,r.LATE):
                if era!=r.MAIN and (tag not in TAGS or policy!='retain'):
                    continue
                lo,hi = r.window(era)
                sample = {kind:{k for k in measures()[kind] if lo<=k<=hi}
                          for kind in PLACES if era==r.MAIN or kind.startswith('solar_')}
                for y in YEARS:
                    a = r.STARTS[y]
                    assert lo > a+405
                    times = issued(s,rule,policy,a,lo,hi)
                    steps = forecast(rule,s,policy)
                    prior = issued(ref,rule,policy,a,lo,hi)
                    new,lost = times-prior,prior-times
                    for kind,goal in sample.items():
                        key = era,y,rule,policy,tag,len(s),kind
                        table.append((*key,*scores(times,goal),len(new),len(lost),
                                      len(new&goal),len(lost&goal)))
                        if (era==r.MAIN and policy=='retain' and rule in FIXED
                                and kind=='solar_north' and tag not in (*TAGS,'all69')):
                            for direction, subset in [('new',new),('lost',lost)]:
                                for k in sorted(subset & goal):
                                    choices = s if direction=='new' else ref
                                    changes.append((y,rule,tag,direction,k,r.ECLIPSES[k],
                                                    signature(issuers(k,a,rule,policy,choices)),
                                                    int(k in sample['solar_area25'])))
                    if era!=r.MAIN or tag not in TAGS:
                        continue
                    no23 = forecast(rule,s-{23},policy)
                    plus = forecast(rule,s|{23},policy)
                    p = sum(r.RULES[rule])
                    diff = issued(s|{23},rule,policy,a,lo,hi)-issued(s-{23},rule,policy,a,lo,hi)
                    extra.append((tag,y,rule,policy,int(23 in s),p,len(steps),len(plus-no23),
                                  signature(plus-no23),len(diff),len(diff&sample['solar_north']),
                                  len(diff&sample['lunar_Copan']),len(diff&sample['solar_world'])))
                    if rule in FIXED and policy=='retain':
                        for k in sorted(sample['solar_north']):
                            detailed.append((y,rule,tag,k,r.ECLIPSES[k],int(k in times),
                                             signature(issuers(k,a,rule,policy,s)),
                                             int(k in sample['solar_area25'])))
    save('forecasts','period anchor rule retention list positions target '+METRICS+
         ' new_warnings lost_warnings new_hits lost_hits',table)
    save('marginal23','list anchor rule retention active23 period residues toggle_count '
         'toggle_residues changed_warnings hits_north hits_lunar_copan hits_world',extra)
    save('changed_hits','anchor rule list change k eclipse_tt issuers area25',changes)
    save('solar_dates','anchor rule list k eclipse_tt covered issuers area25',detailed)


def hole():
    """Blind track after 188 and before 211. No adjacent issue can reach those months."""
    audit,summary = [], []
    for rule in RULES:
        p = sum(r.RULES[rule])
        for start,step in origins(rule):
            assert start+189>start-223+405 and start+210<start+step
            for m in range(189,211):
                assert issuers(start+m,0,rule,'retain',FULL) == ([m] if m in FULL else [])
        for era in (r.MAIN,r.LATE):
            lo,hi = r.window(era)
            for y in YEARS:
                a = r.STARTS[y]
                offsets = {start+m:m for start,step in origins(rule) for m in range(189,211)}
                gaps = {k:offsets[(k-a)%p] for k in range(lo,hi+1) if (k-a)%p in offsets}
                assert all(not (issued(s,rule,'retain',a,lo,hi)&gaps.keys()) for s in
                           (forms()['band5'],forms()['band6']))
                for kind in ('solar_north','solar_area25','solar_world','region25','lunar_Copan'):
                    if era!=r.MAIN and not kind.startswith('solar_'):
                        continue
                    inside = measures()[kind] & gaps.keys()
                    counts = Counter(gaps[k] for k in inside)
                    summary.append((era,y,rule,kind,len(gaps),len(inside),
                                    *(counts[m] for m in (194,200,205,206)),
                                    sum(counts[m] for m in counts if m not in FULL|{205}),
                                    text(sorted(inside))))
                for k in sorted(measures()['solar_world']&gaps.keys()):
                    audit.append((era,y,rule,k,r.ECLIPSES[k],gaps[k],int(gaps[k] in FULL),
                                  int(k in measures()['solar_north']),int(k in measures()['solar_area25']),
                                  int(k in measures()['region25']) if era==r.MAIN else ''))
    save('hole','period anchor rule target months events at194 at200 at205 at206 other indices',summary)
    save('hole_solar','period anchor rule k eclipse_tt month listed north area25 region25',audit)


def compare_lunar():
    from copan_transfer import FIRST, LO, LAST
    forecasts, checks = [], []
    local = measures()['lunar_Copan']
    event = {int(w['k']):w['date_tt'] for w in rows('lunar',ROOT/'data/roles')}
    for a in (FIRST, FIRST+2500):
        for tag, s in variants().items():
            if tag=='all69' or tag.endswith('minus23') or 'plus' in tag:
                continue
            for model in FIXED:
                x = issued(s,model,'retain',a,LO,LAST)
                p = {k for k in local if LO<=k<=LAST}
                forecasts.append((event[a],a,tag,model,*scores(x,p)))
        for head in (76,211):
            g = [head+6*i for i in range(-1,6)]
            assert g[0] in (70,205)
            for m in g:
                k = a+m
                checks.append((event[a],head,m,k,event.get(k,''),int(k in measures()['lunar_world']),
                               int(k in local),int(k in measures()['lunar_north'])))
    save('lunar_early','start_tt origin list rule '+METRICS,forecasts)
    save('lunar_boundaries','start_tt head month k eclipse_tt umbral_world Copan north',checks)


def catalog():
    counts, cases = [], []
    samples = measures().copy()
    # The earlier figure join handles calendar-day differences in the authors' list.
    table = rows('figure2_audit',ROOT/'results/restarts')
    samples['figure2'] = {int(w['nearest_k']) for w in table if w['accepted']=='1'}
    periods = [('0301-1900',min(r.MONTHS),max(r.MONTHS)-1),
               ('1151-1500',*r.window(r.MAIN)), ('0356-1140',*r.window('0356-1140'))]
    samples['lunar_all'] = {int(w['k']) for w in rows('lunar',ROOT/'data/roles')}
    for kind,values in sorted(samples.items()):
        for period,lo,hi in periods:
            if kind.startswith('region') and period!=r.MAIN:
                continue
            if kind=='figure2':
                if period!='0356-1140':
                    continue
                lo,hi = min(values),max(values)
            active = {k for k in values if lo<=k<=hi}
            rr = list(actual_runs(active,lo,hi))
            lengths = Counter(map(len,rr))
            counts.append((kind,period,lo,hi,len(active),len(rr),max(lengths,default=0),
                           lengths[5],sum(max(0,len(g)-4) for g in rr),
                           *(lengths[i] for i in range(1,12))))
            if period=='0301-1900' or kind.startswith('region') or kind=='figure2':
                for g in rr:
                    if len(g)<5:
                        continue
                    cases.append((kind,g[0],g[-1],len(g),text(g),r.MONTHS[g[0]],r.MONTHS[g[-1]],
                                  int(g[0]-6 in samples['lunar_world' if kind.startswith('lunar_') else 'solar_world']),
                                  int(g[-1]+6 in samples['lunar_world' if kind.startswith('lunar_') else 'solar_world'])))
    save('sky_runs','sample period lo hi events complete_runs maximum exact5 windows5 '+
         ' '.join('len'+str(i) for i in range(1,12)),counts)
    save('sky_cases','sample first last size indices first_newmoon_ut last_newmoon_ut prior_world next_world',cases)


if __name__ == '__main__':
    template()
    stream_comparison()
    hole()
    compare_lunar()
    catalog()
    print('Periodic and chronological tests completed for fixed and mixed restarts.')

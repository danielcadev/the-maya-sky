"""Post-protocol checks on attribution, regional bounds, and adjacent lunar eclipses."""
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations
from math import asin, cos, degrees, radians, sin

from bessel_bounds import can_reach
from calendar_evidence import G
from phase_evidence import MIX, POLICIES, active, forecast
from prepare_restarts import jdn
from role_evidence import (BEFORE, AFTER, C, COL, DAY, DATA, FIG, FULL, LIMIT, OUT,
                           PRIMARY, SELECT, SIX, SLOTS, day_schedules, decode, r,
                           save, sky, solar, targets, text)
from role_models import (FIXED, MODELS, PRIORITY, MILESTONES, alerts, columns, expand,
                         pack, unpack, window)


def collisions():
    records, summary = [], []
    for model in ('223', '358', '405', 'M1'):
        for policy in POLICIES:
            unit = {m: pack(forecast(model, {m}, policy), 0) for m in SLOTS}
            totals = expand(unit)
            vals = Counter(totals)
            summary.append((model, policy, len(vals), max(vals.values()),
                            sum(n == 1 for n in vals.values()),
                            sum(totals[i] == totals[i ^ 2] for i in range(LIMIT) if not i & 2)))
            for x, y in combinations(C, 2):
                common = unit[x] & unit[y]
                if not common:
                    continue
                records.append((model, policy, x, y, unit[x].bit_count(), unit[y].bit_count(),
                                common.bit_count(), int(unit[x] == unit[y]), text(unpack(common, 0))))
    save('aliases', 'model lifetime a b count_a count_b shared same shared_residues', records)
    save('distinct', 'model lifetime distinct_schedules largest_class singleton_classes '
         'redundant_add23_of8192', summary)
    clocks = day_schedules()
    clocks['guthe_edited'] = {m: int(w['upper_edited'])*100000 for m,w in zip(SLOTS,G)}
    triples = [(step, m, step+m) for step in (223, 358) for m in C if step+m in C]
    timing = []
    for step, m, later in triples:
        for label, d in clocks.items():
            a, b, c = d[step], d[m], d[later]
            timing.append((step, m, later, label, a/100000, b/100000, c/100000,
                           (a+b-c)/100000, int(a+b == c)))
    save('day_aliases', 'step new_month older_month clock step_days new_days old_days '
         'new_minus_old same_day', timing)
    changes, split = [], []
    for model in MODELS:
        for policy in POLICIES:
            for m in (246, 381):
                u, v = [forecast(model, FIG | {x}, policy) for x in (23, m)]
                n = sum(r.RULES[model])
                changes.append((model, policy, m, n, len(u ^ v), text(sorted(u-v)), text(sorted(v-u))))
                if policy != 'retain':
                    continue
                for y, a in r.STARTS.items():
                    for k in sorted(solar()[PRIMARY]):
                        if not (356 <= int(r.MONTHS[k][:4]) <= 1500 and (k-a)%n in (u^v)):
                            continue
                        split.append((model, y, m, k, r.ECLIPSES[k], (k-a)%n,
                                      23 if (k-a)%n in u else m, int(k in solar()['area25']),
                                      int(k in solar()['north_all18'])))
    save('distinguish23', 'model lifetime other period_length different only_23 only_other', changes)
    save('contrast_dates', 'model anchor other k eclipse_tt residue only_month area25 all_settings', split)


@lru_cache(maxsize=None)
def possible(k, limit):
    if k not in r.ECLIPSES:
        return ('no_global', 0, '', '', '', '', '')
    return can_reach(k, 'rectangle', limit)


def regional():
    """One astronomical observation can be assigned to several table positions."""
    issues = defaultdict(list)
    labels = defaultdict(set)
    for y, a in r.STARTS.items():
        for b in range(3):
            for m in C:
                k = a+b*405+m
                issues[k].append(f'{y}+{b}x405+{m}')
                labels[k].add('initial_three')
    for w in sky.rows('issues', OUT):
        if w['period'] != r.MAIN or int(w['anchor']) not in PRIORITY or w['model'] not in FIXED:
            continue
        k = int(w['k'])
        issues[k].append(f"{w['anchor']}/{w['model']}/{w['month']}")
        labels[k].add('main')
    for y in PRIORITY:
        for j in FIXED:
            for k in unpack(columns(r.MAIN, y, 'retain', j)[376], window(r.MAIN)[0]):
                labels[k].add('comparison376')
                issues[k].append(f'{y}/{j}/376')
    lo, hi = window('0356-1500')
    for y in PRIORITY:
        for model in MIX:
            f, g = [forecast(model, FIG | {m}, 'retain') for m in (23,381)]
            for k in range(lo, hi+1):
                if (k-r.STARTS[y]) % 1655 in (f ^ g):
                    labels[k].add('mixed23_381')
                    m = 23 if (k-r.STARTS[y]) % 1655 in f else 381
                    issues[k].append(f'{y}/{model}/{m}')
    bounds, peaks = [], []
    detail = defaultdict(list)
    for w in sky.rows('sky'):
        if w['site'] in sky.NORTH:
            detail[int(w['k'])].append(w)
    for k in sorted(labels):
        peak = max([float(w['area']) for w in detail[k] if w['curve']=='S5' and w['horizon']=='3'] or [0])
        cases = [possible(k, h) for h in (0., .25, .50)]
        bounds.append((k, r.MONTHS[k], r.ECLIPSES.get(k, ''), text(sorted(labels[k])),
                       text(sorted(set(issues[k]))), peak, int(k in solar()['north_all18']),
                       int(k in solar()['north_any18']), *(s[0] for s in cases)))
        for h, res in zip((0., .25, .50), cases):
            if res[0] != 'no_global':
                peaks.append((k, h, *res))
    save('regional', 'k new_moon_ut eclipse_tt groups assignments peak_north all_settings '
         'any_setting rectangle rectangle25 rectangle50', bounds)
    save('regional_bounds', 'k threshold status boxes tt_offset effective_delta latitude area altitude', peaks)


def support_ceiling():
    """Events outside every written position cannot be supplied by relabeling a subset."""
    rows, detail = [], []
    for era in (r.MAIN, r.LATE):
        for y in r.STARTS:
            for goal in (PRIMARY, 'area25', 'area50', 'world'):
                sample = targets(era)[goal]
                lo, hi = window(era)
                for j in FIXED:
                    cols = columns(era, y, 'retain', j)
                    low = sample & set(unpack(alerts(cols, FIG), lo))
                    high = sample & set(unpack(alerts(cols, FULL), lo))
                    missing = Counter((k-r.STARTS[y]-1) % int(j)+1 for k in sample - high)
                    rows.append((era, y, j, goal, len(sample), len(low), len(high),
                                 len(sample-high), len(missing), text(sorted(missing))))
                    if goal == PRIMARY:
                        for k in sorted(sample - high):
                            detail.append((era, y, j, k, r.ECLIPSES[k],
                                           text(m for m,_ in active(k,r.STARTS[y],j))))
    save('ceilings', 'period anchor model target events min55 max69 outside '
         'unique_outside_residues residues', rows)
    save('outside', 'period anchor model k eclipse_tt positions', detail)


def altitude(w, loc):
    phi, lam = map(radians, loc)
    dec, lon = map(radians, (int(w['zenith_lat']), int(w['zenith_lon'])))
    return degrees(asin(sin(phi)*sin(dec)+cos(phi)*cos(dec)*cos(lam-lon)))


def lunar_neighbors():
    """Follow-up motivated by Meinshausen, read before comparing group rates."""
    moons = {int(w['k']): w for w in sky.rows('lunar', DATA)}
    cases, summary = [], []
    flags = defaultdict(set)
    sol = solar()
    for k in sorted(sol[PRIMARY]):
        date = r.ECLIPSES[k]
        for i in (k-1, k):
            if i not in moons:
                continue
            w = moons[i]
            days = jdn(w['date_tt']) - jdn(date)
            assert 12 <= abs(days) <= 17
            direction = 'before' if i < k else 'after'
            is_umbra = w['type'][0] in 'PT'
            heights = {s: altitude(w, loc) for s,loc in sky.NORTH.items() if k in sol[s]}
            h = max(heights.values())
            common = [s for s, v in heights.items() if v >= 3]
            flags['any_global'].add(k)
            if h >= 3:
                flags['any_local'].add(k)
            if is_umbra:
                flags['umbral_global'].add(k)
                if h >= 3:
                    flags['umbral_local'].add(k)
                    flags[direction].add(k)
                if h >= 8:
                    flags['higher'].add(k)
                if h >= 3 and abs(days) == 15:
                    flags['exact15'].add(k)
            cases.append((k, date, i, w['date_tt'], days, w['type'], w['umbral_magnitude'],
                          direction, text(common), round(h, 4), int(is_umbra and h >= 3)))
    save('lunar_neighbors', 'k solar_tt lunar_k lunar_tt signed_calendar_days type umbral_magnitude '
         'side common_sites highest_geocentric_deg local_umbral', cases)
    fields = ['any_global', 'umbral_global', 'any_local', 'umbral_local', 'higher', 'before', 'after', 'exact15']
    groups = {'all': FULL, 'before_picture': BEFORE, 'before_short_picture': BEFORE - {405},
              'after_picture': AFTER, 'remaining': FULL-(BEFORE|AFTER), 'fig1': FIG,
              'connecting': set(C), 'linked6': SIX, 'other8': set(C)-SIX, 'm23': {23}}
    for era in ('0301-1150', r.MAIN, r.LATE):
        base = targets(era)[PRIMARY]
        for kind in (PRIMARY, 'area25'):
            eligible = base & sol[kind]
            summary.append((era, kind, 'catalog', 'all', 'all', len(eligible),
                            *(len(eligible & flags[f]) for f in fields)))
        if era != '0301-1150':
            for y in PRIORITY:
                for model in FIXED:
                    cols = columns(era, y, 'retain', model)
                    for name, positions in groups.items():
                        sub = base & set(unpack(alerts(cols, positions), window(era)[0]))
                        summary.append((era, PRIMARY, y, model, name, len(sub),
                                        *(len(sub & flags[f]) for f in fields)))
    save('lunar_control', 'period target anchor model group eligible ' + ' '.join(fields), summary)


def sweep():
    """For each global event, is a coverage threshold possible anywhere in the rectangle?"""
    era = r.MAIN
    world = targets(era)['world']
    lo, hi = window(era)
    log, records, unresolved = [], [], []
    settings = (0., .21, .25, .50)
    for limit in settings:
        ok, unknown = set(), set()
        for k in sorted(world):
            result = possible(k, limit)
            if result[0] == 'yes':
                ok.add(k)
            if result[0] == 'unresolved':
                unknown.add(k)
            log.append((k, r.ECLIPSES[k], limit, *result))
        if unknown:
            unresolved.append((limit, len(unknown)))
        for y in r.STARTS:
            for model in MODELS:
                cols = columns(era, y, 'retain', model)
                for tag in SELECT:
                    bits = alerts(cols, SELECT[tag])
                    issued = set(unpack(bits, lo))
                    records.append((y, model, tag, limit, len(ok), len(unknown), len(issued),
                                    len(ok & issued), len(ok - issued), len(unknown - issued),
                                    text(sorted(ok-issued)) if tag in ('base55', 'all69', 'swap23') else ''))
    save('sweep_events', 'k eclipse_tt threshold status boxes tt_offset '
         'effective_delta latitude area altitude', log)
    save('sweep', 'anchor model selection threshold possible unresolved alerts hits '
         'missed unknown_misses missing_k_for_reference', records)
    print('Scanned', len(world), 'worldwide eclipses. Unresolved counts:', unresolved)


def run():
    collisions()
    regional()
    support_ceiling()
    lunar_neighbors()
    sweep()


if __name__ == '__main__':
    run()

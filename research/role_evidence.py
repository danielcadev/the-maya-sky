"""Evidence for the role of each possible warning, independent of restart scores."""
import csv
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations
from math import cos, radians, sin

import pilot as p
import restarts as r
import independent_sky as sky
from calendar_evidence import FIG, FULL, G, SLOTS, NAMES, ordinal, sign_name, read_raw
from phase_evidence import PRINTED, text
from prepare_restarts import jdn

DATA = p.DATA / 'roles'
OUT = p.OUT / 'roles'
C = tuple(sorted(FULL - FIG))
INDEX = {m: 1 << i for i, m in enumerate(C)}
LIMIT = 1 << len(C)
COL = {m: i for i, m in enumerate(SLOTS, 1)}
DAY = {m: v[1] for m, v in r.STATIONS.items()}
PIC = {int(w['after_column']): int(w['picture']) for w in sky.rows('pictures', DATA)}
BEFORE = {SLOTS[c-1] for c in PIC}
AFTER = {SLOTS[c] for c in PIC if c < 69}
LINKED = {m for m in FULL if {m-88, m+88} & (FULL | {0})}
SIX = LINKED - FIG
FIRST = {158, 293, 381}
SECOND = {23, 111, 158, 246, 293, 381}
assert len(C) == 14 and SIX == SECOND
SELECT = {
    'base55': FIG, 'all69': FULL, 'plus_linked6': FIG | SIX, 'plus_other8': FULL - SIX,
    'plus_before': FIG | BEFORE, 'plus_after': FIG | AFTER,
    'plus_first3': FIG | FIRST, 'swap23': (FIG - {376}) | {23},
    'triple23': (FIG - {59, 194, 329}) | {23, 158, 293},
    'triple111': (FIG - {12, 147, 282}) | {111, 246, 381},
    'triple_both': (FIG - {12, 59, 147, 194, 282, 329}) | SIX,
    'band5': (FIG - {106, 194, 241, 329, 376}) | (SIX - {111}),
    'band6': (FIG - {59, 106, 194, 241, 329, 376}) | SIX,
    **{f'open111_{drop}': (FIG - {drop}) | {111} for drop in (147,340,376)},
    'listed52': set.union(*map(set, PRINTED)), 'linear60': LINKED,
    **{f'plus{m}': FIG | {m} for m in C}
}
PERIODS = ('0301-1150', r.MAIN, r.LATE)
PRIMARY = 'north'
MONTH, NODE = 2953059, 17330906  # in 10^-5 day
SCALE = 100000
BOUND = 1177500


def save(name, header, records):
    with (OUT / (name + '.csv')).open('w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(header.split())
        for record in records:
            assert len(record) == len(header.split()), (name, record, header)
            w.writerow(record)


def bitmask(luns):
    return sum(INDEX.get(m, 0) for m in luns)


def decode(mask):
    return {m for m in C if mask & INDEX[m]}


def radix(s):
    if s == '?':
        return None
    return sum(a * int(b) for a, b in zip((1, 20, 360, 7200), reversed(s.split('.'))))


def raw(w, key='upper_raw'):
    return int(w[key]) if w[key].isdigit() else None


def register():
    trans = {int(w['column']): w for w in sky.rows('registers', DATA)}
    assert set(trans) == {COL[m] for m in C}
    table = []
    for i, (w, m) in enumerate(zip(G, SLOTS), 1):
        check = trans.get(i, {})
        if check:
            assert radix(check['upper']) == raw(w)
            assert radix(check['lower']) == raw(w, 'lower_raw')
        prior = raw(G[i-2]) if i > 1 else 0
        after = raw(G[i]) if i < 69 else None
        inc = raw(w, 'lower_raw')
        following = raw(G[i], 'lower_raw') if i < 69 else None
        from_left = prior + inc if prior is not None and inc else ''
        from_right = after - following if after and following else ''
        c, sign = read_raw(w)
        origin = ordinal(c, NAMES[sign]) if c and sign is not None else None
        predicted = sign_name(ordinal(11, 'Manik') + DAY[m])
        raw_name = f"{w['coefficient_raw']} {w['sign_raw']}"
        check_name = sign_name(origin) if origin is not None else ''
        tr = [sign_name(origin + j) for j in range(3)] if origin is not None else ['']*3
        page = w['page']
        lead = i - max([0] + [x for x in PIC if x < i])
        tail = min(x for x in PIC if x >= i) - i
        table.append((i, page, int(page[:2])+3, int(page[:2])-45, m, r.STATIONS[m][2],
                      check.get('upper', ''), check.get('lower', ''), w['upper_raw'], w['lower_raw'],
                      from_left, from_right, raw_name, *tr, predicted,
                      int(predicted == check_name) if check_name else '', w['upper_edited'], DAY[m],
                      m - (SLOTS[i-2] if i > 1 else 0), PIC.get(i, ''), PIC.get(i-1, ''), lead, tail,
                      text(sorted({m-88, m+88} & (FULL | {0}))), check.get('where_to_look', ''),
                      check.get('reading_note', '')))
    save('register', 'column page slub_image plate_pdf_page month fig1_class plate_upper plate_lower '
         'guthe_raw_upper guthe_raw_lower from_previous from_following raw_first inferred_first '
         'inferred_middle inferred_third fig1_first name_matches guthe_edited fig1_days gap '
         'before_picture after_picture place_in_group steps_to_picture linear88 location comment', table)
    assert table[3][10:13] == (679, 679, '1 Cimi')
    assert table[3][16] == '1 Cimi'
    checks = []
    for shift in range(69):
        assigned = {SLOTS[(COL[m]-1+shift) % 69] for m in C}
        checks.append((shift, len(assigned & BEFORE), len(assigned & AFTER),
                       len(assigned & (BEFORE | AFTER)), len(assigned & LINKED),
                       len(assigned & (BEFORE - {405}))))
    save('layout_rotations', 'shift_columns before after either linear88 before_short', checks)


def wrap(n):
    return (n - 1) % 405 + 1


def families(months):
    """Maximal +88 paths on the 405-cycle, followed by the stated length test."""
    paths = []
    for start in sorted(months):
        if wrap(start - 88) in months:
            continue
        seq = []
        m = start
        while m in months:
            seq.append(m)
            m = wrap(m + 88)
        paths.append(tuple(seq))
    assert len(months) == sum(map(len, paths)) and set().union(*paths) == months
    windows = {n: [seq[i:i+n] for seq in paths for i in range(len(seq)-n+1)] for n in (18, 19)}
    allowed = []
    for x in windows[19]:
        for y, z in combinations(windows[18], 2):
            combined = set(x + y + z)
            if len(combined) == 55:
                allowed.append((x, y, z, combined))
    return sorted(paths, key=lambda s: (-len(s), s[0])), allowed


# The third window drops the first two terms of the maximal 21-position path.
SELECT['shift_two'] = (FIG - {376, 59}) | {23, 111}


def structure():
    table, links, paths, solutions = [], [], [], []
    alts = {'fig1': SLOTS, 'lower_only': tuple(int(x['optimal_months'])
            for x in sky.rows('admissible_columns') if x['evidence'] == 'lower')}
    for shift in range(1, 8):
        moves = {m for j, m in enumerate((17, 152, 287)) if shift & (1 << j)}
        alts['delay_'+'_'.join(map(str, sorted(moves)))] = tuple(m+(m in moves) for m in SLOTS)
    for case, seq in alts.items():
        full = set(seq)
        assert len(full) == 69 and max(full) == 405
        col = {m: i for i, m in enumerate(seq, 1)}
        maxpaths, completions = families(full)
        linear = [(m, m+88) for m in sorted(full | {0}) if m+88 in full]
        cyc = [(m, wrap(m+88)) for m in sorted(full) if wrap(m+88) in full]
        touched = set().union(*linear) - {0}
        cyc_touched = set().union(*cyc)
        for i, chain in enumerate(maxpaths, 1):
            paths.append((case, i, len(chain), text(chain), text(col[m] for m in chain),
                          text(m for m in chain if SLOTS[col[m]-1] in C)))
        for kind, pairs in (('linear', linear), ('cyclic', cyc)):
            for a, b in pairs:
                c1, c2 = col.get(a, 0), col[b]
                days = (DAY[b] - DAY.get(a, 0) + 11959 * (b < a)) if case == 'fig1' else ''
                links.append((case, kind, c1, c2, a, b, int(b < a), days))
        favoured = {i for i, m in enumerate(seq, 1) if m in touched}
        table.append((case, len(linear), len(touched), len(favoured & set(map(COL.get, C))),
                      len(cyc), len(cyc_touched), len(maxpaths[0]), len(completions),
                      text(m for m in C if COL[m] in favoured)))
        for x, y, z, reading in completions:
            fixed = {SLOTS[col[m]-1] for m in reading}
            solutions.append((case, text(x), text(y), text(z), text(sorted(fixed-FIG)),
                              text(sorted(FIG-fixed)), int(SELECT['listed52'] <= fixed),
                              text(sorted(reading))))
        if case == 'fig1':
            assert {frozenset(row[-1]) for row in completions} == {
                frozenset(SELECT[tag]) for tag in ('base55', 'swap23', 'shift_two')}
            assert len(touched) == 60 and touched == LINKED
    save('family_summary', 'reading linear_links linear_members linked_C cyclic_links cyclic_members '
         'max_run solutions fig1_C_at_linked_columns', table)
    save('chains', 'reading chain length months columns months_at_C_columns', paths)
    save('completions', 'reading chain19 chain18a chain18b add_at_fig1 drop_at_fig1 '
         'contains_listed52 selected_months', solutions)
    save('links', 'reading boundary col_a col_b month_a month_b wrap fig1_interval', links)
    # Reconcile two published tables independently of the membership labels.
    trans, earlier = set(), set()
    for w in sky.rows('iw_linear', DATA):
        a, b = [list(map(int, w[k].split())) for k in ('columns_2025', 'days_2024')]
        trans.update(zip(a, a[1:]))
        earlier.update(zip(b, b[1:]))
    indices = {COL.get(m, 0): d for m, d in DAY.items()} | {0: 0}
    assert trans == {(COL.get(m, 0), COL[m+88]) for m in FULL | {0} if m+88 in FULL}
    assert earlier == {(indices[a], indices[b]) for a, b in trans} - {(8829, 11428)}
    save('parallel_tables', 'col_a col_b day_a day_b difference in_2024 in_2025',
         ((a, b, indices[a], indices[b], indices[b]-indices[a],
           int((indices[a], indices[b]) in earlier), 1) for a, b in sorted(trans)))


@lru_cache(maxsize=1)
def solar():
    """Return whole-lunation targets and site-specific sets. No peaks are added."""
    flags = defaultdict(set)
    sites = {s: set() for s in sky.NORTH}
    robust = {(v, h): set() for v in sky.SCENARIOS for h in sky.HORIZONS}
    for w in sky.rows('sky'):
        if w['site'] not in sky.NORTH or w['overlap'] != '1':
            continue
        k, v, h = int(w['k']), w['curve'], int(w['horizon'])
        robust[v,h].add(k)
        if v == 'S5' and h == 3:
            sites[w['site']].add(k)
            for name in ('area25', 'area50'):
                if w[name] == '1':
                    flags[name].add(k)
    flags[PRIMARY] = set().union(*sites.values())
    flags['north_all18'] = set.intersection(*robust.values())
    flags['north_any18'] = set.union(*robust.values())
    for (v,h), ks in robust.items():
        if (v,h) != ('S5', 3):
            flags[f'{v}_h{h}'] = ks
    assert flags[PRIMARY] == robust['S5', 3]
    flags['world'] = set(r.ECLIPSES)
    for w in sky.rows('local_sky', r.OUT):
        if w['curve'] != 'NASA' or w['horizon'] != '3' or int(w['date'][:4]) <= 1500:
            continue
        k = int(w['k'])
        sites[w['site']].add(k)
        flags[PRIMARY].add(k)
        for name, threshold in [('area25', .25), ('area50', .50)]:
            if float(w['area']) >= threshold:
                flags[name].add(k)
    flags.update(sites)
    return dict(flags)


@lru_cache(maxsize=None)
def targets(era):
    lo, hi = r.window(era)
    return {key: {k for k in ks if lo <= k <= hi} for key, ks in solar().items()
            if era != r.LATE or key in ('world', PRIMARY, 'area25', 'area50', *sky.NORTH)}


def is_high(w, coords, threshold):
    # Geocentric altitude proxy at greatest lunar eclipse, with rounded subpoint.
    lat, lon = coords
    declination, zenith = int(w['zenith_lat']), int(w['zenith_lon'])
    dot = (sin(radians(lat))*sin(radians(declination))
           + cos(radians(lat))*cos(radians(declination))*cos(radians(lon-zenith)))
    return dot >= sin(radians(threshold))


def lag_table():
    # Full moons are compared to full moons. Use the same k window for both samples.
    lunar = sky.rows('lunar', DATA)
    events = {int(w['k']): w for w in lunar}
    assert len(events) == len(lunar) == 3880
    assert all(12 <= jdn(w['date_tt']) - jdn(r.MONTHS[k]) <= 17 for k, w in events.items())
    # Pair eligibility is determined by the first member's k, never by the outcome.
    scenarios = {}
    for field in ('world', PRIMARY, 'area25', 'area50'):
        scenarios['solar', field] = [solar()[field]]
    scenarios['solar', 'same_point'] = [solar()[s] for s in sky.NORTH]
    for kind in ('lunar_umbral', 'lunar_all'):
        allowed = {k for k, w in events.items() if kind == 'lunar_all' or w['type'][0] in 'PT'}
        scenarios[kind, 'world'] = [allowed]
        for h in (3, 8):
            pts = [{k for k in allowed if is_high(events[k], loc, h)} for loc in sky.NORTH.values()]
            scenarios[kind, f'north_h{h}'] = [set.union(*pts)]
            if h == 3:
                scenarios[kind, 'same_point'] = pts
    records, examples = [], []
    for era in PERIODS:
        lo, hi = r.window(era)
        for (family, test), sets in scenarios.items():
            sample = [{k for k in ks if lo <= k <= hi} for ks in sets]
            any_site = set.union(*sample)
            for m in range(1, 406):
                eligible = sum(k <= hi-m for k in any_site)
                matched = {k for ks in sample for k in ks if k+m in ks}
                records.append((era, family, test, m, COL.get(m, ''), 'C' if m in C else
                                'I' if m in FIG else '-', eligible, len(matched)))
                if m in C and test in (PRIMARY, 'north_h3', 'same_point'):
                    def label(k):
                        return r.ECLIPSES[k] if family == 'solar' else events[k]['date_tt']
                    for k in sorted(matched):
                        common = text(name for name, ks in zip(sky.NORTH, sample)
                                      if k in ks and k+m in ks) if test == 'same_point' else ''
                        examples.append((era, family, test, m, k, label(k), k+m, label(k+m), common))
    save('lag_counts', 'period family screen lag column fig1 eligible pairs', records)
    save('lag_examples', 'period family screen lag k_a date_a_tt k_b date_b_tt common_points', examples)


def day_schedules():
    tab7 = {}
    for row in sky.rows('figure7', DATA):
        first = int(row['first_column'])
        assert first == len(tab7)+1
        tab7.update(zip(SLOTS[first-1:], map(int, row['days_printed'].split())))
    assert len(tab7) == 69
    step = {m: d+int(d >= 7796) for m,d in DAY.items()}
    return {'figure7': {m: d*SCALE for m,d in tab7.items()},
            'step7797': {m: d*SCALE for m,d in step.items()},
            'figure1': {m: d*SCALE for m,d in DAY.items()},
            'mean': {m: m*MONTH for m in FULL}}


def successors():
    detail, summary, actual, audit = [], [], [], []
    models = day_schedules()
    for c, m in enumerate(SLOTS, 1):
        previous = SLOTS[c-2] if c > 1 else 0
        d, h = models['figure7'][m]//SCALE, models['step7797'][m]//SCALE
        audit.append((c, m, DAY[m], d, d-models['figure7'].get(previous, 0)//SCALE, h, d-h))
    for node in (NODE, 17331000):
        for model, days in models.items():
            for n in range(3):
                predicted = set()
                for c, m in enumerate(SLOTS, 1):
                    offset = days[m] + n*days[405] - (c+69*n)*node
                    if abs(offset) <= BOUND:
                        predicted.add(m)
                    detail.append((node/SCALE, model, n, c, m, days[m]/SCALE, offset/SCALE,
                                   int(m in predicted), int(m in FIG)))
                summary.append((node/SCALE, model, n, len(predicted), text(sorted(predicted-FIG)),
                                text(sorted(FIG-predicted))))
    ts = solar()
    for y, a in r.STARTS.items():
        for n in range(3):
            for m in sorted(C + (70, 205, 334, 59, 106, 241, 329, 376)):
                k = a+405*n+m
                actual.append((y, n, COL.get(m, ''), m, k, r.MONTHS[k], r.ECLIPSES.get(k, ''),
                               *(int(k in ts[t]) for t in (PRIMARY, 'area25', 'area50',
                                                           'north_all18', 'north_any18')),
                               text(s for s in sky.NORTH if k in ts[s])))
    save('figure7_check', 'column month fig1 fig7 fig7_increment one_extra_day fig7_minus_step', audit)
    save('nodes', 'node_spacing clock repetition column month table_day signed_days inside fig1_I', detail)
    save('node_summary', 'node_spacing clock repetition inside promoted_C dropped_I', summary)
    save('successor_sky', 'anchor repetition column month k new_moon_ut eclipse_tt north area25 '
         'area50 all_settings any_setting sites', actual)


def same_site():
    """Additional screen for pair strength and civil-date distances."""
    peaks = defaultdict(dict)
    for name, path in [('sky', sky.OUT), ('local_sky', r.OUT)]:
        for w in sky.rows(name, path):
            s, k = w['site'], int(w['k'])
            if s not in sky.NORTH or w['horizon'] != '3':
                continue
            if name == 'sky' and (w['curve'] != 'S5' or w['overlap'] != '1'):
                continue
            if name == 'local_sky' and (w['curve'] != 'NASA' or w['date'][:4] <= '1500'):
                continue
            peaks[s][k] = (float(w['area']), int(w['local_jdn']))
    records = []
    for m in C:
        for k in sorted(solar()[PRIMARY]):
            for s, results in peaks.items():
                if k not in results or k+m not in results:
                    continue
                x, d = results[k]
                y, e = results[k+m]
                period = next((era for era in PERIODS if era[:4] <= r.MONTHS[k][:4]
                               and r.MONTHS[k+m][:4] <= era[-4:]), 'cross_boundary')
                records.append((m, period, k, r.ECLIPSES[k], k+m, r.ECLIPSES[k+m], s, x, y,
                                min(x,y), e-d, DAY[m], e-d-DAY[m]))
    save('solar_pairs', 'month period k_a tt_a k_b tt_b site area_a area_b weaker '
         'local_difference fig1_days error', records)


def run():
    OUT.mkdir(parents=True, exist_ok=True)
    register()
    structure()
    successors()
    lag_table()
    same_site()
    print('Station evidence, three 88-month completions, four clocks and paired eclipse lags checked.')


if __name__ == '__main__':
    run()

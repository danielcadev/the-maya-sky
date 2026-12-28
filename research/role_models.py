"""Periodic restarts scored with paired station choices. One bit per lunation."""
from collections import Counter, defaultdict
from fractions import Fraction
from functools import lru_cache
from itertools import accumulate, combinations

from phase_evidence import GRACE, POLICIES, K1048, active, forecast
from role_evidence import (C, INDEX, LIMIT, FIG, FULL, DAY, SLOTS, COL, SIX, SELECT, NODE,
                           MONTH, OUT, PRIMARY, bitmask, decode, targets, save, text, r, sky)

FIXED = ('223', '358', '405')
MODELS = FIXED + tuple(r.MIX)
PRIORITY = (1083, 1116)
MILESTONES = (K1048, r.LOOKUP['1194-04-22'])
SELECTED = ('base55', 'all69', 'plus23', 'swap23', 'shift_two', 'plus_linked6',
            'plus_other8', 'triple23', 'triple111', 'triple_both')
MAIN_TAGS = (PRIMARY, 'world', 'area25', 'area50')
PAIRS = (('358', '405'), ('358', '223'), ('223', '405'))


@lru_cache(maxsize=None)
def window(period):
    return r.window(period)


def join(bits):
    result = 0
    for item in bits:
        result |= item
    return result


def pack(months, lo):
    return join(1 << (k-lo) for k in months)


def unpack(bits, lo):
    while bits:
        low = bits & -bits
        yield lo + low.bit_length() - 1
        bits ^= low


@lru_cache(maxsize=None)
def packed_targets(period):
    return {name: pack(ks, window(period)[0]) for name, ks in targets(period).items()}


@lru_cache(maxsize=256)
def columns(period, year, policy, model):
    """Return the issuer times grouped by station, including any surviving old table."""
    lo, hi = window(period)
    a = r.STARTS[year]
    steps = r.RULES[model]
    n = sum(steps)
    values = dict.fromkeys(SLOTS, 0)
    for b in range((lo-a-405)//n, (hi-a)//n+1):
        origin = a + b*n
        for gap in steps:
            last = min(405, gap + GRACE[policy], hi-origin)
            for m in SLOTS:
                if m > last:
                    break
                if origin + m >= lo:
                    values[m] |= 1 << (origin + m - lo)
            origin += gap
    return values


def alerts(cols, selection):
    return join(cols[m] for m in selection)


def score(bits, goals):
    hits = (bits & goals).bit_count()
    n = bits.bit_count()
    return (goals.bit_count(), n, hits, goals.bit_count()-hits, n-hits,
            round(100*hits/n, 5) if n else '')


def expand(cols):
    masks = [alerts(cols, FIG)] * LIMIT
    parts = {INDEX[m]: cols[m] for m in C}
    for mask in range(1, LIMIT):
        low = mask & -mask
        masks[mask] = masks[mask-low] | parts[low]
    return masks


def period_detail():
    records, gains, events = [], [], []
    for period in (r.MAIN, r.LATE):
        labels = packed_targets(period)
        lo, hi = window(period)
        for year in r.STARTS:
            for policy in POLICIES:
                for model in MODELS:
                    cols = columns(period, year, policy, model)
                    ref = alerts(cols, FIG)
                    for tag, selection in SELECT.items():
                        bits = alerts(cols, selection)
                        key = (period, year, policy, model, tag)
                        for kind, goal in labels.items():
                            if kind not in MAIN_TAGS and (year not in PRIORITY or policy != 'retain'
                                                         or tag not in SELECTED):
                                continue
                            records.append((*key, kind, *score(bits, goal)))
                        if policy != 'retain':
                            continue
                        added, dropped = bits & ~ref, ref & ~bits
                        gains.append((*key, added.bit_count(), dropped.bit_count(),
                                      *((added & labels[k]).bit_count() for k in MAIN_TAGS),
                                      (dropped & labels[PRIMARY]).bit_count()))
                    if policy == 'retain':
                        for m in C:
                            for k in unpack(cols[m], lo):
                                bit = 1 << (k-lo)
                                events.append((period, year, model, m, k-m, k, r.MONTHS[k],
                                               r.ECLIPSES.get(k, ''), int(bool(ref & bit)),
                                               *(int(bool(labels[f] & bit)) for f in (PRIMARY, 'area25', 'area50'))))
    base = 'period anchor lifetime model selection '
    save('scores', base+'target events alerts hits missed unmatched hits_per_100', records)
    save('changes', base+'added removed new_hits new_global new_area25 new_area50 lost_hits', gains)
    save('issues', 'period anchor model month origin_k k new_moon_ut eclipse_tt already_in_55 '
         'north area25 area50', events)


def compare_list(u, v, take):
    """u and v map each mask to (hits, warnings). A positive sign favors u."""
    win = tie = lose = high = equal = low = both = 0
    d_hits, d_cost, d_rate = [], [], []
    for i in take:
        a, b = u[i]
        c, d = v[i]
        g, cross = a-c, a*d-b*c
        win += g > 0
        tie += g == 0
        lose += g < 0
        high += cross > 0
        equal += cross == 0
        low += cross < 0
        both += cross > 0 and g > 0
        d_hits.append((g, i))
        d_cost.append(b-d)
        d_rate.append((cross/(b*d), i))
    small, large = min(d_hits), max(d_hits)
    worst, best = min(d_rate), max(d_rate)
    return (win, tie, lose, high, equal, low, both, small[0], large[0], small[1], large[1],
            min(d_cost), max(d_cost), round(100*worst[0], 6), round(100*best[0], 6),
            worst[1], best[1])


def paired():
    """Partial identification. All models in a paired comparison share one reading."""
    head = 'period anchor lifetime target '
    summary, detailed, budgets, envelopes, groups = [], [], [], [], []
    shared = {}
    indices = range(LIMIT)
    sizes = [[i for i in indices if i.bit_count() == n] for n in range(15)]
    for period in (r.MAIN, r.LATE):
        for year in r.STARTS:
            goals = packed_targets(period)
            for policy in POLICIES:
                if (year not in PRIORITY or period == r.LATE) and policy != 'retain':
                    continue
                main = period == r.MAIN and year in PRIORITY and policy == 'retain'
                rules = MODELS if main else FIXED
                for rule in rules:
                    cs = columns(period, year, policy, rule)
                    bits = expand(cs)
                    # All target sets share the same unique warning counts.
                    alerts_n = [v.bit_count() for v in bits]
                    for test in (goals if main and rule in FIXED else MAIN_TAGS):
                        dest = goals[test]
                        hits = [(v & dest).bit_count() for v in bits]
                        key = (period, year, policy, test)
                        if test in MAIN_TAGS or rule in FIXED:
                            shared[rule, test] = list(zip(hits, alerts_n))
                        if test != PRIMARY:
                            continue
                        for added, masks in enumerate(sizes):
                            h = [hits[i] for i in masks]
                            w = [alerts_n[i] for i in masks]
                            rates = [100*a/b for a,b in zip(h, w)]
                            envelopes.append((*key, rule, added, len(masks), min(h), max(h),
                                              min(w), max(w), round(min(rates), 6), round(max(rates), 6)))
                        g = bitmask(SIX)
                        groups.append((*key, rule, g, hits[g], alerts_n[g], len(sizes[6]),
                                       sum(hits[i] > hits[g] for i in sizes[6]),
                                       sum(hits[i] == hits[g] for i in sizes[6]),
                                       sum(hits[i]*alerts_n[g] > hits[g]*alerts_n[i] for i in sizes[6]),
                                       sum(hits[i]*alerts_n[g] == hits[g]*alerts_n[i] for i in sizes[6])))
                    del bits
                for test in (goals if main else MAIN_TAGS):
                    key = (period, year, policy, test)
                    contrasts = list(PAIRS)
                    if main and test in MAIN_TAGS:
                        contrasts += [('358', j) for j in r.MIX]
                    for a, b in contrasts:
                        u, v = shared[a, test], shared[b, test]
                        stats = compare_list(u, v, indices)
                        summary.append((*key, a, b, *stats))
                        if test != PRIMARY:
                            continue
                        rmin, rmax = min(h/w for h,w in u), max(h/w for h,w in v)
                        budgets.append((*key, a, b, min(u)[0]-max(v)[0],
                                        round(100*(rmin-rmax), 6)))
                if main:
                    for i in indices:
                        detailed.append((year, i, i.bit_count(), *(x for j in MODELS
                                                               for x in shared[j, PRIMARY][i])))
                shared.clear()
    save('paired', head+'a b more_hits tied_hits fewer_hits higher_rate tied_rate lower_rate '
         'both_better min_gain max_gain min_gain_mask max_gain_mask min_cost_change max_cost_change '
         'min_rate_change_pp max_rate_change_pp min_rate_mask max_rate_mask', summary)
    save('envelopes', head+'model added masks min_hits max_hits min_alerts max_alerts '
         'min_rate_pct max_rate_pct', envelopes)
    save('cross_readings', head+'a b min_hits_a_less_max_b min_rate_a_less_max_b_pp', budgets)
    save('linked_six', head+'model mask hits alerts subsets more_hits tied_hits higher_rate tied_rate', groups)
    save('all_masks', 'anchor mask added ' + ' '.join(f'hits_{j} alerts_{j}' for j in MODELS), detailed)


def reissue():
    """Set the 55 smallest mean nodal distances at each block, including option to force 405."""
    table, summary, lost = [], [], []
    for pool in ('listed69', 'free405'):
        offsets = FULL if pool == 'listed69' else range(1, 406)
        for terminal in ('free', 'forced'):
            for y, a in r.STARTS.items():
                for period in (r.MAIN, r.LATE):
                    lo, hi = window(period)
                    mask = set()
                    for b in range((lo-a-1)//405, (hi-a-1)//405+1):
                        def rank(m):
                            u = (b*405+m)*MONTH % NODE
                            return min(u, NODE-u), m
                        ordered = sorted(offsets, key=rank)
                        selected = set(ordered[:55])
                        if terminal == 'forced' and 405 not in selected:
                            selected = set(ordered[:54]) | {405}
                        assert len(selected) == 55
                        mask.update(a+b*405+m for m in selected if lo <= a+b*405+m <= hi)
                        table.append((pool, terminal, y, period, b, int(405 in selected),
                                      text(sorted(selected & set(C))), text(sorted(selected-FULL)),
                                      text(sorted(FIG-selected)), text(sorted(selected))))
                    bits = pack(mask, lo)
                    base = alerts(columns(period, y, 'retain', '358'), FIG)
                    for label, goal in packed_targets(period).items():
                        if label not in MAIN_TAGS and y not in PRIORITY:
                            continue
                        summary.append((pool, terminal, y, period, label, *score(bits, goal),
                                        (goal & bits & ~base).bit_count(), (goal & base & ~bits).bit_count()))
                        if label == PRIMARY:
                            for k in unpack((base ^ bits) & goal, lo):
                                lost.append((pool, terminal, y, period, k, r.ECLIPSES[k],
                                             int(k in mask), (k-a-1)%405+1))
    save('recalculated', 'pool terminal anchor period target events alerts hits missed unmatched '
         'hits_per_100 gained_vs_358 lost_vs_358', summary)
    save('recalculated_blocks', 'pool terminal anchor period block has405 promoted_C unlisted '
         'removed_I selected', table)
    save('recalculated_cases', 'pool terminal anchor period k date_tt in_recalculation position', lost)


def mixed_phases():
    named, distribution, event_rows = [], [], []
    for y, a in r.STARTS.items():
        for policy in POLICIES:
            for event in MILESTONES:
                for model in MODELS:
                    support = [m for m, gap in active(event, a, model)
                               if m in FULL and m <= gap+GRACE[policy]]
                    event_rows.append((y, policy, model, event, r.ECLIPSES[event],
                                       text(support), text(m for m in support if m in C),
                                       *(int(bool(set(support) & SELECT[tag])) for tag in SELECT)))
    save('case_support', 'anchor lifetime model k eclipse_tt sources sources_C ' + ' '.join(SELECT), event_rows)
    for policy in POLICIES:
        phase = []
        baseline = None
        for rule in r.MIX:
            unit = {m: pack(forecast(rule, {m}, policy), 0) for m in FULL}
            phase.append(expand(unit))
        def profile(values):
            some, all_bits = 0, values[0]
            for v in values:
                some |= v
                all_bits &= v
            return all_bits, some ^ all_bits
        for tag, selection in SELECT.items():
            common, variable = profile([pack(forecast(j, selection, policy), 0) for j in r.MIX])
            if baseline is None:
                baseline = variable
                if policy == 'retain':
                    assert baseline.bit_count() == 8
            named.append((policy, tag, common.bit_count(), variable.bit_count(),
                          (baseline & variable).bit_count(), text(unpack(baseline & ~variable, 0)),
                          text(unpack(variable & ~baseline, 0)), text(unpack(variable, 0))))
        counts = Counter()
        for idx in range(LIMIT):
            common, variable = profile([p[idx] for p in phase])
            counts[(variable.bit_count(), (baseline & variable).bit_count())] += 1
        for (var, kept), n in sorted(counts.items()):
            distribution.append((policy, var, kept, n))
    save('phase_residues', 'lifetime selection common variable baseline_kept removed added positions', named)
    save('phase_distribution', 'lifetime variable baseline_kept masks', distribution)


def run():
    OUT.mkdir(parents=True, exist_ok=True)
    period_detail()
    reissue()
    mixed_phases()
    paired()
    print('Paired comparisons, mixed phases, distinct issuers and recalculated blocks complete.')


if __name__ == '__main__':
    run()

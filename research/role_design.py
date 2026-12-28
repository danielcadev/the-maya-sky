"""Post-protocol calendar controls. This file does not use eclipse targets."""
from collections import Counter, defaultdict
from itertools import product
from math import comb, erfc, sqrt

from role_evidence import (C, DAY, FIG, FULL, G, SELECT, SLOTS, COL, families, raw,
                           save, text, wrap)

TAGS = ('base55', 'swap23', 'shift_two')
TRIPLES = {tuple(sorted((m, wrap(m+135), wrap(m+270)))) for m in FULL
           if wrap(m+135) in FULL and wrap(m+270) in FULL}
PAIRS = [(m, m+17) for m in sorted(FULL | {0}) if m+17 in FULL]


def runs(positions):
    for m in sorted(positions):
        if wrap(m-6) in positions:
            continue
        run = []
        while m in positions:
            run.append(m)
            m = wrap(m+6)
        yield run


def choices():
    # Retain one unbroken run per group after a five-month step.
    groups = list(runs(FULL))
    assert len(groups) == 9
    for long in range(len(groups)):
        options = []
        for i, group in enumerate(groups):
            size = 6 + int(i == long)
            options.append([group[j:j+size] for j in range(len(group)-size+1)])
        for placement in product(*options):
            s = set().union(*placement)
            assert len(s) == 55
            yield s


def pairs_at_17(days, positions):
    chosen = positions | {0}
    return Counter(days[b]-days[a] for a, b in PAIRS
                   if a in chosen and b in chosen and days[a] is not None and days[b] is not None)


def split(s):
    return [t for t in sorted(TRIPLES) if 0 < len(s.intersection(t)) < 3]


def paired():
    registers = {'fig1': DAY | {0: 0}}
    for k in ('upper_raw', 'upper_edited'):
        registers[k] = {m: raw(w, k) for w, m in zip(G, SLOTS)} | {0: 0}
    data, rows = [], []
    for form, days in registers.items():
        for a, b in PAIRS:
            diff = days[b]-days[a] if days[a] is not None and days[b] is not None else ''
            rows.append((form, a, b, COL.get(a, 0), COL[b], diff,
                         *(int({a,b} <= (SELECT[tag] | {0})) for tag in TAGS)))
        for tag in TAGS:
            s = SELECT[tag]
            both = pairs_at_17(days, s)
            rest = pairs_at_17(days, FULL) - both
            for label, count in (('both', both), ('other', rest)):
                data.append((form, tag, label, sum(count.values()), count[502], count[503],
                             sum(n for d, n in count.items() if d not in (502, 503))))
    save('pairs17', 'reading month_a month_b col_a col_b days both_base55 both_swap23 both_shift_two', rows)
    save('pairs17_counts', 'reading selection type observed days502 days503 other', data)

    # Descriptive reconstructions of standard tests on the printed 2x2 table.
    a, b, c, d = (13, 0, 9, 5)
    x2 = 27*(a*d-b*c)**2 / ((a+b)*(c+d)*(a+c)*(b+d))
    den = comb(27, 5)
    numerators = [comb(13, k)*comb(14, 5-k) for k in range(6)]
    assert sum(numerators) == den
    save('pair_statistics', 'quantity value', [
        ('reported_chi_square', 12.9486), ('reported_probability', 0.00017),
        ('reported_chi_square_upper_tail_df1', round(erfc(sqrt(12.9486/2)), 10)),
        ('pearson_chi_square', round(x2, 10)), ('pearson_upper_tail_df1', round(erfc(sqrt(x2/2)), 10)),
        ('fisher_one_sided', round(numerators[0]/den, 10)),
        ('fisher_two_sided', round(sum(x for x in numerators if x <= numerators[0])/den, 10))])


def audit():
    paired()
    designs = defaultdict(list)
    counts = Counter()
    windows = {frozenset(s) for *_, s in families(FULL)[1]}
    for s in choices():
        n17 = pairs_at_17(DAY | {0: 0}, s)
        no_long = n17[503] == 0
        same = no_long and n17[502] == 13
        whole = not split(s)
        chain = frozenset(s) in windows
        counts[n17[502], n17[503], len(split(s)), int(chain)] += 1
        tests = {'group_shape': True, 'no503': no_long, 'exact17': same, 'intact135': whole,
                 'no503_intact135': whole and no_long, 'exact17_intact135': whole and same,
                 'chains88': chain, 'exact17_chains88': same and chain,
                 'chains88_intact135': chain and whole,
                 'chains88_listed52': chain and SELECT['listed52'] <= s}
        for name, accepted in tests.items():
            if accepted:
                designs[name].append(s)
    save('group_control', 'criterion selections fixed_in possible_in ' + ' '.join(f'm{m}' for m in C),
         ((key, len(items), len(set.intersection(*items)), len(set.union(*items)),
           *(sum(m in s for s in items) for m in C)) for key, items in sorted(designs.items())))
    save('group_distribution', 'n502 n503 split_triples chains88 selections',
         ((*key, n) for key, n in sorted(counts.items())))
    triples = []
    summary = []
    triple_tags = ('base55', 'triple23', 'triple111', 'triple_both')
    assert {frozenset(SELECT[t]) for t in triple_tags} == {
        frozenset(s) for s in designs['exact17_intact135']}
    for tag in (*TAGS, *triple_tags[1:]):
        s = SELECT[tag]
        for t in sorted(TRIPLES):
            triples.append((tag, *t, *(COL[m] for m in t), *(int(m in s) for m in t), int(t in split(s))))
        summary.append((tag, text(sorted(s-FIG)), text(sorted(FIG-s)), len(split(s)),
                        text(sorted(x[0] for x in split(s))), text(len(g) for g in runs(s)),
                        *(sum(wrap(m+h) in s for m in s) for h in (6, 17, 88, 135, 223, 358))))
    save('triples', 'selection m1 m2 m3 c1 c2 c3 selected1 selected2 selected3 split', triples)
    save('chain_tests', 'selection additions omissions split_count split_first_months '
         'group_lengths links6 links17 links88 links135 links223 links358', summary)
    assert len(designs['group_shape']) == 6960 and designs['chains88_intact135'] == [FIG]
    print('Group shapes:', len(designs['group_shape']), 'Triples:', len(TRIPLES))


def sensitivity():
    """Post-protocol extension allowing stations to leave the original 55."""
    from role_models import (FIXED, PAIRS, PRIORITY, PRIMARY, alerts, columns, compare_list, packed_targets, r)
    pool, groups = [], defaultdict(list)
    windows = {frozenset(s) for *_,s in families(FULL)[1]}
    for i, s in enumerate(choices()):
        pool.append(s)
        tally = pairs_at_17(DAY | {0: 0}, s)
        ok = tally == {502: 13}
        triple = not split(s)
        groups['group_shape'].append(i)
        if tally[503] == 0:
            groups['no503'].append(i)
        if ok:
            groups['exact17'].append(i)
        if triple:
            groups['intact135'].append(i)
        if triple and ok:
            groups['exact17_intact135'].append(i)
        if frozenset(s) in windows:
            groups['chains88'].append(i)
        if {223, 358, 405} <= s:
            groups['keeps_steps'].append(i)
    assert len({frozenset(s) for s in pool}) == 6960
    results = []
    for y in PRIORITY:
        all_alerts = {j: [alerts(columns(r.MAIN, y, 'retain', j), s) for s in pool] for j in FIXED}
        for event in (PRIMARY, 'area25'):
            target = packed_targets(r.MAIN)[event]
            for name, indices in sorted(groups.items()):
                for a,b in PAIRS:
                    values = {j: [((x&target).bit_count(), x.bit_count()) for x in all_alerts[j]]
                              for j in (a,b)}
                    q = compare_list(values[a], values[b], indices)
                    worst = q[9]
                    results.append((y, event, name, len(indices), a,b,*q[:9],
                                    text(sorted(pool[worst] - FIG)), text(sorted(FIG - pool[worst]))))
    save('group_scores', 'anchor target constraint n a b more_hits tied_hits fewer_hits higher_rate '
         'tied_rate lower_rate both_better min_gain max_gain example_low_add example_low_drop', results)


if __name__ == '__main__':
    audit()
    sensitivity()

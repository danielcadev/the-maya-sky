"""One history must issue all four potential warnings. No fitted calendar dates."""
from collections import defaultdict
from itertools import product

from role_models import FIXED, MODELS, PRIMARY, PRIORITY, K1048, alerts, columns, unpack, window
from role_evidence import (C, COL, FULL, FIG, INDEX, LIMIT, OUT, SELECT, SLOTS, bitmask, decode,
                           r, save, sky, targets, text)

TARGETS = tuple(r.LOOKUP[d] for d in ('0919-02-03', '0973-03-07', '0976-12-23', '1048-09-10'))
EARLIEST, LAST = TARGETS[0], TARGETS[-1]
assert LAST == K1048 and TARGETS[1] - EARLIEST > 405
assert all(y >= LAST-65 for y in r.STARTS.values())


def periodic(model, anchor):
    steps = r.RULES[model]
    length = sum(steps)
    b = anchor + ((EARLIEST-405-anchor)//length)*length
    path = []
    while b <= max(LAST-1, anchor):
        for s in steps:
            if EARLIEST-405 <= b <= max(LAST-1, anchor):
                path.append(b)
            b += s
    if anchor in r.STARTS.values():
        assert anchor in path
    return tuple(path)


def free_paths():
    # Begin at an issuer for the earliest event. A discarded predecessor
    # cannot reach the second event, which lies more than 405 months later.
    def extend(path):
        if path[-1]+358 >= LAST:
            yield path
        for step in (223, 358):
            after = path[-1] + step
            if after < LAST:
                yield from extend(path + (after,))
    for m in SLOTS:
        yield from extend((EARLIEST-m,))


def fixed_start_paths(anchor):
    # No next start after even the earliest required anchor can affect LAST.
    def backwards(path):
        for step in (223, 358):
            prev = path[0]-step
            if prev < EARLIEST-405:
                yield path
                break
        for step in (223, 358):
            prev = path[0]-step
            if prev >= EARLIEST-405:
                yield from backwards((prev,) + path)
    yield from backwards((anchor,))


def antichain(observed):
    kept = []
    for mask in sorted(observed, key=lambda n: (n.bit_count(), n)):
        if not any(a & mask == a for a in kept):
            kept.append(mask)
    return kept


def evaluate(paths, required):
    found, named = {}, defaultdict(int)
    support_count = 0
    for path in paths:
        choices = [tuple(k-b for b in path if k-b in FULL) for k in TARGETS]
        if not all(choices):
            continue
        support_count += 1
        if required:
            assert required in path
        for tag, s in SELECT.items():
            named[tag] += int(all(any(m in s for m in group) for group in choices))
        for selected in product(*choices):
            mask = bitmask(set(selected))
            found.setdefault(mask, (path, selected))
    minimal = antichain(found)
    return support_count, named, {m: found[m] for m in minimal}


def run():
    output, witness, variants = [], [], []
    for origin in ['free', *r.STARTS]:
        anchor = r.STARTS.get(origin)
        models = (*FIXED, 'mixed', 'any_order') if origin == 'free' else (*MODELS, 'any_order')
        for model in models:
            if model == 'any_order':
                paths = fixed_start_paths(anchor) if anchor else free_paths()
            else:
                j = 'M1' if model == 'mixed' else model
                paths = ([periodic(j, anchor)] if anchor else
                         (periodic(j, EARLIEST-n) for n in range(1, 1+sum(r.RULES[j]))))
            count, named, found = evaluate(paths, anchor)
            n = sum(any(m & i == m for m in found) for i in range(LIMIT))
            output.append((origin, model, int(count > 0), len(found),
                           min((m.bit_count() for m in found), default=''), n,
                           text(sorted(m for m in C if INDEX[m] in found)), int(0 in found)))
            for tag in SELECT:
                variants.append((origin, model, tag, int(named[tag] > 0)))
            for mask, (path, selected) in found.items():
                support = FIG | decode(mask)
                assert set(selected) <= support
                assert all(k-m in path for k, m in zip(TARGETS, selected))
                assert all(k in {b+m for b in path for m in support} for k in TARGETS)
                assert all(b-a in ((223,358) if model not in FIXED else (int(model),))
                           for a,b in zip(path, path[1:]))
                witness.append((origin, model, mask, text(sorted(decode(mask))), text(path),
                                text(b-a for a,b in zip(path, path[1:])), *selected))
    save('joint', 'origin model possible minimal_sets min_extra feasible_masks '
         'sufficient_singletons base55', output)
    save('joint_witnesses', 'origin model mask additions origins_k steps m919 m973 m976 m1048', witness)
    save('joint_variants', 'origin model selection possible', variants)
    print('Four-date test:', len(witness), 'inclusion-minimal witnesses from', len(output), 'settings.')


if __name__ == '__main__':
    run()

# Which piece of evidence would change the result?

*The Maya Sky · 27 December 2026 · Exploratory follow-up*

[Earlier study](EVIDENCE.md) · [Table starts](ORIGINS.md) · [Source audit](EVIDENCE_SOURCES.md) · [Read-only check](check_pairs.py)

**Follow-up completed.** The [fourteen-station audit](ROLES.md), [independent lunar comparison](COPAN.md) and [interactive experiment](stations.html) test this proposal. The original motivation follows.

**Priority. Audit the interpretation of the 14 connecting stations before using a pair of eclipse dates to reject a restart rule.** The strongest example is unusually fragile. On the 55-station reading, even the most flexible ordering of 223 and 358 cannot warn of both February 919 and September 1048. Allowing just one additional station, whichever of the 14 it is, makes that pair possible for some starting month.

## What the existing lists can decide

The [two retrospective lists](results/restarts/source_delta.csv) reconstructed from [Justeson and Lowry (2025)](https://doi.org/10.1126/sciadv.adt9039) contain 141 and 145 distinct lunations, 148 in their union. The check constructs one sequence containing an April 1083 restart and another containing a January 1116 restart. Each covers **all 148 months**. It verifies coverage again by expanding the tables. The two sequences need not be periodic or keep a prescribed ratio of step types. They may overpredict. This feasibility check does not compare the number of unsuccessful warnings.

A tighter comparison repeats four 358 steps and one 223 step in all five phases. Among the 434 months with a northern opportunity in any sampled setting, excluding the two bases, 11 give opposite unanimous answers using 55 stations and retention. Only [22 April 673](https://eclipse.gsfc.nasa.gov/SEcat5/SE0601-0700.html) preserves that split across all nine combinations of three readings (52, 55 or 69 stations) and three lifetimes (replacement, 18 months or retention). It gives five phases with a warning from 1083 and zero from 1116. This is a backward projection and depends on cyclic repetition. A date of an eclipse does not establish a forecast.

## A stronger test without a starting date

Let x and y be the two warning positions, measured from their respective table starts. For a separation D exceeding 399 months, the earlier warning must come from an earlier table. If there are L long and S short steps between the issuing tables, then

`D = 358L + 223S + y − x`.

Test every nonnegative L and S with `358L + 223S ≤ D + 399` and every pair x, y in the [55 positions](data/stations.csv). No century, preferred anchor, order, fixed ratio or day convention enters this test. Let overlapping tables run to completion. Earlier retirement can only remove possibilities.

| Earlier northern opportunity | Months to 10 September 1048 | Range of local peak solar area covered | Solutions with steps of 223 or 358 |
|---|---:|---:|---:|
| 3 February 919 | 1,603 | 20.55–22.90% | 0 |
| 7 March 973 | 934 | 0.43–1.96% | 0 |
| 23 December 976 | 887 | 6.94–7.89% | 0 |

These are the only three northern opportunities incompatible with 1048 in the 356–1500 catalog under this rule. Independent checks use direct enumeration and reachability of step sums. The [NASA 901–1000 catalog](https://eclipse.gsfc.nasa.gov/SEcat5/SE0901-1000.html) and [1001–1100 catalog](https://eclipse.gsfc.nasa.gov/SEcat5/SE1001-1100.html) identify the lunations. The [JPL-based local calculations](results/evidence/sky.csv) give 72 settings per date. A separate NASA screen considered all 211 incompatible global cases at four sites with a geometric horizon and ΔT in S5 ±300 seconds. None of the three earlier eclipses reaches 25% at these sites in that screen.

**Counterexample.** A freely placed 405-month replay covers all four dates at once in four ways. September 1048 can be month 59, 106, 241 or 376. Only the last has a northern eclipse at the start of the issuing table, on 18 April 1018. Its four warning positions in date order are 393, 252, 299 and 376. None of the four published bases provides that four-event result with a fixed 405 replay. The 1018 version captures just 56 of 127 northern events in 1151–1500 at S5 and 3°. A hand-picked set can favor a weak general predictor.

## What to investigate next

1. Review the 14 roles using the [numerical registers](results/evidence/registers.csv), surrounding signs, picture placement and the history of the reading. Start with [column 4 at D53a](https://digital.slub-dresden.de/id280742827/56), month 23. The earlier [chain audit](results/evidence/family_audit.csv) permits it as a mathematical alternative to 376. That one substitution removes all three pair exclusions.
2. Record a reason for each role independently of the sky score. Then rerun the test without altering the dates. An actual dated instruction or warning would matter. We did not find one for these pairs. None of the three earlier events occurs in either retrospective list.
3. Keep selection visible. Among 402 northern events at S5 and 3°, 63 of 80,601 pairs fail the 55-position test. Neither published list has even one such pair. These are dependent counts from a search, not a significance test.

Run `python3 -B check_pairs.py` from the extracted project. This separate check reads existing tables and prints the two complete step sequences. It leaves the earlier 162 deterministic outputs unchanged.

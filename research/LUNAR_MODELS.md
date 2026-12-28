# What can a repeating lunar calendar explain?

*The Maya Sky · 27 December 2026*

[The 931 path](ORIGINS.md) · [Day constraints](DAY_RESULTS.md) · [Interactive day test](evidence.html#days) · [Control plan](MONTH_CONTROL.md) · [Source audit](EVIDENCE_SOURCES.md)

**Two results can be checked without an eclipse program.** First, a direct reconstruction of the 147 calendar cases discussed by Justeson and Lowry produces 49 different sequences of month lengths. We count 15 short tables, one more than the published list. Second, an unbroken 49-month count can fix the critical step of the 1116 M5 model but cannot then give a 405-month table of exactly 11,959 days at the same origin. That last requirement is additional and can be relaxed.

## 1. Two intermediate eclipses that observers could not use

Suppose a table began in June 931 and its successors warned about September 1048 using just the 55 intended positions. The [integer argument](ORIGINS.md) forces three 358-month steps to April 1018. The resulting dates provide a way to distinguish a computed restart from one that requires a locally observable eclipse.

| Julian label of greatest eclipse, TT | Months from June 931 | Days since previous row | Northern settings with overlap, out of 72 | Any overlap in the regional rectangle? |
|---|---:|---:|---:|---|
| 18 June 931 | 0 | — | 72 | Yes |
| 28 May 960 | 358 | 10,572 | 0 | **No** |
| 8 May 989 | 716 | 10,572 | 0 | **No** |
| 18 April 1018 | 1,074 | 10,572 | 72 | Yes |
| 10 September 1048 | 1,450 | 11,103 | 72 | Yes |

The JPL calculations use four sites, six rotation choices and three horizon cutoffs. A separate NASA calculation excludes even a partial eclipse anywhere in 14–21° N, 86–94° W at a geometric horizon with ΔT in S5 ±300 seconds for 960 and 989. Requiring a locally observable solar eclipse at **every** restart eliminates this path. Requiring it only at the table that supplied the 1048 warning leaves April 1018 available. Both rules are stronger than a count of elapsed months.

The two hidden dates in the table refer to the global event. A midnight boundary for geocentric conjunction in local mean solar time gives the preceding day in 23 of 24 settings in 960 and all 24 in 989. At Chichén Itzá with S5 the conjunction falls at 23:49:36 on 27 May 960. No historical rule for assigning a day to these restarts follows from this coincidence.

[Regional calculation](results/evidence/route_summary.csv) · [Conjunction times and local dates](results/evidence/route_days.csv) · [NASA catalog](https://eclipse.gsfc.nasa.gov/SEcat5/SE0901-1000.html)

The [calendar-only control](DATE_TEST.md) shows how a set of three earlier dates can force the day of the eclipse despite giving no information on the existence of an alert. The [Cobá experiment](COBA.md) asks whether the proposed clocks also fit a different source of lunar ages.

## 2. Why 147 labels produce 49 sequences

[Lounsbury](https://www.encyclopedia.com/science/dictionaries-thesauruses-pictures-and-press-releases/maya-numeration-computation-and-calendrical-astronomy) describes groups of 17, 17 and 15 months. Alternate 30 and 29 days within each group, always starting with 30. The result is 1,447 days. [Justeson and Lowry](https://doi.org/10.1126/sciadv.adt9039) discuss three group orders and 49 successive tables per order in their section on a 405-month lunar table. We continue the sequence across every boundary. Table 1 starts with the first group.

Changing the order rotates the sequence by 17 or 34 months. Moving ahead by 405 months rotates it by 13 modulo 49. Since 13 and 49 are coprime, each order visits every starting position once. This gives **147 labels, 49 different sequences**. Reading just the 69 station dates leaves **38 distinct vectors**, only three of them among the short tables. A label can still distinguish how a calculation was initialized.

An independent way to obtain exactly these sequences is to take differences of the cumulative function

`f_b(n) = floor((1447n + b) / 49)`, where `b = 0, …, 48`.

The [standalone check](check_49.py) compares the two sets of 49 full sequences. Here b is a residue, not a count of months since the first group. At a given station the cumulative day can change at most once as b increases. There are 37 distinct nonzero remainders of 1,447 times the station month modulo 49, giving 37 changes and 38 vectors.

**Conservation check.** Since `405 × 1447 = 586035 = 49 × 11960 − 5` and only 11,959 and 11,960 are possible, five tables per order must be short. Equivalently, `f_b(405) = 11959` just for b from 0 to 4.

| Group order | Consecutive table numbers giving 11,959 days |
|---|---|
| 17–17–15 | 5, 15, 25, 35, 44 |
| 17–15–17 | 5, 15, 25, 35, 45 |
| 15–17–17 | **6**, 15, 25, 35, 45 |

The bold case is absent from the published list of 14. It has exactly the same month sequence as table 35 in the first row and table 45 in the second. Adding it changes a count of labels without adding a new pattern.

All 147 cases reproduce all 69 [Figure 1 dates](data/stations.csv) to within one day. For the 15 short tables the exact scores range from 42 to 46, averaging 660/15 = 44. Restrict the calculation to the published 14 labels and omit the shared terminal station. This recovers the published range 41–45 and mean 604/14 = 43 + 2/14. This is one numerical reconciliation. The implementation used by the authors is unknown. The [2026 correction](https://doi.org/10.1126/sciadv.aem8465) addresses Figure 7.

Run `python3 -B check_49.py` with only [data/stations.csv](data/stations.csv) and standard Python. Inspect [all 147 cases](results/evidence/month_147.csv). The length 11,959 comes from the restored Figure 1 reading. Guthe's upper count at the end is 11,958. The actual 1116 and 1148 eclipse dates are 11,960 days apart. These are three different quantities.

## 3. One equation for the critical extra day

Now set month zero at the proposed January 1116 endpoint. Keep the 55 intended stations and let earlier tables finish. Use the continuous calendar to set each restart day. Within a table keep Figure 1 or Guthe's edited days, except at the station that starts the successor, where the actual step length applies. This is a hybrid timing hypothesis. The fifth phase, M5, puts its short step last in each cycle.

The [981–1010 test](DAY_RESULTS.md) requires a 6,586-day short step in March 964 to March 982. Its two stations are 3,808 days apart in either reading, before adding the step length. An interval of 6,585 + 3,808 = 10,393 falls three days short of the local interval of 10,396. Two errors of at most a day each cannot make up three days. Moving the whole schedule has no effect on that difference.

In M5 the two restarts are 1,878 and 1,655 months before the endpoint. Therefore

- `f_b(−1655) = −48874 + floor((41 + b) / 49)`
- `f_b(−1878) = −55459 + floor((25 + b) / 49)`

Subtracting gives 6,586 exactly when **8 ≤ b ≤ 23**. Those 16 choices all fit the six selected dates with the appropriate common shift, zero with Figure 1 or +1 with Guthe. Sixteen and ten respectively also fit the 51 additional large events. The alternative demand that the **same clock** generate 11,959 days in the next 405 months requires **0 ≤ b ≤ 4**. These two sets are disjoint. An occasional realignment or separate treatment of the end of a table breaks the argument.

[Change b in the viewer](evidence.html#days) by selecting the repeating 49-month calendar. [All 490 schedules](results/evidence/month_intercepts.csv) give both readings, all phases, every b and all 25 durations.

## 4. Do these results distinguish the competing ratios?

The two other controls use the Palenque ratio, 2,392/81, and the Copán ratio, 4,400/149. Explore all orders of three or seven 17-month groups respectively with two 15-month groups, together with every rotation. These are analyst choices. For each ratio the simple floor sequences form a subset. This search includes no historical prior on a sequence.

| Repeating ratio | Distinct sequences | Both local day intervals to 1018 and 1048 exact from June 931 | All five global labels within a day from June 931 | All 90 dates within a day using direct month dating from January 1116 |
|---|---:|---:|---:|---:|
| 1,447/49 | 49 | 24 | 49 | 49 |
| 2,392/81 | 162 | 40 | 162 | 26 |
| 4,400/149 | 596 | 260 | 596 | 0 |

The route starts on the stated 931 day. Residues are relative to that origin. **All 807** sequences pass its one-day test. The last column resets the reference to January 1116 and allows one common shift of at most one day either way. All 49 of the first family work without shifting. The 26 in the second need +1. This direct control simply dates the 90 known months. It ignores the harder problem of whether any particular table warns in those months.

Using the hybrid timing test instead, the number of 49-month sequences covering the full 90 dates in M1 through M5 is **47, 37, 37, 43, 0** for Figure 1 and **13, 4, 6, 2, 0** for Guthe. With the additional 11,959-day constraint the counts fall to **5, 0, 0, 5, 0** and **all zero**, respectively. Neither longer ratio passes all 90 with either reading in this hybrid test. M5 already misses March 713 at the month level. These are in-sample compatibility counts on modern lists. No drawn or inscribed warning establishes the choice of a particular phase.

[Sequences](results/evidence/month_patterns.csv) · [Permitted shifts](results/evidence/month_shifts.csv) · [Counts](results/evidence/month_totals.csv) · [Methods](EVIDENCE_METHODS.md#repeating-lunar-calendars)

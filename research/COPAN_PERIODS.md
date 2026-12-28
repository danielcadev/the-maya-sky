# An older inscription tests the calendar behind the five

*27 December 2026 · [Main findings](FIVES.md) · [Change the assumptions](five.html#orders) · [Three-date analysis](MONUMENTS.md) · [Verification](check_periods.py)*

**A number can recur for different reasons.** In one deliberately restrictive experiment, 7,920 ways of grouping moons reproduce four Copán records and two exact runs of five group beginnings. Every one reaches moon 23 on day 679. Every one reaches moon 65 a day early. All require 39 groups in a span where Dresden has 38. The resemblance at 23 is real in the calculation. It does not identify an eclipse warning.

**Priority update · 28 December.** The [literature comparison and two-record proof](PRIORITY.md) separate the earlier Gaida–Tear diagram from the day constraint. In the 39-group test, 7,818,580 orders fit the four positions, 7,007,000 also fit the dates and month lengths, and 7,920 of those fit both bounded runs. Every dated order gives day 1,918 at 65 with the primary assumptions. [Check the counts](check_priority.py)

## What Stela A adds

The north side of [Stela A, manual pp. 85–86](https://www.famsi.org/research/copan/monuments/CopanMonumentManualPart1.pdf#page=86) gives 9.14.19.8.0, age 15, a sixth tying and a 29-day month. Compare [Teeple, entry 73](https://www.mesoweb.com/publications/CAA/CAA02.pdf#page=26) and [Linden, Table 3](https://www.mesoweb.com/pari/publications/RT10/Linden1996-OCR.pdf#page=6). These are readings of one monument. A is independent of the three dates used to find the relative fits. It was selected afterwards. Temple 11 is retrospective and the numerical age at N is a trial.

| Record | Trial age | C ordinal | Month length | Moon start in days from M’s moon | Moons | Group start from M’s group |
|---|---:|---:|---:|---:|---:|---:|
| A · Stela A | 15 | 6 | 29 | −9,213 | −312 | −313 |
| M · Stela M | 2 | 5 | 30 | 0 | 0 | 0 |
| N · Stela N | 1 | 1 | 30 | 1,801 | 61 | 65 |
| T · Temple 11, panel 2 | 11 | 6 | 30 | 2,628 | 89 | 88 |

Subtract age from each Long Count. Round the day difference divided by 29.53059. Add 5 minus the record’s C value to recover its group boundary. No modern correlation or Earth rotation model enters this calculation. The 23 between N and T is **88 − 65**. Equating that interval with station 23 requires another assumption. [Readings](data/monuments/stelae.csv) · [Neighboring records](data/monuments/neighbors.csv)

Both 53-month fits to M, N and T recover age 15 at A. Both predict **5C and 30 days**, against 6C and 29. With the conventional 405-month interval order, 31 rotations fit the three C values. Only eight have a boundary at 23. All 31 predict 4C at A. Before adding A, enforcing the month lengths and elapsed days leaves 17 rotations with the repaired names, 16 with Figure 1 and 17 with the amended upper counts. [Predictions](results/five/neighbor_ordinals.csv) · [Calendar phases](results/five/neighbor_53.csv) · [Day tests](results/five/neighbor_days.csv)

**Continuity is an extra condition.** [Teeple, pp. 59–60](https://www.mesoweb.com/publications/CAA/CAA02.pdf#page=34) proposed a change at M. [Villaseñor Montiel, pp. 240 and 268–270](https://tesiunamdocumentos.dgb.unam.mx/ptd2013/mayo/0695446/0695446_A5.pdf#page=103) also allows a change. His calculation 75 accepts a day’s difference. Calculations 76 and 77 start in different groups. A failure when carrying one calendar backwards through the change leaves their changing schemes open.

## A test for any order of five- and six-month groups

Place the four group beginnings on a circle of length P. The forward distance between consecutive marks must be a sum of fives and sixes. A record with ordinal 6 requires its first group to have six months. A repeated Dresden prefix means the exact intervals up to P in the [station map](data/stations.csv), with the starting group free.

| P in moons | Prefix rotations fitting M, N, T | Also fitting A | Result even if every interval can move |
|---:|---:|---:|---|
| 53 | 4 of 9 | 0 | A to N leaves 7. No partition. |
| 223 | 18 of 38 | 0 | The four arcs are 65, 23, 45 and 90. Rearrangements exist. |
| 358 | 28 of 61 | 0 | A to N leaves 20. Three groups reach at most 18. Four beginning with a six need at least 21. |
| 405 | 31 of 69 | 0 | A and T have the same C and are 401 moons apart. Only four moons remain. |

For 223, T to A must cover 45 in eight groups. The first is six. Three of the other seven must be short. At least two shorts are at most three group positions apart. The cyclic 223 prefix keeps them at least five apart. With unrestricted order, 145 of the 226 periods from 200 to 425 admit the four marks. Even fixing the nearest integer to 69P/405 groups leaves 117 periods. This selection control cannot identify a unique cycle. [All cases](results/five/period_cases.csv) · [Arcs](results/five/period_arcs.csv) · [Period controls](results/five/period_controls.csv)

At the nominal 38 groups there are 11 × 4 × 35 × 1 = **1,540** orders. Of these, 560 start a group at 23, 385 at 70 and 1,155 at 71. None starts at 194. All start at 205 because the final 90 moons are fifteen sixes. Exactly 110 can produce the bounded run at 76. None can produce the one at 211 because 205 is present. [Boundary counts](results/five/period_boundaries.csv)

## Why an extra group can manufacture the match

For a stronger test, impose the **two exact runs of group starts** at 76 and 211. On a 223 circle the second run uses 211, 217, 0, 6, 12. Exclude 70, 106, 205 and 18. This is a hypothetical calendar with the first boundary at M’s group. The same residues need not occur in an overlapping forecast stream.

Keep months of 29 or 30 days, five-month groups of 148 and six-month groups of 177 or 178. At 223 the [upper count and lifted first names](results/five/clocks.csv) give 6,585 and 6,586 days respectively. Two cycles of 6,585 leave 2 × 6,585 − 11,841 = 1,329 days from the moon of T to the next copy of A’s moon. The minimum is **1,330**. It takes T’s 30 days, three short groups, four long groups and at least 148 days before the 29-day sixth moon at A. A one-day change in either of two age readings can remove that exclusion. [Age and length alternatives](results/five/period_uncertainty.csv)

At 6,586 days, 40 groups already require 17 × 148 + 23 × 177 = 6,587 days. Each additional group raises this minimum by three days. With 38 impossible for the pair, only 39 remain.

1. From 133 to 206 there must be at least 13 groups. The missing 205 and required 211 fix 206, 211, 217, 223. There are at least 16 groups from 133 to 223. The other three arcs need at least 11, 4 and 8, so all minima are attained.
2. From 0 to 65 there is only one short group. Positions 0, 6 and 12 are required and 18 is forbidden. This forces **17, then 23**. From 65 to 88, absence of 70 forces 71 and then 76, 82, 88.
3. From 88 the rule gives 94, 100, then 105 because 106 is out. From 105 to 133 two of five groups are short, giving 10 choices. From 133 to 206 the first group is six and five of the remaining twelve are short, giving 792 choices. Their product is **7,920**.

All 7,920 fit the four elapsed dates and lengths. **Correction, 28 December.** The earlier calculation retained one example for each initial offset. [All four possible sets of segment totals](results/correction/arc_options.csv) give the same 1,918 days from M’s group to N’s. The other three subtotals vary. The first segment has no room for a 178-day interval, so 23 falls at 177 + 177 + 148 + 177 = **679**, while 65 misses the written 1,919. The four months before M total 117. Relative to 9.16.4.10.8 the origin therefore falls **152 − 2 − 117 = 33 days late**. The extra group is substantial. It changes five short groups to eleven. [Explicit month-by-month examples](results/five/period_free_examples.csv) · [D54a and the 1048 date](RESEARCH.md#station-65)

The upper bound can be checked without choosing an order. From the starts of A’s and N’s months the elapsed time is 11,014 days under the trial ages. Subtract a 6,586-day turn. The arc from A’s sixth month to the next M boundary needs at least 29 + 6 × 148 + 9 × 177 = 2,510 days. This leaves at most 4,428 − 2,510 = 1,918. That is exactly the minimum from M’s boundary to N’s. With [38 rearranged groups](results/correction/orders_38.csv) and the two bounded runs relaxed, 20 orders reproduce all 17 Figure 1 dates through month 100. The discrepancy depends on the assumptions.

An independent check concerns a different period. Copán Stela 13 and N are 39,600 days apart, exactly nine times the 4,400 days in [Teeple’s proposed ratio](https://www.mesoweb.com/publications/CAA/CAA02.pdf#page=42). A strictly repeated sequence would assign both dates the same lunar month length under a common Glyph A convention. [Stela 13](https://www.mesoweb.com/pari/publications/RT10/Linden1996-OCR.pdf#page=7) gives 29 and [N](https://www.famsi.org/research/copan/monuments/CopanMonumentManualPart6.pdf#page=63) gives 30. [Grube’s reading of N](https://classicmayan.org/portal/doc/248) concerns lunar invisibility. An exact age of one day remains a trial. This comparison tests uninterrupted repetition across the two dates. Occasional calculations using the ratio remain possible.

| At 6,586 days with the two bounded runs | With 23 | Without 23 |
|---|---:|---:|
| Short groups fixed at 148 | 7,920 | 0 |
| Also require day 1,919 at 65 | 0 | 0 |
| Short groups of 147 or 148 | 252,300 | 487,200 |
| Allow both lengths and require day 1,919 at 65 | 252,300 | 487,200 |

A row counts orders admitting at least one valid filling. Different fillings do not count twice. Permitting 147 is a sensitivity test. The [Madrid proposal](MADRID.md) offers a useful comparison. Its hypothetical short interval is 148 days, while two of its assigned historical dates differ by 147. That difference does not establish the convention at Copán. None of these counts is a probability of Maya use. [Change the assumptions](five.html#orders) · [All counts](results/five/period_free.csv) · [147-day alternatives](results/five/period_short_days.csv)

The optional three-head order l → s → c gives A, M, N, T as s, c, s, c at group numbers −55, 0, 11, 15. The 38-group case instead gives l at A. This apparent success for 39 assumes T is c as in calculation 77. Record 52 has a tentative s and calculation 83 also questions it. It is unsafe to select the reading by the fit. [Head variants](results/five/neighbor_variants.csv)

## Another sign tests the three later dates without any period

[Nikolai Grube, Research Note 9](https://classicmayan.org/portal/doc/120) illustrates N under X-i (Fig. 3a) and M under X-iii (Fig. 6b). His descriptions associate these forms with the same deity class. X-i is normally associated with C = 1 or 2. The ordinary X-iii is associated with 5. In contrast, Villaseñor’s records 49–50 have different head labels, c and s. See note 13 on p. 177 for his key. **Glyph X is evidence on the same stones.** Its typology was learned partly from Glyph C. Use it as a consistency check, never as a fourth independent date.

Drop Stela A and allow any order of groups up to the boundary at 94. Match the three M, N, T ages and month lengths. Count each order once regardless of how many fillings work. The last column requires 76, 82, 88, 94 with 70 absent. It can still be extended through 100 and then 105 to produce the requested first run. The records do not specify that extension.

| M age, N age, N ordinal | Short days | Head constraint | Fitting orders | Start at 23 | Start at 23 and possible run from 76 |
|---|---|---|---:|---:|---:|
| 2, 1, 1 | 148 | None | 44 | 16 | 4 |
| 2, 1, 1 | 148 | Same head in a three-head rotation | 0 | 0 | 0 |
| 5, 1, 1 | 148 | Same head in a three-head rotation | 3,168 | 448 | 112 |
| 2, 1, 1 | 147 or 148 | Same head in a three-head rotation | 3,168 | 448 | 112 |
| 2, 1, 2 | 148 | None | 55 | 28 | 0 |

With N at 65 the possible numbers of groups from M are 11, 12 or 13. A rigid three-head cycle can return to the same head only after 12 here. Seven groups of 148 days and five of at least 177 need 1,921 days. At M the first four months can use at most 119 days, since the fifth takes 30 and a sixth would take at least 29. With the primary readings this leaves at most 1,801 + 119 = 1,920 days. Choosing the other attested trial age for M or permitting shorter groups removes this obstruction.

**The fifth boundary is followed by a sixth.** Test N as ordinal 2 with age 1, or ordinal 1 with age 29. Either places its boundary at 64. In groups of five or six months, 24 can only be four sixes. We get 64, 70, 76, 82, 88. The sixth tying at T then forces **94**. This simultaneously extends the apparent five and puts the otherwise missing 70 immediately before 76. The [Copán manual, block 11](https://www.famsi.org/research/copan/monuments/CopanMonumentManualPart6.pdf#page=62) favors the first tying at N. [Grube’s later study](https://classicmayan.org/portal/doc/248), Fig. 11e and accompanying table, supports a young Moon. Ordinal 2 and the late age are stress tests. [All 168 combinations](results/five/glyph_controls.csv) · [Separate implementation](check_periods.py)

## Three ways to break the rescue

* **Panel 1.** The restored 9.14.15.0.0 and 5C put its boundary at −366, or 80 modulo 223, with either trial age 5 or 10. Only eight moons remain to T at 88, impossible even without A. [Thompson, p. 197](https://www.mesoweb.com/publications/Thompson/Thompson1950-Chapter8.pdf#page=17) supports the damaged date. That passage does not certify 5C. Grube discusses a five at Temple 11 under the rare head form of X-iii without specifying a panel in that passage. Coefficients 2 or 3 allow the four-record ordinal test plus this date.
* **Stela 12.** The restored 3C and tentative date put its start at 146, thirteen after A. The 223 calendar cannot partition that gap. C = 4 or 5 removes this objection. The date and C are too uncertain for a hard exclusion. Linden, Table 4, assigns a different date to Stela 12.
* **Panel 3.** A tentative 6C puts the last boundary 8 or 9 moons before 223 over ages 0–29. Testing a date 20 days earlier gives 9 or 10. Ten requires two fives, incompatible with a first six. This remains true without A. [Thompson, Fig. 54](https://www.mesoweb.com/publications/Thompson/Thompson1950-plates.pdf#page=106) distinguishes a written Long Count on the east doorway from the related date on another doorway. The earlier date is only a perturbation here. Villaseñor questions whether record 53 even contains a Lunar Series. His calculation 78 already finds a mismatch.

[All 3,024 variants](results/five/period_extra.csv) test each added record separately. Without A, arbitrary 358 and 405 group orders accommodate the tentative 6C at panel 3 throughout the age trials. Their unchanged prefixes still fail. A literal zero at N can remove the 358 modular obstruction in the four-record test. A zero requires a different indexing interpretation and is excluded from the ordinal day test. The four-moon obstruction at 405 is independent of N.

**What this can decide.** The most useful result is a falsification test for an uninterrupted ordinary calendar. The weaker assumptions restore many solutions. None of the monuments supplies the five warning instructions and two exclusions. The [solar replays](FIVES.md#compare-fixed-restarts) test a different use of a table. [Design history](FIVE_ADJACENT.md) · [Periods](FIVE_PERIODS.md) · [Stress test](FIVE_STRESS.md) · [Glyph test](FIVE_GLYPHS.md) · [Sources](FIVE_SOURCES.md)

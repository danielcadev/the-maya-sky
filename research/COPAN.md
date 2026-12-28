# The test at Copán

*The Maya Sky · 27 December 2026 · Exploratory lunar comparison*

[Try June 503](stations.html#case503) · [Compare restarts](stations.html#copan) · [All fourteen positions](ROLES.md) · [Sources](ROLE_SOURCES.md) · [Replication](ROLE_METHODS.md)

**A positive example survives a demanding test of the months and fails a test of the names.** A table beginning with the lunar eclipse of **25 June 503** at Copán can cover every local umbral opportunity in the following 405 lunations, including month 23. One of the three readings selected by the manuscript day labels also puts a local event at the start of each of its nine groups. It substitutes five positions for five others. The model gives **36 of 36 months** and **zero of 36 fixed day-name matches**. Its joint success does not recur in 1,018 later windows at Copán.

This is a counterexample to dismissing month 23 on the basis of its lunar timing alone. It also shows how a convincing sequence of months can suggest an unsupported historical date. No source checked ties a Dresden forecast to 503.

## 1 · Where the example comes from

[Iwaniszewski (2023), Tables 5–8, pp. 119–125](https://camjol.info/index.php/CE/article/download/17083/20356#page=9) compares grouped intervals in the manuscript and a modern reconstruction of lunar eclipses at Copán. His sample begins on 9 May 301 and ends on 20 May 802. He does not identify either date as a start of the surviving Dresden table. He draws on the NASA lunar catalog. This makes the published grouping a separate analytical choice on partly shared data. The comparison cannot certify that anyone saw an eclipse.

The [D53 calendar test](ROLES.md) leaves three sets of 55 positions at the chosen width after two local repairs. We derived these sets from first day names before comparing them with the grouped Copán series. The reference uses six or seven consecutive positions per group. Two alternatives allow five. The five-substitution reading replaces 106, 194, 241, 329 and 376 with **23, 158, 246, 293 and 381**. The six-substitution reading also replaces 59 with 111.

### Reconstructing the printed groups

Table 7 gives dates with the cumulative counts of six- and five-month steps. The numeric audit retains all 140 rows in order and uses the cumulative gaps. The sixes and fives agree in every row. The following observations limit the precision of a literal interpretation.

- The first two entries are 0 and 6 months. Both have zero five-month steps. Starting from the second, 138 intervals lead to the final total of 6,197 months. One 88-month gap advances two groups, omitting group 82.
- Two printed cumulative totals disagree with both independent sums. At 29 January 473 the printed 2,144 becomes 2,124. At 20 November 606 the printed 3,579 becomes 3,779. The joined dates agree with these values. Four printed dates differ by one day from the local day at greatest eclipse. The 53-month interval occurs 21 times in Table 7 and 22 times in the Table 8 total column.
- Of 139 representatives including month 6, 138 pass our primary local screen. The earliest qualifying member of a group agrees in **124** cases, the last in **16**. A singleton can count as both. Group 2 in the published excerpt includes months 76 and 94, and Table 7 selects 94. In group 3 the excerpt includes 111, 117, 129 and 135, and the table selects 111. A uniform earliest-member rule does not recover all choices.

[Printed values](data/roles/copan/table7.csv) · [Checks against dates](results/roles/endpoints_audit.csv) · [Counts](results/roles/endpoints_intervals.csv) · [First and last examples](results/roles/endpoints_early.csv) · [Rules for selecting a representative](results/roles/endpoints_choice.csv)

### How two matches reduce to one

Take the first member of each active run of six-month spacings. Treat the 405-month table as cyclic, including the run across its end. Compute the nine successive gaps. Allow any rotation. Compare with every nine-gap span of the published groups that has no missing step. This analysis was added after looking at earlier results.

| Reading | First positions in the cycle | Nine-gap matches in 121 spans | Distinct phases |
|---|---|---:|---:|
| Reference 55 | 29, 76, 117, 164, 211, 252, 299, 340, 387 | 0 | 0 |
| Swap five | 23, 76, 117, 158, 211, 246, 293, 340, 381 | 2 | 1 |
| Swap six | 23, 76, 111, 158, 211, 246, 293, 340, 381 | 0 | 0 |
| All 69 | 17, 76, 111, 152, 211, 246, 287, 340, 381 | 4 | 2 |

Only 34 spans sum to 405. The two matches for the five replacements are groups 57–66 and 58–67. Both give **2,500 months** from the first published date. The first calculation is 2,523 − 23. The next is 2,576 − 76. The corresponding lunar eclipse is 25 June 503. Nine matching intervals give ten endpoints and the windows share nine of them. Taking the last position of each run instead produces zero complete matches for the three 55-sets, despite identical counts of 41- and 47-month gaps. The all-69 pattern has four matches under either convention. These comparisons specify which parts of the printed sequence are informative.

[Gap patterns](results/roles/endpoints_patterns.csv) · [All rotations that fit](results/roles/case503_windows.csv) · [Subsequences](results/roles/endpoints_motifs.csv)

## 2 · What survives in June 503?

A lunar opportunity means that the Moon’s center clears the geometric horizon at one or more of five samples during a nominal partial or total umbral phase. We use JPL DE441 and the NASA estimate of Earth rotation. The date is the local mean solar day of greatest eclipse, even if a different instant passes the altitude test. A weather record, skyline model and evidence of attention are all absent.

| Reading | Local events covered | Occupied starts of groups | Warnings without a local match |
|---|---:|---:|---:|
| Reference 55 | 31/36 | 7/9 | 24 |
| Swap five | 36/36 | 9/9 | 19 |
| Swap six | 36/36 | 8/9 | 19 |
| All 69 | 36/36 | 5/9 | 33 |

Month 111 has no qualifying event in this example. The sixth substitution moves the beginning of one group from 117 to 111. That costs one group-start match while leaving the 36 hits unchanged. The timing at the five added months is especially informative.

| Month | Local date | Days since base | Figure 1 | Difference | Umbral magnitude |
|---:|---|---:|---:|---:|---:|
| 23 | 3 May 505 | 678 | 679 | −1 | 0.2892 |
| 158 | 2 April 516 | 4,665 | 4,666 | −1 | 0.7449 |
| 246 | 15 May 523 | 7,264 | 7,265 | −1 | 0.1526 |
| 293 | 3 March 527 | 8,652 | 8,652 | 0 | 0.8079 |
| 381 | 14 April 534 | 11,251 | 11,251 | 0 | 0.6397 |

The NASA [501–600 catalog](https://eclipse.gsfc.nasa.gov/LEcat5/LE0501-0600.html) dates month 23 to 4 May in dynamical time. The local label is the preceding day. Across the 36 covered events, 17 day counts are exact and 34 are within one day. Errors run from −2 to zero. Starting each three-day window two days before the Figure 1 count covers all 36. **The absolute names fail.** At correlation 584286 the start is 2 Lamat, and month 23 is 4 Cimi. The edited column starts on 1 Cimi and continues with 2 Manik and 3 Lamat. Having the same sign does not suffice. None of the 36 falls in its three-day series at 584286, 584285 or 584283. The common phase of the names makes these failures dependent.

The joint test passes in 35 of 45 settings at this particular epoch. The starting eclipse itself qualifies in 39. A greatest-only screen at 3° can lose month 76. These are sensitivity cases with shared data. [All local dates and conditions](results/roles/case503_dates.csv) · [Day residuals](results/roles/case503_days.csv) · [45 settings](results/roles/case503_settings.csv)

### How much freedom did we have?

Among 430 qualifying early lunar starts, the reference covers the whole following block in 53, the five-way swap in 33 and the six-way swap in 30. Each has **one** block with all nine starts occupied. Only the five-way swap meets both tests at once. This stronger condition was devised after seeing 503. A failure cannot rule out the historical use of a station. A warning could have been issued without a visible event.

| Selection constraint | Layouts considered | Origins with at least one joint match out of 430 | Layouts fitting June 503 |
|---|---:|---:|---:|
| Repaired names, three choices | 3 | 1 | 1 |
| Four labels open, contiguous runs of 5–7 | 158 | 2 | 7 |
| Runs of six or seven alone | 6,960 | 14 | 6 |
| Runs of five through seven alone | 1,008,270 | 23 | 245 |

Even without a local eclipse at the start, screening all 5,793 complete windows adds one more solution for the three repaired readings, the six-way swap at month 1,831. It is 669 months earlier than the 503 example. [Choice counts](results/roles/case503_control.csv) · [Every matching origin](results/roles/case503_matches.csv)

### Test on later centuries

We recorded a [transfer plan](LUNAR_TRANSFER_PROTOCOL.md) before acquiring the later local JPL lunar geometry. No hard date was learned from this later sample. We kept the same readings and repeated the two requirements at each qualifying start. The published example covers 301–802. The new check begins with the new moons of 803.

| Complete windows within | Eligible Copán starts | Reference | Swap five | Swap six |
|---|---:|---:|---:|---:|
| 301–May 802 | 430 | 0 | 1 | 0 |
| 803–1150 | 297 | 0 | 0 | 0 |
| 1151–1500 | 304 | 2 | 0 | 0 |
| 1501–1900 | 359 | 0 | 0 | 0 |
| 803–1900 including windows crossing the two internal boundaries | 1,018 | 2 | 0 | 0 |

The two later successes are **30 September 1186** and **1 November 1240**, with 34 and 33 events respectively. Their separation is **669 lunations**, three intervals of 223. Only 1240 fits a common three-day relative window. Neither fits the fixed names. The result at 503 also occurs at all four northern comparison sites. The five-substitution reading gives no later joint success there under the primary first-position screen. Chichén Itzá, Tulum and Cozumel add a reference example in 1027. The sites share the same eclipse geometry. An end-of-run comparison gives additional matches of the five-way swap at Chichén Itzá and Uxmal. **The choice of boundary matters.**

[Every period and site](results/roles/transfer_lunar_shapes.csv) · [Matching examples](results/roles/transfer_lunar_cases.csv) · [Topocentric heights](results/roles/transfer_lunar_sky.csv)

The presence of runs of five in natural data can be checked independently. Of 481 complete worldwide series of umbral events six lunations apart, 105 have five members. At Copán, nine of 223 complete local series in the early interval have five. The worldwide solar series include no five-member examples under the same spacing rule. These counts describe actual modeled events. The number of warning positions may follow a different rule. [Run lengths](results/roles/endpoints_runs.csv)


## 3 · A 23-month interval and the 23rd position

**The five 23-month intervals in Table 7 all span exactly 679 days** by the printed local dates and by the primary reconstruction. They are independent checks on the plausibility of the number. The pairs start at months 622, 4,343, 4,425, 5,012 and 5,094 relative to May 301. None begins at zero. Their preceding intervals are 53, 65, 59, 65 and 59. Thus the result cannot by itself attach an alert to the fourth column of D53a. [Inspect each pair](results/roles/endpoints_23.csv)

[Table 6, p. 121](https://camjol.info/index.php/CE/article/download/17083/20356#page=11) contains another interval of 23, between 20 August 305 and 1 July 307, **680** local days apart. Its first eclipse is shallow, with umbral magnitude 0.0342. Grouping removes this pair. Among all 430 local starts with a complete first block, 84 have an umbral opportunity at month 23. Of these 84 pairs, 54 span 679 days. Selecting grouped events changes which pairs survive. [All pairs](results/roles/copan_23.csv) · [Lag distribution](results/roles/copan_lags.csv)

From the published initial date the total lunar eclipse at month 23 occurred on 19 March 303, exactly 679 local days later. Its highest sampled altitude at Copán is −13.02°. It fails every one of the 45 screens. The other five members of the linked group pass the primary screen. The positions are **111, 158, 246, 293 and 381**. The first 405 months have 26 local opportunities, including 20 at the reference 55 and one at unlisted month 205.

The same five and no other connectors occur twice among 430 starts. The second is 11 June 355, again 669 months later. Relaxing the definition to at least five of the six with none of the other eight gives 17 windows. All six occur in five windows, possibly with others. The lunar eclipse at 7 April 312 gives all six with none of the other eight. For a structured control take every triple of nonoverlapping 88-month pairs drawn from the 69 slots. Of 12,085 triples, 651 have five or more hits at the initial date and **7,160** achieve five or more in at least 30 windows, the count for our six. The narrow pattern is retrospective. The broader recurrence is common. [Initial positions](results/roles/copan_connectors.csv) · [Starts and patterns](results/roles/copan_origins.csv) · [Thresholds](results/roles/copan_windows.csv) · [Structured control](results/roles/copan_link_controls.csv)

### Disagreements with the printed examples

The Table 6 match uses a date within one day of the catalog, then the printed cumulative count if the date fails. This identifies 27 unique eclipses.

- 11 August 314 repeats the preceding total of 158. The corresponding date gives month 164 and a six-month gap. The printed gap is twelve. A row printed 14 December 317 corresponds to 4 December locally, consistent with month 205 and Table 7. The six-month count printed as 5 at 16 February 333 would have to be 58.
- Twenty-five of 27 pass our local screen. Months 146 and 276 have highest sampled altitudes of −11.99° and −10.42°. Three additional events pass at 299, 311 and 346. These are discrepancies between rules and available data. The original complete list and its visibility decisions were unavailable.
- [Iwaniszewski (2025), Table 2 and accompanying text](https://revistas.unlp.edu.ar/cosmovisiones/article/download/16911/19149/90812#page=7) gives 285 events, 168 links, 71 families and 48 isolated events for the early interval. For disjoint chains counted strictly inside one sample, events equal links plus nontrivial chains plus isolated events. The sum would be 287. The discussion distinguishes 69 families that do not continue past 600. Counting only those would give 285. The handling of chains across the boundary matters.
- For the nominal start through the end of 600 we get **283, 166, 70, 47** with the NASA rotation, or **284, 168, 69, 47** with S5. A literal 2 September 600 cutoff omits the 28 September event and reduces the number of isolated eclipses by one. Our comparison does not reproduce the exact published distribution.

[Table 6 join](results/roles/copan_table6.csv) · [Sensitivity](results/roles/copan_coverage.csv) · [Family accounting](results/roles/copan_families.csv)

## 4 · The three restart rules on identical indices

Count 2,491 lunations from January 601 through the new moon before the May 802 lunar eclipse. A lunar event is assigned to the index of its preceding new moon. The solar control uses the new moon itself at Copán. Keep old lists active to month 405. A row shows **hits / distinct warning months**. The May 301 start and initial projection were inspected before the broader controls. The late target sample is a temporal separation, with retrospective selection.

| Start and positions | Target | 223 | 358 | 405 |
|---|---|---:|---:|---:|
| 301, reference 55 | 179 local lunar opportunities | 178 / 347 | 114 / 341 | 1 / 337 |
| 301, reference 55 | 71 local solar opportunities | 20 / 347 | 63 / 341 | 35 / 337 |
| 301, reference 55 | 56 published group representatives | 56 / 347 | 14 / 341 | 0 / 337 |
| 503, reference 55 | 179 local lunar opportunities | 177 / 347 | 144 / 341 | 79 / 338 |
| 503, swap five | 179 local lunar opportunities | 170 / 335 | 159 / 334 | 97 / 339 |
| 503, swap five | 71 local solar opportunities | 15 / 335 | 35 / 334 | 64 / 339 |
| 503, swap five | 56 published group representatives | 54 / 335 | 38 / 334 | 14 / 339 |

All 56 later published representatives pass the local model. They are a selected part of the 179. The remaining warnings in that row have unknown standing as false alarms. At the May 301 origin, 223 beats both fixed alternatives on lunar hits and hits per warning across all 16,384 paired additions. Fixed 358 beats both on the solar target from this same index. Shifting the origin one month earlier relative to the unchanged lunar target gives **0, 18, 157** hits in rule order. Shifting both the origin and all targets equally would cancel.

[Three initial examples](results/roles/copan_projection.csv) · [All additions](results/roles/copan_masks.csv) · [Month offsets](results/roles/copan_alignment.csv) · [Published endpoints](results/roles/endpoints_forecasts.csv) · [503 comparison](results/roles/case503_transfer.csv)

### Why month 65 is worth checking

The sole lunar omission for fixed 223 from May 301 is **29 May 793** locally, 30 May in dynamical time. Among the fourteen additions only 65 can recover it. This costs eleven extra warnings and gives 179/358. The previous start is 25 February 788. The local gap of 1,920 days is one more than Figure 1, as with the earlier solar example from 1043 to September 1048. The gap occurs in 36 of 99 complete-window pairs at lag 65.

A further 23 months lead to 8 April 795. The full 88-month span is 2,599 days. In the 269 local links of 88 months, 55 have a qualifying middle event at 65, and 14 split into precisely 1,920 plus 679 days. This repeated pattern weakens the inference from the single 793 case. Under the 790 convention, 29 May 793 is 13 Kan. It fails both the unedited and edited three-day sequences. The 793 event is absent from the grouped endpoints, explaining the perfect 56/56 despite the lunar omission.

[Individual additions](results/roles/copan_added.csv) · [Day pairs with a flag for complete follow-up](results/roles/copan_day_pairs.csv) · [The 88-month splits](results/roles/endpoints_split88.csv)

### Change the origin before declaring a winner

There are 3,302 candidate origin indices whose entire first block precedes 601. The 250 early lunar starts, the 83 solar starts and the 75 published group representatives are different subsets. In order of more hits for 223, ties, more for 358, the reference comparison gives the following counts.

| Origins and target | 223 | Tie | 358 |
|---|---:|---:|---:|
| Lunar starts, lunar target | 109 | 1 | 140 |
| Solar starts, solar target | 34 | 2 | 47 |
| Published grouped origins, later printed groups | 11 | 1 | 63 |

For the 250 lunar origins the number where 223 wins on hits ranges from 99 to 125 as the shared additions vary. Only 107 of 250 give it more hits and a higher rate with the 55. Holding fixed 301 is a consequential decision. A lunar interpretation does not select 223 automatically. [All early origins](results/roles/copan_all_origins.csv) · [Comparison grid](results/roles/copan_compare.csv) · [Sensitivity to 16,384 choices](results/roles/copan_sensitivity.csv) · [Printed subset](results/roles/endpoints_compare.csv)

### Project the same 503 reading farther

| Lunar target from 503 with the five substitutions | 223 | 358 | 405 |
|---|---:|---:|---:|
| 601–May 802, 179 events | 170 / 335 | 159 / 334 | 97 / 339 |
| 803–1150, 327 events | 193 / 578 | 295 / 577 | 26 / 583 |
| 1151–1500, 332 events | 76 / 583 | 281 / 581 | 0 / 589 |
| 1501–1900, 386 events | 0 / 665 | 329 / 664 | 0 / 670 |

Long extrapolations magnify small phase differences. Across the same 250 early lunar starts using the reference reading, 358 beats 223 on hits in 191, 219 and 250 starts in the last three periods respectively. The later centuries stress the arithmetic. They supply no evidence that this schedule continued in use. [All later scores](results/roles/transfer_lunar_scores.csv) · [Paired origin counts](results/roles/transfer_lunar_comparison.csv)

## What this test can settle

The 679-day count is compatible with multiple independently tabulated intervals. A coherent 55-position model using month 23 exists. The assignment of the month to a historical warning remains unresolved. A useful discriminator would specify **which member of each six-month run a scribe singled out** or whether five selected members could suffice. The first and last rules produce different apparent confirmations on the same sky. Any new documentary evidence should be classified before matching more dates.

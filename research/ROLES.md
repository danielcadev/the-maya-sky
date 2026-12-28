# Which of the fourteen stations could have been warnings?

**Follow-up.** The [five-warning study](FIVES.md) tests the two shorter runs, a competing calendar at Copán, the Madrid precedent and fixed restarts from two additional origins. [Try the new viewer](five.html).

*The Maya Sky · Dresden Codex, D51–58 · 27 December 2026 · Exploratory study*

[Illustrated brief](Stations-Brief.pdf) · [Interactive experiment](stations.html) · [Test without prescribing 55](CAPACITY.md) · [Independent lunar comparison](COPAN.md) · [Fourteen rows of data](results/roles/station_index.csv) · [Sources and readings](ROLE_SOURCES.md) · [Methods and replication](ROLE_METHODS.md) · [Earlier question](NEXT_TEST.md)

**The number at D53a is recoverable much more confidently than its use.** The neighbors of column 4 give 679 days, or month 23. Its day name supports that correction. Whether the position signaled an eclipse depends on how the table was used. I found no independently dated advance warning tied to any of the fourteen positions in the sources checked.

**The decisive comparison is on one page.** Under a single 23.55-day window around the nodes, the first named days at months **23** and **241** cannot both be warnings. The reference reconstruction keeps 241. Two alternative readings keep 23 and drop 241. All three fit a test based on the day names, after filling two damaged labels from adjacent columns. Only the reference reading also retains groups of six or seven consecutive positions. A modern observer cannot resolve these alternatives just by counting how many eclipses occur.

**A correction at month 65 can be recovered without the eclipse.** Of 62 readable gaps between adjacent first dates, the only two outside 148, 177 or 178 days surround the same column. Both are 47 days modulo 260. Trying one change at any of the 69 columns gives one solution under the three ordinary steps. It recovers Guthe’s 6 Cimi at 65. [Proof and alternative steps](CAPACITY.md#can-the-first-names-alone-recover-the-proposed-repair) · [Check the calculation](check_rows.py)

**The proposed 1048 warning has a direct consequence.** If month 65 was active from 1043, the same fixed window cannot also use 23. Their minimum spread is 26.83658 days with the correction to 6 Cimi. More generally, all 45 pairs across two groups of connectors fail even at 25.55 days under Guthe’s edited names. Setting aside 65 and 111 leaves 32 clear exclusions. [See the two groups and proof](CAPACITY.md).

**The restart comparison is more stable at 55 positions.** Over 1151–1500, with older tables retained, fixed 358 covers more local solar eclipses and has more hits per warning than fixed 223 or fixed 405 from both preferred starts, in every one of 16,384 shared ways to add the fourteen positions. It also wins across all 1,708 sets of 55 that fit our unedited day-label test. The result concerns three fixed rules. Mixed rules and a recalculated 405-month rule can match or exceed fixed 358. When the window can produce shorter lists, even the fixed comparison has reversals.

**A specific counterexample comes from Copán.** Two overlapping sequences in Iwaniszewski’s grouped lunar data lead to the same candidate start, 25 June 503. The five substitutions cover all 36 umbral opportunities and all nine group starts in that window. None of the 36 dates matches the fixed series of names. In 1,018 later windows only the reference repeats the joint coverage test, twice at a separation of 669 months. [Check the 503 case](COPAN.md) or [change the reading](stations.html#case503).

## 1 · Read D53 before choosing a year

Use the [SLUB page](https://digital.slub-dresden.de/id280742827/56) and [Förstemann facsimile, PDF p. 8](https://www.famsi.org/mayawriting/codices/pdf/5_dresden_fors_schele_pp46-59.pdf#page=8). In the upper register, find the first column to the right of the first picture. Station numbers here are **elapsed lunations**. Column 4 is month 23. Column 23 is month 135.

| Observation or calculation | Result | What it tells us |
|---|---|---|
| Upper numeral as transcribed | 1.15.14 = 360 + 15 × 20 + 14 = 674 | A bar of five is absent relative to the proposed correction. |
| Previous cumulative count plus current step | 502 + 177 = 679 | The lower number is 8.17. |
| Following count less its step | 856 − 177 = 679 | The right neighbor gives the same restoration. |
| First named days | 6 Muluc → 1 Cimi → 9 Akbal | The two increments of 177 days work modulo 260. From 11 Manik, 674 gives 9 Imix and 679 gives 1 Cimi. |
| First position after a picture | Month 23 pairs with 111, 88 months later | An organizational link is visible. Its role remains open. |

[Guthe (1921), Table II and p. 8](https://www.gutenberg.org/files/42346/42346-h/42346-h.htm#table_2) already gives the missing-bar explanation. The [register audit](results/roles/register.csv) keeps the facsimile readings, unedited and edited counts, day names, and modern reconstruction separate.

### An epoch-free comparison with the lower register

The first name at column 41 on D53b is 4 Kan. Starting from 1 Cimi, the difference must be 3 modulo 13 and 18 modulo 20, hence **198 modulo 260**. If each column stands one half eclipse year after its predecessor, the two relevant instants along the node sequence are 37 × 173.30906 = 6,412.43522 days apart. The closest permissible day gap is 198 + 24 × 260 = 6,438. The discrepancy is therefore **25.56478 days**.

A movable window of ±11.775 days has a full width of 23.55 days. Moving its center cannot accommodate both positions. This argument uses neither the transcribed 674 nor the restored 679, a Long Count correlation, an eclipse catalog, a table start, or the classification in Figure 1. It **does** assume one nodal step per column, a common window, and a common rule for using each column’s first day. The window comes from [Justeson and Lowry (2025)](https://doi.org/10.1126/sciadv.adt9039). It models selection. Partial eclipses can occur outside its limits.

Let different columns use different days of the three-day series. The maximum change in a pairwise difference is two days. At 173.30906 the gap still exceeds 25.55 by just 0.01478 day. At the rounded 173.31, the gap becomes 25.53 and passes. The strict first-day result survives rounding. A result relying on that last fraction of a day deserves little weight. [Try the width and spacing controls](stations.html#calendar) or run `python3 -B check_d53.py`.

## 2 · Let the names select the positions

Each first named day supplies an ordinal on a 260-day circle. Subtract its column number times the mean node spacing. Count every way in which **55 of 69** adjusted positions can lie inside one 23.55-day arc. Its location is free. Unselected positions may fall inside the arc. A partly unknown label imposes no additional restriction here. The model size comes from the literature.

Two local repairs matter. At column 18, 13 Ahau plus the recorded 177 gives **8 Caban**, preserving the coefficient 8. At column 19, 8 Ik in column 20 less its recorded 177 gives **13 Chicchan**, preserving the sign. The intervening 148 links those two answers. These are inferences from the manuscript. The calculation has no solar targets.

| First labels used | All compatible sets of 55 | Include 23 | Regular groups | Regular with 23 | Groups of 5–7 | Of those with 23 |
|---|---:|---:|---:|---:|---:|---:|
| Guthe, four incomplete labels left open | 1,708 | 1,540 | 4 | 0 | 158 | 108 |
| Restore only column 19 | 113 | 109 | 1 | 0 | 33 | 29 |
| Restore columns 18 and 19 | 3 | 2 | 1 | 0 | 3 | 2 |
| Guthe’s full edit | 3 | 2 | 1 | 0 | 3 | 2 |

Regular means one consecutive run of six positions in eight of the nine groups separated by five-month steps, and seven in the remaining group. The group 211, 217, 223, 229, 235, 241 has only six available positions. Regularity thus forces 241. A second compulsory position is 117. The two give simple [pairwise checks for all fourteen](results/roles/band_pairs.csv). When the four incomplete labels are left open, the only three alternatives to the regular reference set put 111 in place of 147, 340 or 376. Leaving the **disputed but legible** label at 65 open as well admits twelve regular sets, involving 65 or 111. Its edited name misses the test against 117 by just 0.23154 day.

A second test asks for the largest selection possible without setting its size. After the two local repairs the maximum is exactly 55. The first feasible width is 23.14564 days, and admitting 56 takes 23.78154 days. The same maximum appears after the full edit. With four incomplete labels left free, the maximum is 57. The 148-day link and the two surviving components alone recover the names at 106 and 111. At 35 and 41 the lower step would instead reduce capacity to 53. The upper difference agrees with the flanking dates and retains 55. In either case two of the three largest lists contain 23. [Compare both registers](CAPACITY.md#4--a-second-way-to-restore-the-missing-dates) · [Limits for every position](results/roles/capacity_positions.csv)

### The two alternatives that put 23 back

| Reading | Add to the reference set | Remove | Consecutive group sizes | Minimum span |
|---|---|---|---|---:|
| Reference | — | — | 6 6 6 6 6 6 6 7 6 | 23.25402 d |
| Swap five | 23, 158, 246, 293, 381 | 106, 194, 241, 329, 376 | 7 5 6 6 5 7 6 6 7 | 23.14564 d |
| Swap six | 23, 111, 158, 246, 293, 381 | 59, 106, 194, 241, 329, 376 | 6 5 7 6 5 7 6 6 7 | 23.14564 d |

All three have thirteen internal 17-month pairs of 502 days. Both the reference and the six-way swap preserve uniform status within all 22 complete 135-month triples. The distinctive issue is whether a five-position run was allowed. The six-way swap here differs from exchanging two complete triples in the regular-group experiment and from adding six without dropping anything.

[All spans and memberships](results/roles/band_limits.csv) · [Relaxed grouping](results/roles/band_relaxation.csv) · [Three solutions](results/roles/band_alternatives.csv) · [Forecasts across the feasible sets](results/roles/band_comparison.csv)

## 3 · What can be said about each of the fourteen?

The published reference marks 55 positions as intended and 14 as connecting. All 69 are present in the reconstruction. The six with an 88-month partner within the written table coincide with the six connecting positions that the 2025 paper says could enter the nodal window after two 405-month shifts. The prior [lunar reconstruction by Iwaniszewski](https://revistas.unlp.edu.ar/cosmovisiones/article/download/16911/19149/90812#page=6) uses the pairs for another purpose. Both analyses work with the same calendar. Neither is an independent historical record of a warning.

The last three columns give **extra local hits from adding just the indicated month**, in start order 1083 / 1116, against the reference 55 in 1151–1500. Each addition costs 19–20 new warnings for 223, 12–13 for 358 and 10–11 for 405. **Pairs** counts distinct pairs of solar eclipses separated by that lag at the same northern site in 301–1900, with no assumed epoch. Multiple sites count once. The count includes pairs across period boundaries. All fourteen lags are physically possible in this sample.

| Month | Page · column | Relation to image | 88 partner | Pairs | +223 | +358 | +405 |
|---:|---|---|---:|---:|---:|---:|---:|
| 17 | D53a · 3 | Before 1 | — | 33 | 0 / 0 | 0 / 0 | 1 / 1 |
| **23** | **D53a · 4** | **After 1** | **111** | **20** | **0 / 0** | **0 / 1** | **2 / 2** |
| 65 | D54a · 11 | Interior | — | 71 | 8 / 2 | 0 / 0 | 0 / 0 |
| 71 | D54a · 12 | Interior | — | 1 | 2 / 1 | 0 / 0 | 0 / 0 |
| 111 | D56a · 19 | Before 3 | 23 | 71 | 0 / 0 | 0 / 0 | 3 / 3 |
| 152 | D57a · 26 | Before 4 | — | 9 | 0 / 0 | 0 / 0 | 2 / 2 |
| 158 | D58a · 27 | After 4 | 246 | 54 | 0 / 0 | 0 / 0 | 3 / 3 |
| 200 | D51b · 34 | Interior | — | 28 | 0 / 3 | 2 / 1 | 0 / 0 |
| 206 | D51b · 35 | Interior | — | 14 | 4 / 0 | 0 / 0 | 0 / 0 |
| 246 | D53b · 42 | Before 6 | 158 | 10 | 0 / 0 | 0 / 0 | 1 / 1 |
| 287 | D54b · 49 | Before 7 | — | 37 | 0 / 0 | 0 / 0 | 2 / 2 |
| 293 | D54b · 50 | After 7 | 381 | 14 | 0 / 0 | 0 / 0 | 2 / 2 |
| 335 | D55b · 57 | Interior | — | 57 | 9 / 2 | 0 / 0 | 0 / 0 |
| 381 | D57b · 65 | Before 9 | 293 | 38 | 0 / 0 | 0 / 1 | 1 / 1 |

[Exact costs, day readings and candidate dates](results/roles/station_index.csv) · [Same-site pairs](results/roles/solar_pairs.csv) · [Changed warnings](results/roles/changes.csv)

**Where to look first.** For changing roles on repetition, start with 158, 293 and 381, then 23, 111 and 246. Their candidacy has a published explanation and depends on the assumed day count. For a challenge to a fixed solar reading, prioritize the disputed sign at 65 and the damaged coefficient at 111. For a test of extra local coverage under fixed 358, 200 adds the only gains independent of the 23/381 duplication. The remaining positions have no positive assignment from this evidence. These priorities reflect different questions. None assigns a probability to an ancient warning.

## 4 · Separate a date, a position and an issuer

**Correction to the preliminary count.** Starting in 1043, 1076, 1083 or 1116, take the initial 405 months and the next two blocks. Four starts × three blocks × fourteen positions give 168 assignments. Removing duplicate starts leaves 112 distinct **position–lunation** pairs, but only **103 distinct lunations**. Nine coincidences cross station numbers. For example, 1076 + 111 months and 1083 + 23 months both point to 26 February 1085. See [the grouped list](results/roles/regional.csv) and [the unmerged assignments](results/roles/successor_sky.csv).

Of the 103, 83 have a solar eclipse somewhere on Earth. Only two are geometrically possible inside the broad regional screen used here. Both also reach the four-site sample. Month 23 has eight distinct dates, all global eclipses and **zero** regional opportunities in these blocks. This test spans only the first three blocks. The later scoring window asks a different question.

| Date of greatest eclipse | Where the match comes from | Independent limit on interpretation |
|---|---|---|
| [10 September 1048](https://eclipse.gsfc.nasa.gov/SEcat5/SE1001-1100.html) | Month 65 from 9 June 1043, no restart needed. All three rules agree here if 65 is active. Peak four-site coverage about 45.34%. | The written first name at 65 is 6 Cib. The elapsed counts from either side imply 6 Cimi. An eclipse does not resolve which label was used. |
| [22 April 1194](https://eclipse.gsfc.nasa.gov/SEcat5/SE1101-1200.html) | From 1116, month 158 in the second successor. The four-site maximum is about 47.02%. | With the same start, 358 already covers it at 252 and 223 at 76 or 299. Extending the 405 search to earlier starts also supplies month 246. |
| [7 March 1494](https://eclipse.gsfc.nasa.gov/SEcat5/SE1401-1500.html) | A later check. From 1116, this is the only extra four-site hit of 23 under fixed 358. The same warning can come from 381. | The maximum is 20.05%. It falls below 25% even in the broader geographical screen. |

### Why an overlap prevents attribution

If a 405-month table remains active when the next begins after 358 months, the older table’s month **381 = 358 + 23** coincides with the newer table’s month 23. At 223 the corresponding equality is **246 = 223 + 23**. In the Figure 1 day counts these also hold as 10,572 + 679 = 11,251 and 6,586 + 679 = 7,265. The equality for 358 differs by two days in the printed Figure 7 variant. The other 223-month duplication, 158 with 381, misses by one day in Figure 1. [Inspect the clocks](results/roles/day_aliases.csv).

Consequently, the 16,384 readings give only 8,192 distinct periodic warning schedules with 358 and 4,096 with 223. Fixed 405 gives all 16,384. These equalities refer to the continuing cycle. At the initial boundary the older table might not exist. Retiring an older table at restart or 18 months later removes the specific 23/381 overlap.

In mixed cycles 23 coincides with 381 at four restarts and with 246 at the other. Adding 23 alone versus 381 alone changes two residues per 1,655 months. **No four-site eclipse in 356–1500 distinguishes those readings in any of the five phases from either primary start.** Across all 171 distinct differing months, the broader rectangle permits just one eclipse, 21 November 401, below 25% and in a backward projection. [Periods](results/roles/distinguish23.csv) · [Regional outcomes](results/roles/regional.csv)

For 1116 and fixed 358, September 1048 requires 241 in the backward projection. March 1494 requires 23 or 381. Their spreads from 241 are 25.56478 and 25.41744 days respectively. **A common 23.55-day selection window cannot supply both** even if all 69 positions are candidates. This incompatibility is conditional on an unchanged template. It gives a possible test if independent evidence of both dated warnings were ever found. [Other rules](results/roles/band_1494.csv)

### A second check using Santa Elena Poco Uinic

Carry 5 Cib from the [790 inscription](https://mayadecipherment.com/2024/04/05/the-solar-eclipse-record-from-santa-elena-poco-uinic/) forward by a continuous local civil-day count. Compare against a three-day series inferred from the first name in each column. This intentionally strict check presumes the names stay unchanged. It is separate from the free-phase test above.

- **23.** Of seven distinct local events at that position under the forward fixed rules through 1500, none matches 1 Cimi through 3 Lamat. Shifting the day index by +1 or +3 makes four or six match. The 1494 projection is 13 Imix, far outside the series.
- **65.** The unedited start matches none of 22. Guthe reports a coherent three-day series with 7 Caban in the middle. Moving the entire sequence by 130 days to start at 6 Cimi admits 1048 at 7 Manik. The interval between local event dates is 1,920 days, one above 1,919.
- **158 and 246.** For 1194, the projected 9 Eb matches 246. It is one day early for 158, whose series starts 10 Ben. At +1 both fit. The 246 attribution requires looking beyond the initial three blocks. The day count from the 1181 event to 1194 is exactly 4,666 at the common sites.
- **293.** Five of seven match unedited. All five are spaced by the recurrent 405-month sequence from the same line of starts. They cannot be treated as five independent confirmations.

The chosen 790 convention corresponds here to correlation 584286. The other two use 584285 and 584283. This exercise cannot decide a correlation or rule out recalculated names. [Individual dates](results/roles/day_signs.csv) · [All fourteen summaries](results/roles/day_sign_summary.csv)

## 5 · Compare restarts on the same sky

The main target is 127 distinct solar eclipse lunations in 1151–1500, counted by UT new moon. Require any modeled disk overlap at Chichén Itzá, Uxmal, Tulum or Cozumel with solar center at least 3° high. Use DE441 and the S5 Earth-rotation estimate. Keep old tables through month 405, count each warned lunation once and use the same active positions for all rules. Calendar labels for eclipse dates are Julian for these cases.

Each entry is **hits / distinct warnings**. For example, 123 / 593 means four misses and 470 warnings without this local target. A warning can coincide with an eclipse elsewhere. Whether such a warning would have been considered mistaken is unknown.

| Active reading | 223 from 1083 | 358 from 1083 | 405 from 1083 | 223 from 1116 | 358 from 1116 | 405 from 1116 |
|---|---:|---:|---:|---:|---:|---:|
| 55 reference | 95 / 602 | **123 / 593** | 80 / 588 | 112 / 602 | **122 / 594** | 80 / 588 |
| Use 23 for 376 | 93 / 603 | 122 / 593 | 82 / 588 | 103 / 603 | 123 / 594 | 82 / 588 |
| Swap five by day names | 74 / 582 | 119 / 581 | 89 / 588 | 93 / 584 | 122 / 581 | 89 / 588 |
| Swap six by day names | 74 / 601 | 118 / 581 | 92 / 588 | 93 / 603 | 121 / 581 | 92 / 588 |
| Add the six linked positions | 95 / 679 | 123 / 653 | 92 / 652 | 112 / 680 | 123 / 654 | 92 / 652 |
| All 69 | 118 / 834 | 125 / 750 | 97 / 738 | 120 / 836 | 124 / 750 | 97 / 738 |

[Scores and rates](results/roles/scores.csv) · [All shared additions](results/roles/all_masks.csv) · [Contrasts](results/roles/paired.csv) · [What happens when readings differ](results/roles/cross_readings.csv)

- **What survives.** In the 16,384 paired additions, the smallest hit advantage of 358 over 223 is five from 1083 and three from 1116. Over 405 it is 26 for both. The rate is higher throughout. In 1501–1900, a numerical transfer using NASA geometry, 358 with 55 positions covers 144 of 146, 223 covers 41 or 58, and 405 covers seven. This later interval is a model stress test.
- **What changes.** Giving each rule its own reading can reverse the rate comparison with 223. Allowing deletions under group shape alone lets 223 beat 358 on hits in 55 of 6,960 cases from 1083 and 340 from 1116. The 358 rate is still higher in all those cases. The worldwide target, earlier retirement combined with area cutoffs, and different templates deserve separate results. [Group controls](results/roles/group_scores.csv)
- **The six linked positions help 405 most.** They add 12 hits for 64 extra warnings. Only 13 of 3,003 equal-sized choices have more hits. Forty-four tie, including this choice. For 358 they add zero or one for 60 warnings. For 223 they add none. These are comparisons of dependent choices on a known sample.
- **The mixed alternative is competitive.** Repeating four 358s and one 223 with 55 positions gives 122–124 / 594 from 1083 and 123 / 595 from 1116. M4 with 69 from 1116 reaches 127 / 763. The eight previously diagnostic residues persist in every additive reading, although the number of variable residues now ranges from eight to 72. With all 69 it is 40. Replacing 376 with 23, or applying either day-name swap, retains only four of the original eight. [Phase changes](results/roles/phase_residues.csv)
- **Changing roles alone has a ceiling.** No reassignment of the 69 listed positions can lift 405 above 97 in this sample. Choosing the nearest 55 to a mean node each block gives 97 / 589 or 590. Allowing all 405 months gives 122 / 589 and 123 / 590. This modern control introduces new positions. It is a live alternative to inferring a historical restart from accuracy alone. [Recalculated schedules](results/roles/recalculated.csv)

### What changes if the length is free?

Let every complete name inside the movable window be active, require the hypothetical base day 11 Manik inside it, and leave 35 and 41 free. The two local repairs yield 268 lists, of which 36 contain 53–55 positions. Fixed 358 beats both rivals on both measures at both starts for all 36, and in 115 of the 268 overall. A 50-position list gives 405 a 95–94 advantage over 358 from 1083. A 45-position example gives 223 a 114–103 advantage from 1116. Both also reverse the hit rate. Even though all 116 lists containing 23 favor 358 over 223 at both starts, 405 remains competitive on some of those lists. [Change the list length](stations.html#phase) · [Check the assumptions and counterexamples](CAPACITY.md)

### Geography and the threshold for noticing an eclipse

At 25% area the 358 reference already covers all 80 four-site events. Enlarge the domain to 14–21° N, 86–94° W, including water, solar center ≥0°, and a continuous S5 ±300 second sensitivity interval for ΔT. At least one location and rotation must work for each event. The resulting set allows different locations and rotations for different events.

Out of 822 global eclipses the envelope admits 161 with any overlap, 101 at 25% and 78 at 50%. At 25%, **358 and all five mixed schedules cover all 101** from either preferred start with the 55 reference positions. Fixed 223 covers 80 or 93 and fixed 405 covers 62. Adding a connecting station cannot improve perfect coverage. A separate 56-setting DE441 check recovered the same event sets. The [technical audit](ROLE_METHODS.md) reports two individual grazing disagreements. Area is a geometric screen. Weather, attention, sight lines and detection by people remain unobserved. [Regional comparison](results/roles/sweep.csv) · [Independent event checks](results/roles/check_grid.csv)

## 6 · Can a pair of warnings rule out a history?

The [earlier test](NEXT_TEST.md) identified three dates in conflict with 1048 on the reference reading, for any sequence of 223 and 358. It also found that adding **any one** connector could rescue February 919 with September 1048. Requiring four dates at once changes the answer. The following are conditional experiments with possible targets. All three earlier events cover less than 25% at the four sites.

### Keep the 55 and allow additions

For 3 February 919, 7 March 973, 23 December 976 and 10 September 1048, require a single path. Allow any order of 223 and 358, retain older tables, start anywhere, and ignore the day labels for now. Exactly eleven inclusion-minimal additions work.

- Any one of 71, 200, 206 or 335 suffices. Each belongs to a 503-day pair in the reference reconstruction.
- The other minimal solutions are the pairs (111, 158), (17, 287), (111, 287), **(23, 293)**, (65, 293), (246, 293) and (111, 381). Month 23 alone fails.
- Requiring a start in 1083 leaves (23, 293), (246, 293), (111, 158) and (111, 381). Requiring 1116 admits those four and (17, 287) and (111, 287).

[Solutions](results/roles/joint.csv) · [Witness paths](results/roles/joint_witnesses.csv) · [Named readings with replacements](results/roles/joint_variants.csv)

### Drop the 55 and require a common day window instead

The most informative pair is **7 March 973 and 10 September 1048**, separated by 934 lunations. If the two issuing positions are x and y, any combination of long and short restarts must satisfy

`934 = 358L + 223S + y − x`.

The gap exceeds the maximum separation of two positions in one table. Count each tuple of step counts and endpoints once, regardless of order. Use all 69 positions. No assumed start, phase, ratio of step types, count of active positions, or picture boundary enters the test.

1. There are 55 assignments. All 49 with two complete first labels exceed 23.55 days. The six still open involve month 106 or 111.
2. Filling just those two missing components as in section 2 makes the minimum span **24.41744 days**. None passes. The full Guthe edit gives the same minimum.
3. Widen the window by one day to 24.55. Three solutions return, all with three 358-month steps. The issuing positions are 152 → 12, 211 → 71 and 246 → 106. Rounding the node spacing to 173.31 makes seven solutions at this width.
4. With the two repairs, all four dates together also fail at 23.55. At 24.55 a free start permits eight distinct station tuples, a required 1116 start permits four and a required 1083 start permits none. A free 405 cycle can cover all four at 23.55. Neither preferred 405 anchor can.

**What breaks this inference?** The minimum uses the standard mapping from columns to lunations. Reconstruct the months from the lower step register alone and column 41 moves to 242. Now 84 of 113 assignments survive, including 80 with both labels known. Even requiring the restart positions to appear in that alternative table leaves 25 of 28 possible. A one-month change at column 26 alone reopens six assignments. Calendar consistency favors the standard mapping, but the answer is not invariant.

**How unusual is this?** For the 402 four-site opportunities in 356–1500 there are 80,601 pairs. The reference 55 rule excludes 63. Allowing all positions and leaving the four incomplete labels free excludes zero. With the two local repairs and a common window, 29 fail at 23.55, nine at 24.55, two at 25.55 and none at 30. Each pair gets its own most favorable history. No pair fails at 23.55 among the 31,125 pairs with both events reaching 25%, or within either published retrospective list. In the four-site sensitivity grid, the March 973 eclipse covers only **0.43–1.96%** of the Sun. There is no basis here for assuming such an event was noticed, much less predicted.

[All 934-month assignments and controls](results/roles/band_1048.csv) · [Alternate readings](results/roles/band_mapping.csv) · [All pairs](results/roles/band_census.csv) · [Failed pairs](results/roles/band_exclusions.csv) · [Four-date test](results/roles/band_joint.csv) · [Short independent computation](check_d53.py)

## 7 · What could this project contribute?

The manuscript restoration, the 88-month families, 135-month divisions, proposed successor roles and the idea of mixed restarts all have precedents. The [source audit](ROLE_SOURCES.md) compares them explicitly. I did not find this exact combination of two-register tests, overlapping issuers, all-subset comparisons and counterexamples in the sources checked. That is a candidate contribution, with no claim of priority.

**Priority question.** Is there evidence external to these eclipse matches that a five-position run could occur in the six-month sequences, or that an earlier table remained active at least 23 months beyond a restart? The former distinguishes the reference reading from the two day-name alternatives. The latter governs whether a late warning can ever separate 23 from 381 or 246.

A useful new witness would be an independently dated instruction assigning a warning to a specific column, a parallel table specifying how long to keep the old list, or an independent decipherment assigning roles on both sides of an image. A second reproduction of the same manuscript, an undated dark-sky glyph, or an event that fits two issuers cannot do this. Before testing a proposed witness, specify its day convention, whether it establishes a forecast or only a record, and which predictions would fail. Keep the negative and ambiguous cases visible in the interactive reconstruction.

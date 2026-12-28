# How many positions fit if we never prescribe 55?

*The Maya Sky · 27 December 2026 · Exploratory extension*

[Move the window](stations.html#phase) · [D53 and all fourteen positions](ROLES.md) · [Day readings](results/roles/register.csv) · [Design record](CAPACITY_PROTOCOL.md) · [Independent check](verify_capacity.py)

**The strongest constraint is a conflict between positions.** With the edited first names, the fourteen positions divide into a group of nine and a group of five. A common 23.55-day window cannot hold even one member of each group. The result survives an extra two days of width and both tested nodal spacings. It does not depend on a starting year, which eclipses are visible, the number of alerts or regular groups of six or seven.

**The number 55 can also emerge as a maximum.** Restore only the incomplete components in columns 18 and 19, leave 35 and 41 free and slide the common window. At most 55 of the 69 positions fit. There are three ways to reach the maximum and two include month 23. This is a consequence of the selected model and width. There is no independent evidence here that a scribe maximized coverage of a window.

**Releasing the number changes the restart comparison.** Under the two local repairs, 358 beats the other two fixed rules on both measures for every list of 53–55 positions produced by the complete-window rule. Shorter lists admit reversals. Both alternatives can beat 358 within the same solar comparison used in the main study.

## 1 · The fourteen roles without a fixed count

For each position take the first named day as an ordinal on a 260-day circle. Subtract the column number times 173.30906 days and reduce modulo 260. These are the adjusted locations. Their **separations** are invariant under changing the origin of the circle. A set can fit a width of 23.55 days only if every pair is that close or closer along the circle. We also check whole sets directly.

| Earlier adjusted positions | Later adjusted positions |
|---|---|
| 17, 23, 111, 152, 158, 246, 287, 293, 381 | 65, 71, 200, 206, 335 |
| Range −17.92718 to −13.34462 days | Range +12.60034 to +17.18290 days |
| Includes the overlapping issuers 23, 246 and 381 | Includes 65 under the local repair to 6 Cimi |

The ranges use 11 Manik as a convenient zero. All 45 cross-group pairs fail. Each group on its own spans only 4.58256 days. The closest pair across the groups is **158 and 65**, separated by **25.94496 days**, or 25.96 at the rounded spacing. Both exceed 25.55. The names here incorporate two consequential readings. The inferred 13 Chicchan at 111 places it on the earlier side. Changing 6 Cib to 6 Cimi at 65 puts it on the later side. The raw 6 Cib would leave 65 isolated. **Leaving both disputed cases aside still excludes all 32 pairs across the remaining eight and four.** Their smallest separation is 26.72820 days.

This concerns a common template. If roles changed on successive uses, a position from the first group could be used in one block and another from the second group later. The distinction between positions on opposite sides of the node is already present in [Justeson and Lowry](https://doi.org/10.1126/sciadv.adt9039). The numerical pair limits here come from the names, independent of a proposed classification as active, once the 14 positions to be tested have been specified. [Every pair of connectors](results/roles/capacity_pairs.csv)

### A test linking the proposed 1048 warning to D53a

- [D53a, column 4](https://digital.slub-dresden.de/id280742827/56) starts on 1 Cimi at month 23. [D54a, column 11](https://digital.slub-dresden.de/id280742827/57) at month 65 reads 6 Cib in Guthe’s transcription and 6 Cimi after repair.
- With the repair, the day gap is divisible by 20 and is 5 modulo 13. It must be 200 modulo 260. Seven nodal steps average 1,213.16342 days. The closest allowed gap is 1,240 days. The difference is **26.83658 days**. The unedited 6 Cib gives a much larger minimum of 103.16342 days.
- With two days of choice within the three-day sequences, 26.83658 still exceeds 23.55 + 2 by **1.28658 days**. Rounding the spacing to 173.31 gives 26.83. This particular incompatibility is less sensitive to rounding than the 23–241 example.

If the September 1048 eclipse were independently identified as an alert at month 65 from 1043, this model would exclude month 23 **in the same selection**. It would also exclude 246 and 381. No such historical assignment is known from the sources checked. Other starts give different candidate issuers for 1048. This experiment cannot rule out a real observation of that eclipse.

### Can the first names alone recover the proposed repair?

I hid both number registers and all astronomical information. Retain every legible component of the first names in [Guthe’s Table II](https://www.gutenberg.org/files/42346/42346-h/42346-h.htm#table_2) in manuscript order. A component in parentheses or marked unknown can take any value. Of 68 consecutive links, 62 have both dates completely specified. The forward differences modulo 260 are as follows.

| Gap in days | Number of links | Where the uncommon result occurs |
|---:|---:|---|
| 177 | 46 | |
| 148 | 8 | |
| 178 | 6 | |
| 47 | 2 | 10 → 11 and 11 → 12 |

Use just the three more frequent gaps, the ordinary steps in the reconstructed sequence. This is an exploratory rule motivated by the observed pattern and the prior literature. No completion works without an edit. In turn allow each of the 69 columns to take any of the 260 names, leaving all others constrained. **Exactly one full sequence survives.** It replaces the first day at column 11 with 6 Cimi. It also fills the four partial dates with 4 Ahau, 13 Eznab, 8 Caban and 13 Chicchan in column order. These agree with the separate upper-difference check below.

The short proof for 65 is useful. The two 47-day differences share only column 11. Replacing that day must preserve a net gap of 94 modulo 260. Of the nine possible ordered pairs of ordinary steps only 177 + 177 gives that residue. This recovers Guthe’s existing correction without using either total, his edited names, the date of 1048, a correction to the manuscript’s layout or a count of warnings.

The assumption matters. Allow 147 too and the solution persists. Allow every step to vary by one day and a free replacement at 11 can also be 5 Chicchan or 7 Manik. Retaining the written coefficient 6 restores uniqueness. Let 47 itself be a valid step in this sequence and the unedited first names have a completion. Here **47 is a day residue**, unrelated to the 47 lunations separating 358 and 405. Calendar consistency cannot tell whether a person actually made the correction when using the table.

### Can another row of the three-day sequence undo the exclusion?

[Guthe, pp. 8–9](https://www.gutenberg.org/files/42346/42346-h/42346-h.htm#Page_8) describes a complete sequence on [D54a](https://digital.slub-dresden.de/id280742827/57). At month 65 he reports 6 Cib, 7 Caban and 8 Eznab. His proposed correction gives 6 Cimi, 7 Manik and 8 Lamat. Each pair differs by exactly 130 days modulo 260. This is a coherent shift affecting the whole column. The match to 7 Manik in September 1048 under the 790 convention requires changing the middle sign as well. The three signs belong to one sequence and cannot count as three independent votes for a correction.

I also tested the reported exception in the last row of column 49, month 287. Guthe reads 11 Kan where succession would give 12 Kan. Let each of two stations use any one of its three days. Enumerate all nine choices for each cross-group pair, with and without each D54 correction and at both spacings. Retain the local reconstruction of month 111. For the other rows use succession wherever Guthe reports no exception.

| Reading at 65 | Closest of 45 pairs after free day choice | Minimum for 23 and 65 |
|---|---:|---:|
| Reported sequence | 24.72820 days, at 158 and 335 | 101.16342 days |
| Amended sequence | 23.94496 days, at 158 and 65 | 24.83658 days |

These figures use 173.30906 days. Both alternatives for 287 give the same minima. All 45 exclusions survive at 23.55 in all eight settings. The freedom to move within a triplet already uses the extra two days of flexibility. Adding two more would be a different test. [Read-only check](check_rows.py)

## 2 · Capacity and exact thresholds

In the following table use the two local repairs, with month 65 still reading 6 Cib. “Capacity” is the largest number of positions that fit together with the named month in a 23.55-day arc. Each width is the minimum needed to include that month in a set of 55. Regularity requires eight consecutive runs of six positions and one of seven. Widths are arithmetic cutoffs, with more printed digits than their physical precision warrants.

| Month | Capacity | Any 55, days | Regular 55, days |
|---:|---:|---:|---:|
| 17 | 50 | 25.45640 | 29.25572 |
| **23** | **55** | **23.14564** | **25.56478** |
| 65 before correction | 3 | 124.78154 | 128.72820 |
| 71 | 47 | 26.68924 | 133.69094 |
| 111 | 55 | 23.14564 | 26.20068 |
| 152 | 51 | 24.78154 | 28.36410 |
| 158 | 55 | 23.14564 | 24.67316 |
| 200 | 52 | 24.03726 | 24.67316 |
| 206 | 46 | 27.47248 | 28.36410 |
| 246 | 55 | 23.14564 | 25.30906 |
| 287 | 51 | 24.78154 | 28.47248 |
| 293 | 55 | 23.14564 | 24.78154 |
| 335 | 52 | 24.03726 | 24.56478 |
| 381 | 55 | 23.14564 | 25.41744 |
| 65 with Guthe’s edits | 54 | 23.78154 | 23.78154 |

For unedited 65 the two unconstrained labels and the outlier itself explain the capacity of three. The full edit brings 65 within **0.23154 day** of the 55-position threshold. Large widths can result when regular spacing forces a distant neighbor. For example, a regular run containing 71 must include 65 in the same group. [All thresholds, example sets and rounded spacings](results/roles/capacity_positions.csv)

The least possible width for any 54 positions is 22.50974 days. For 55 it is 23.14564 and for 56 it is 23.78154. Thus the maximum equals 55 for every width from 23.14564 up to, but excluding, 23.78154. The reference itself needs 23.25402. Between the first two thresholds for 55, only the two alternatives containing 23 fit. Rounding the spacing gives a capacity of 55 from 23.14 to just below 23.79. Leaving all four incomplete labels free raises capacity to 57 at the principal width. [Capacities and witnesses](results/roles/capacity_count.csv)

There is a consequential difference between the additive experiment and this one. Once the repaired names limit the total to 55, **no addition to an intact reference 55** can fit the same 23.55-day window. The 16,384 additive readings in the solar experiment quantify sensitivity to changing the alert list. They are not 16,384 proposed solutions to the date constraints.

## 3 · Require every day inside the window to be active

We now vary the list size without choosing the maximum. This is a different model from selecting any 55 days that fit. Assume that the putative base day 11 Manik itself lies within the movable window. A legible position is active exactly when its adjusted first label is inside. For partly known names we enumerate all possible memberships, with no prior preference. A missing coefficient gives compatible days every 20 days, and a missing sign every 13. At the tested widths a completion inside and one outside are both possible for each partly known name considered by itself.

Vary the center continuously, including transition points. Each distinct list counts once however long it remains feasible. No minimum size, regular groups or eclipse target is used to choose a list. With the two repairs the number of distinct lists is **268**, ranging in size from 33 to 55. In a separate control a completely free center, which may exclude the base, gives 532 lists including the empty one. [Window counts](results/roles/capacity_windows.csv)

Here are the three maximum lists. Center offsets are in days relative to 11 Manik, using the two repairs. The interior of every interval suffices. The CSV also gives one evaluated example per list.

| Reading | Lower limit | Upper limit | Connector positions |
|---|---:|---:|---|
| Reference | −0.44646 | −0.15048 | None |
| Swap five | −2.86560 | −2.46124 | 23, 158, 246, 293, 381 |
| Swap six | −3.50150 | −3.09714 | 23, 111, 158, 246, 293, 381 |

### Fixed solar rules under all 268 lists

Keep the four-site opportunity sample, 1151–1500, complete retention and the same list for all three rules. Each count below requires **both** more hits and more hits per warning. A tie on either measure does not qualify. Distinct lists are dependent and have no probability weights.

| Solar start | 358 beats 223 | 358 beats 405 | 358 beats both | 223 beats 358 | 405 beats 358 |
|---|---:|---:|---:|---:|---:|
| 1083 | 226 | 203 | 161 | 6 | 59 |
| 1116 | 180 | 222 | 134 | 44 | 39 |

Across both starts, 115 of the 268 selections keep a strict advantage for 358 against both rivals. This includes **all 36 lists with at least 53 positions**. One 52-position list gives 117 hits for both 223 and 358 from 1116, with 601 and 570 warnings respectively. With all of Guthe’s edits, just 17 of the 18 lists of at least 53 retain the strict advantage. The 53-position exception gives 119/621 for 223 versus 117/582 for 358. The rate still favors 358 there. The cutoff at 53 is descriptive and depends on the labels.

Among the 116 selections containing month 23 in the two-repair test, 358 beats 223 on both measures in every case, by at least 31 hits from 1083 and 28 from 1116. The same comparison with 405 is much weaker. Just 51 and 70 respectively give the double advantage. An independent argument for 23 could inform the 223 comparison without resolving the 405 comparison.

### Reproduce a reversal

[Open the controls](stations.html#phase) and choose a preset. Each changes the center, start, and optional incomplete labels. The figures are **hits / distinct warnings** against 127 solar opportunities.

| List | Center | Start | 223 | 358 | 405 |
|---|---:|---:|---:|---:|---:|
| 55, swap five | −2.67 | 1083 | 74 / 582 | **119 / 581** | 89 / 588 |
| 50, include 35 and 41 | −6.35 | 1083 | 45 / 562 | 94 / 533 | **95 / 535** |
| 45, include 41 only of those two | +6.05 | 1116 | **114 / 542** | 103 / 497 | 44 / 481 |

The 50-position list includes every member of the earlier group of nine. The 45-position list includes 71, 200, 206 and 335. Both retain the three possible restart positions 223, 358 and 405. The center intervals have positive lengths, respectively 0.40436 and 1.29598 days. These are deliberately selected counterexamples. The small difference of one hit in the 50-position case should carry little historical weight.

These reversals do not require leaving a day name open. In the viewer, choose the 50-position example and switch to all of Guthe’s edits. Its list and scores stay the same. At +6.05 days from 1116, the full edit adds 65. The resulting 46-position list gives 116/562 for 223, 103/509 for 358 and 44/492 for 405. The 223 advantage persists on both hits and rate. At a center exactly on the proposed base, the full edit instead gives 54 positions and omits month 340 from the reference 55. These are useful checks on any reconstruction that treats a single obvious center as given.

[All 22,048 list and origin rows](results/roles/capacity_forecasts.csv) · [Condition on any connector](results/roles/capacity_compare.csv) · [Minimum list sizes](results/roles/capacity_short.csv)

## 4 · A second way to restore the missing dates

**The two surviving components at 106 and 111 suffice with the intervening step.** Try every one of the 260 possible dates at [column 18](https://digital.slub-dresden.de/id280742827/58), keeping coefficient 8. Add the 148 days written at [column 19](https://digital.slub-dresden.de/id280742827/59) and require the resulting sign to be Chicchan. The only answer is 8 Caban followed by 13 Chicchan. The top totals give 3,278 − 3,130 = 148 independently of the lower step. The flanking columns 17 and 20 give the same pair without using that 148. All three calculations use one manuscript.

Apply the same rule at [column 6](https://digital.slub-dresden.de/id280742827/56) and [column 7](https://digital.slub-dresden.de/id280742827/57), keeping 4 and Eznab. Here the registers disagree. [Guthe, pp. 9–10](https://www.gutenberg.org/files/42346/42346-h/42346-h.htm#Page_9) already discusses the irregularity. Parenthesized and missing components were left open when solving each pair.

| Link used at 35 and 41 | First days implied | Flanks agree | Largest list | Maximum lists with 23 |
|---|---|---|---:|---:|
| Lower step, 177 | 4 Imix → 12 Eznab | No | 53 | 2 of 3 |
| Upper difference, 1,211 − 1,033 = 178 | 4 Ahau → 13 Eznab | Yes | 55 | 2 of 3 |

These are conditional reconstructions. The lower step need not have been intended as a difference between named days. For the second row, the first day agrees with Guthe’s parenthesized reading, distinct from his further editorial change to 5 Imix. In this test the upper difference is better supported because the two outer steps and the surviving components agree. Neither the number 55 nor the eclipse scores enter that assessment.

At both spacings, with either reading of 65, the three maxima of size 53 are exactly the three maxima of size 55 with 35 and 41 omitted. **Fixed 358 leads all six lists on both measures from both solar starts.** For the reference list from 1083, the shift from 55 to 53 leaves 223 at 95/602 and 358 at 123/593. Fixed 405 changes from 80/588 to 76/566. Across all three lists and both starts the 405 change is always four hits and 22 warnings. Inspect rows with reading `bridge`, spacing 173.30906, width 23.55 and IDs 1, 77 and 85 versus 4, 80 and 88 in [the forecast table](results/roles/capacity_forecasts.csv).

There is an arithmetic reason for the identical 223 and 358 results. The previously active table already supplies 258 and 264 after a 223 restart, or 393 and 399 after a 358 restart. Subtract the restart and the same months 35 and 41 reappear. All four older positions are present in all six lists. This equivalence holds after the first restart with retention. It applies to months. In the Figure 1 day counts the match for 35 is exact and the older warning for 41 falls one day earlier. No equivalent overlap exists for fixed 405.

## 5 · How to check it

Run `python3 -B role_capacity.py` and `python3 -B verify_capacity.py` in the extracted folder. The supplementary test `python3 -B check_rows.py` reads the raw components and the forecast table. It reports the calendar fits, triplet minima, six maximal lists and their scores. It writes no files. The first script sorts labels around the 260-day circle and finds a shortest arc from each possible first known label. It then enumerates the endpoints of every permitted center interval and one point in each intervening span. Calculations retain integer units of 0.00001 day and use doubled coordinates at the boundaries.

The checker recovers ordinals directly from the transcription. It tests the attainable size immediately below and at each threshold, checks the regular witnesses, and sweeps from left to right using entries and departures instead of the midpoint algorithm. It independently expands the 66,144 fixed forecasts. The browser test recalculates the 8,268 primary-width forecasts at 173.30906. [Source code](role_capacity.py) · [Verifier](verify_capacity.py) · [Earlier methodological choices](ROLE_METHODS.md)

# Which Dresden eclipse-table restarts can the sky distinguish?

**The Maya Sky · Restart experiments · 27 December 2026**

[Offline explorer](explore.html) · [Source audit and prior work](RESTART_SOURCES.md) · [Reproduction guide](RESTART_METHODS.md) · [All scores](results/restarts/scores.csv)

**The sky favors keeping the warnings aligned. It does not identify a unique restart rule.** In the regional test for 1151–1500, restarting every 358 lunations matches 122 or 123 of 127 potential solar eclipses from the two preferred starting dates. Repeating 405 matches 80. Repeating 223 falls between them. A repeating mix of four 358s and one 223 differs from the 358 rule by at most one hit in the main comparisons.

A modern control that recomputes 55 warnings for each 405-month block recovers 122–123 events. With a terminal station required and a fixed 173.31000-day mean nodal spacing, it catches the exact events that 358 catches, with five fewer warnings. The poor result for 405 depends heavily on repeating the unchanged template.

The useful research question is **which specific events can distinguish the restart rules, once warning cost, overlaps and uncertainty about historical visibility are explicit?** We found a small, testable set of differences. We found no basis for identifying a unique historical procedure.

## 1. What is being tested

The [Dresden manuscript at SLUB](https://digital.slub-dresden.de/id280742827/54) preserves numbers, day signs and imagery. [Justeson and Lowry (2025)](https://doi.org/10.1126/sciadv.adt9039) propose a reconstruction, possible base dates, a classification of 55 of 69 stations as intended and a recurrent mixture of two restart lengths. [Their 2026 erratum](https://pmc.ncbi.nlm.nih.gov/articles/PMC13674494/) concerns Figure 7. We use [Figure 1](https://cdn.ncbi.nlm.nih.gov/pmc/blobs/7df6/13141895/093fe3c643e4/sciadv.adt9039-f1.webp) for the station sequence. The [first review](RESEARCH.md) also considers lunar and mixed interpretations, the Venus pages and earlier work on reuse.

Every score below is a modern calculation. No historical series of issued warnings is available here. Matching a lunar month says nothing by itself about who saw an eclipse, what a warning meant or how a scribe reset a table.

- Start at each proposed eclipse in 1043, 1076, 1083 and 1116. Continue without reanchoring. The last two dates are the authors' preferred candidates. They are exactly 405 lunations apart, so their fixed 405 schedules coincide. The earlier pair also has this property.
- Compare three constant steps and five periodic schedules. M1 puts the 223 step first in a block of five, M2 second, through M5 last. The four remaining steps each span 358. All five phases cover 1,655 months per block.
- Under **retain**, keep both tables until the older one ends. Under **replace**, retire it just after the reset station. Count any repeated warning month once. Separate the 55 intended stations from the control using all 69.
- The primary sample uses S5 Earth rotation, a 3° solar-center horizon and any positive solar overlap at Chichén Itzá, Uxmal, Tulum or Cozumel. This is a sparse northern Yucatán model. Tiny overlaps count. An event at four sites counts once. Of 4,329 new moons in 1151–1500, 822 have a solar eclipse somewhere and 127 qualify here.

The [local plan](RESTART_PROTOCOL.md) predates scoring these repeated schedules. The sky sample was already used in the earlier one-table experiment. The [order extension](ORDER_PROTOCOL.md) followed inspection of the main result. Its purpose is to challenge identifiability. Neither record is an external preregistration.

## 2. Early restarts recover more events at comparable cost

Each cell shows **hits / distinct warning months** under the primary overlap reading. Every row faces the same 127 events. The mixed range covers all five phases. [Full results](results/restarts/scores.csv) and [paired differences](results/restarts/pairs.csv) retain every phase and target definition.

| Base | Every 405 | Every 358 | Every 223 | Four 358s and one 223 |
|---|---:|---:|---:|---:|
| 1043 | 74 / 589 | 122 / 593 | 85 / 602 | 122 / 593–594 |
| 1076 | 74 / 589 | 122 / 594 | 103 / 602 | 123 / 594–595 |
| **1083** | **80 / 588** | **123 / 593** | **95 / 602** | **122–124 / 594** |
| **1116** | **80 / 588** | **122 / 594** | **112 / 602** | **123 / 595** |

A high recovery fraction can coexist with many unmatched warnings. For 1083 the 358 rule catches 96.85% of the target events, yet only 20.74% of its 593 warning months contain one. Its 665 issued entries include 72 duplicate months. There are 470 months without a qualifying event. The 405 rule has 508 and the 223 rule has 507. These counts measure workload under a chosen definition of success. An unmatched local alert could have a different function.

At 1083 the 358 and 405 schedules share 77 captures. The 358 rule adds 46 events and loses three. Neither catches one event. Those four cells sum to 127. The advantage grows with elapsed time. The [50-year blocks](results/restarts/by_era.csv) give 19 versus 18 in 1151–1200 and 20 versus 5 in 1451–1500.

### Equal warning cost and alternative readings

For each comparison, reduce the schedules to the smallest distinct warning budget B by uniform random removal. The expected score is exactly `B × hits / warnings`. No random draw is necessary. At the 1083 base and B = 588, expected hits are 80.00 for 405, 121.96 for 358, 92.79 for 223 and 120.77–122.75 for the mix. This is a cost comparison. It does not impute random removal to Maya specialists.

Our [decision rule](results/restarts/decisions.csv) requires a strict increase in both raw and cost-matched hits at both preferred starts, for both overlap readings and both S5 and NASA ΔT. A claim about the mix must hold for all five phases. Differences below are paired within the same setting.

| Comparison | Settings | Change in hits | Change at equal budget | Result in this test |
|---|---:|---:|---:|---|
| 358 over 405 | 8 | +41 to +43 | +39.76 to +41.96 | Pass |
| 223 over 405 | 8 | +3 to +32 | +6.49 to +29.40 | Pass |
| Mix over 405 | 40 | +41 to +44 | +39.76 to +43.00 | Pass |
| 358 over 223 | 8 | +10 to +38 | +11.37 to +34.19 | Pass |
| Mix over 358 | 40 | −1 to +1 | −1.20 to +1.59 | Neither dominates |

The settings share nearly all inputs. These are sensitivity ranges, with no sampling-based significance claim. Retiring the older table reduces 223 to 85 and 103 hits at the two preferred starts. Using all 69 stations with retained tables raises 405 to 97, 358 to 125 and 124, and 223 to 118 and 120. The additional warning cost is in the score file.

### Does 405 itself cause the loss?

A separate [exploratory control](BLOCK_CONTROL.md) changes the forecast rule while keeping **55 warnings per 405-month planning block**. It removes the need to choose a new block length. Assume exact nodal alignment at the anchor, use a mean month of 29.53059 days and rank months by distance to the nearest mean node passage. Use either the paper's 173.30906-day spacing or [Comper's 173.31000-day spacing](https://mariuscomper.uk/dresden-eclipse-table/). Neither rule reads future eclipses. We also compare requiring a terminal station with letting the ranking choose freely.

The first ranked list shares 54 of the 55 intended months with the reconstructed template. It substitutes 18 for 376. Repeating that first list still gives 80 hits from both preferred starts. Recomputing the list for every block yields the following results, with the terminal month required. Calendar boundaries can cut the first and last blocks.

| Base | Repeated Dresden 405 | New list each 405, 173.30906 | New list each 405, 173.31000 | Fixed 358, retain |
|---|---:|---:|---:|---:|
| 1083 | 80 / 588 | 122 / 588 | 123 / 588 | 123 / 593 |
| 1116 | 80 / 588 | 123 / 589 | 122 / 589 | 122 / 594 |

At 173.31000 the regenerated lists and fixed 358 capture the **identical regional events** under both S5 and NASA ΔT at the two preferred starts. Yet their warning months differ in 17 places at 1083 and 13 at 1116 with the terminal station required. The 173.30906 control changes the ranking by one event in opposite directions at the two bases. Neither method dominates. At the 50% area threshold all regenerated controls and fixed 358 capture all 53 cases. In the later 1501–1900 stress test the 173.31000 forced control loses four net matches at 1083 and one at 1116 to 358.

This changes the interpretation of the fixed-rule comparison. Repeating an unchanged list loses alignment. A 405-month planning horizon can perform almost as well as, or match, an early restart if its contents are recalculated. Such recalculation would require different information or procedures. Matching the number of warnings says nothing about the historical cost of computing them. The synthetic model does not reconstruct any attested correction practice.

[Ranked lists](results/restarts/block_lists.csv) · [Scores](results/restarts/block_scores.csv) · [Differences in alerts and hits](results/restarts/block_pairs.csv) · [Exclusive eclipses against 358](results/restarts/block_exclusive.csv)


## 3. Only eight months carry phase information

This result is exact for the [coded station set](data/stations.csv) and the specified repeating schedules. It needs no sky model. For each phase, add the station offsets to its five table origins and reduce modulo 1,655. Include stations from the preceding block when their table extends across the boundary. Use residues 1 through 1,655, with 1,655 representing zero.

| Station mask and reading | Warnings in each phase | Shared by all five | In any phase | Variable |
|---|---:|---:|---:|---:|
| 55, retain | 227 | 223 | 231 | **8** |
| 55, replace | 221 | 217 | 225 | **8** |
| 69, retain | 291 | 271 | 311 | 40 |
| 69, replace | 282 | 262 | 302 | 40 |

Moving the short reset one position later exchanges 223 then 358 for 358 then 223. Both reach the same next origin after 581 months. Almost all the warnings coincide. The following table gives the complete differences between adjacent phases for the 55-station mask.

| Compare | Earlier phase only, both readings | Later phase only, retain | Later phase only, replace |
|---|---:|---:|---:|
| M1 against M2 | 563 | 734 | 241 |
| M2 against M3 | 921 | 1,092 | 599 |
| M3 against M4 | 1,279 | 1,450 | 957 |
| M4 against M5 | 1,637 | 153 | 1,315 |

The four pairs are disjoint. Each variable residue changes membership at exactly one boundary between successive phases. Thus the number of **distinct captured event sets** is one plus the number of boundaries represented by at least one target eclipse. Four represented boundaries are necessary and sufficient to distinguish all five sets. Equal totals can still contain different events. The result applies to month-level captures. Different predicted days or a surviving log of warnings could distinguish more histories.

A second direct explanation comes from the [overlap audit](results/restarts/seams.csv). With 55 stations every new warning in an overlap is also in the older table. The older table adds month 18 after a 358 restart, or months 18 and 153 after a 223 restart. This small difference determines what can be lost when a table is retired. See [all phase residues](results/restarts/phase_offsets.csv) and [every discriminating month, including empty months](results/restarts/phase_months.csv).

### Which eclipses actually separate the phases?

For 1083, retain, 55 stations, the 1151–1500 window includes 22 variable months. All 22 have a worldwide solar eclipse. Only two qualify in the four-site sample. Dates below use the Julian calendar.

| NASA date | Residue | Phases that capture it | Highest modeled solar area covered at a test point |
|---|---:|---|---:|
| [12 July 1200, no. 07615](https://eclipse.gsfc.nasa.gov/SEcat5/SE1101-1200.html) | 1,450 | M4, M5 | 6.26% at Cozumel |
| [4 April 1410, no. 08112](https://eclipse.gsfc.nasa.gov/SEcat5/SE1401-1500.html) | 734 | M2, M3, M4, M5 | 6.35% at Uxmal |

The resulting groups are M1, M2–M3 and M4–M5. Both cases survive the two Earth-rotation curves and the 8° geometric horizon test, at some time during overlap. Neither passes either linear visibility proxy. At 1116 all 22 variable months have global eclipses and none qualifies regionally. Under replacement, the primary site network separates no phases at either preferred base. With a 50% obscured-area requirement, fixed 358 and every mixed phase all capture the same 53 of 53 events under retention at both preferred starts. Fixed 405 matches 37, and 223 matches 42 or 48.

A different question is whether the mix beats fixed 358. For M5 with retained tables, the sole extra match from 1083 is 7 March 1494, at most 20.05% covered across the sites. From 1116 it is 23 December 1497, at most 2.34%. These events are shared by all mixed phases. Confusing these two kinds of difference would change the interpretation. [Event-level predictions](results/restarts/events.csv) and [site geometry](results/restarts/local_sky.csv) make the distinction checkable.

## 4. Looking backward without fitting the phase

Two different windows answer different questions.

**Common period, 356–1042.** This fixed interval ends before the earliest candidate start. The [Figure 2 reading](results/restarts/figure2_audit.csv) gives 120 accepted distinct eclipses, and the [Figure 9 union](results/restarts/source_delta.csv) gives 122. All five phases capture all of them at every anchor under retention. Neither list contains a single phase-discriminating event under either overlap reading with 55 stations. A common cutoff can hide later evidence.

**Same duration, 25 restarts ending at each candidate.** Each window now begins exactly 8,275 months before its endpoint. Exclude both endpoints and begin with no inherited table. This includes 1048 for the last three anchors. The windows differ, so compare schedules within a row. The five periodic schedules are a subset of the 3,125 schedules with one 223 in each aligned five-step block. These are a subset of the 53,130 orders with exactly five 223s and twenty 358s. These numbers count mathematical possibilities under our conditions. They do not estimate probabilities or the number of histories considered in the paper.

| End | Distinct Figure 9 events inside | Hits of every periodic phase, retain | Distinct hit sets among all 53,130 orders | Orders capturing every event |
|---|---:|---:|---:|---:|
| 1043 | 120 | 120 | 2 | 53,074 |
| 1076 | 121 | 121 | 3 | 51,843 |
| 1083 | 122 | 121 | 2 | 4,851 |
| 1116 | 121 | 121 | 3 | 40,117 |

Every one of the 3,125 block-constrained orders gives the same captured set within each row under retention. Repeating the free-order calculation on Figure 2, the intersection or the union yields the same perfect-order counts. Both published figures are derived from the same paper. Agreement is a sensitivity check, not independent confirmation. See [distributions](results/restarts/order_histogram.csv), [per-event frequencies](results/restarts/order_events.csv) and [summary](results/restarts/order_summary.csv).

**A cost-matched example.** End in 1083 with periodic M4. Its short steps are numbers 4, 9, 14, 19 and 24 in chronological order. Moving them to steps 1, 2, 3, 4 and 5 changes 110 warning months by symmetric difference, yet captures the identical 121 Figure 9 events with 1,133 warnings. Of 42,504 orders ending in 358, 40,964 tie M4 on this exact event set and warning count. Even restricting each block of five to one short reset leaves 2,500 ties with the same last gap. [Examples](results/restarts/order_examples.csv) and [tie counts](results/restarts/order_equivalence.csv) include the periodic reference itself.

### Why 10 September 1048 matters

The [NASA catalog](https://eclipse.gsfc.nasa.gov/SEcat5/SE1001-1100.html) gives k = −11,766 for this eclipse and −11,338 for 19 April 1083. The difference is **428 lunations**. Figure 9's 1083 panel places the event at month 153 of a table based in 1036. Month 153 is absent from the template. The stated month and the astronomical interval agree. The question is whether another table could cover the event.

1. Each last step is shorter than 428, so the most recently launched table at the eclipse began two steps before the anchor. Those two gaps put the event at month 18, 153 or 288. None is a station. Replacement therefore misses it under every ordering.
2. Three gaps totaling 669 or 804 months put the event at month 241 or 376. Both are intended. Other three-gap totals put it beyond month 405. Four gaps span at least 892, already too far back.
3. Retention therefore succeeds **if and only if at least two of the last three steps are 223**. This gives `3 × C(22,3) + C(22,2) = 4,851` full orders. All five periodic phases fail this condition. Among the 20,349 orders without adjacent short steps, 969 still pass. Requiring at least two long steps between short ones leaves 6,188 orders and no successes.

For the 1076 candidate, the same eclipse is 340 months earlier. A last step of 358 places it at month 18. Replacement requires a last step of 223, consistent with the authors' predecessor argument. Retention permits a still-active older table to cover it at 241 or 376 even with a last step of 358. The conclusion depends on what it means for a predecessor to work. See the [eight suffixes per anchor](results/restarts/case_1048.csv) and [spacing sensitivity](results/restarts/order_spacing.csv).

At 3° and S5 the four points give about 44.1–45.3% solar area covered. The event passes both linear proxies somewhere in the network at all three tested horizons across the eight ΔT settings in the [case check](results/restarts/case_sensitivity.csv). It fails a 50% area requirement. Dropping this one event makes every free order tie on the 1083 Figure 9 list under retention. The exact counterexample is conditional on inclusion, a fixed template and the assumed overlap rule. It does not refute Maya astronomy or date the manuscript.

**A countercheck using a different sky.** Projecting the four northern sites backward with S5 and any overlap produces 222 events for the 1083 window. Only 209–216 are captured across the free orders, with 44 distinct sets. For 1116 there are 225 events, 213–219 hits and 27 sets. The area proxy adds a discriminating 1 March 713 event at 1116, absent from both source lists. Its qualifying area disappears with an 8° horizon. A four-point northern network is not a reconstruction of Classic-period territorial coverage.

## 5. A good lunar month can be a bad calendar date

We retained the within-table offsets and varied the clock for each reset. Require the same lunation and a proposed day within one local mean solar day of the modeled peak. The initial offset is zero. These are projection scenarios. A daykeeper could have adjusted a calendar between tables.

| Start and clock | 405 | 358 | 223 | Mixed phases |
|---|---:|---:|---:|---:|
| 1083, restored endpoints | 2 | 123 | 2 | 46–77 |
| 1083, rounded reset lengths | 71 | 123 | 12 | 122–124 |
| 1083, shared mean clock | 80 | 123 | 95 | 122–124 |
| 1116, restored endpoints | 14 | 121 | 11 | 48–77 |
| 1116, rounded reset lengths | 71 | 121 | 25 | 123 |
| 1116, shared mean clock | 80 | 122 | 112 | 123 |

For the mixed rule only the short reset changes, from 6,586 to 6,585 days. The long step remains 10,572 days. The two block totals are 48,874 and 48,873 days. Figure 1's terminal station is 11,959 days, while the rounded 405 clock uses 11,960. Even a one-day initial offset matters. The 1083 M5 restored count falls from 77 to 31 for +1 and rises to 118 for −1. We report all offsets and include the cost of distinct warning days in [daily results](results/restarts/daily.csv).

The [supplement interval check](results/restarts/lunar_intervals.csv) reproduces every S1 frequency for 223, 358 and 405 from S2. The modeled first crescents give 6,585 days in 5,297 of 7,829 intervals of 223 months. Over 1,655 months they give 48,873 days in 3,430 of 6,397 intervals. NASA conjunction dates give that count in 9,936 of 18,134 intervals. These series describe different phenomena, places and eras. Neither provides evidence of a specific reset clock.

## 6. How general is the ranking?

The exploratory [anchor control](results/restarts/anchor_contrasts.csv) starts at all 280 worldwide solar eclipses during 1001–1116 and evaluates the same future events under the 55-station rule with overlaps retained. The 358 rule beats 405 in 193 cases, ties once and loses 86. It wins 33 of 39 starts that meet the regional definition. For low absolute gamma, below 0.5, it wins 78 of 80. At absolute gamma of at least 1 it wins 39 of 97 and loses 58. Gamma describes the shadow axis's minimum separation from Earth's center in equatorial radii. The four proposed starts all have absolute gamma below 0.2. Selection of well-aligned starts matters.

Across all 280 starts, mean raw differences between the five mixed phases and 358 range from −0.075 to +0.121 hits. The same differences at equal warning cost range from −0.239 to −0.060. All starts reuse the same regional targets. They are a sensitivity analysis, not independent trials.

Continuing without recalibration into 1501–1900 under NASA ΔT gives 146 regional events. At the two preferred starts the 405 rule captures 7, the 358 rule 144, the 223 rule 41 or 58, and the mix 135–137 or 143–144. This [later stress test](results/restarts/by_era.csv) does not imply manuscript use in those centuries.

## 7. The contribution worth pursuing

Comparing the three lengths and a mix already has a direct public precedent. The [prior-work audit](RESTART_SOURCES.md) explains why a performance leaderboard alone would add little. A stronger candidate contribution is the **exact phase-discrimination test, coupled with the dated 1048 overlap test and equal-duration alternative histories**. We did not locate this combination in the sources searched. Priority is unestablished.

A falsifiable next question is whether a separately justified station reading, a documented rule for retiring a table or an independently dated warning can distinguish the surviving histories. Freeze its transcription, uncertainty and inclusion criteria before scoring. A month outside the eight residues cannot distinguish the five periodic phases under the stated 55-station rule. A reliably dated warning inside a variable residue can distinguish at least one boundary. For 1048, evidence requiring a minimum of two long steps between short steps would rule out coverage from 1083 under the model. Evidence supporting a different station at 153 would change the model itself. Keep both possibilities open.


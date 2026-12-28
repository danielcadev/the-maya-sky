# Beyond the eight months · a test in calendar days

*The Maya Sky · 27 December 2026*

[1048 and the eight offsets](EVIDENCE.md) · [Warning or restart?](ORIGINS.md) · [Data and methods](EVIDENCE_METHODS.md) · [Sources](EVIDENCE_SOURCES.md) · [Offline explorer](evidence.html)

**A month shared by all five schedules can still separate their predicted dates.** For a cycle ending at the proposed 1116 origin, two eclipses outside the eight offsets expose a one-day assumption. Adding a third event tests the whole calendar without choosing an absolute origin in days. This is a conditional constraint on a mathematical reconstruction. The underlying dates are modern retrospective eclipse identifications, with no independently documented Dresden warnings for them.

## 1. When does the eight-month result apply?

All five rotations of the four-long, one-short cycle warn at the same 223 positions and differ at another eight. Months are numbered relative to the specified origin, modulo 1,655. A position can have more than one warning day because old tables can finish. Compare the **sets of day centers** over a single cycle after accounting for this overlap.

| Date convention | Days per cycle | Common months with differing sets | Of those, no exact day shared by all five | Common months with a day inside every ±1 window union |
|---|---:|---:|---:|---:|
| Figure 1 offsets, 6,586 / 10,572 days per restart | 48,874 | 137 | 95 | 223 |
| Figure 1 offsets, 6,585 / 10,572, restart day used at transition | 48,873 | **98** | **70** | 223 |
| Keep the station's own day at the transition | 48,873 | 98 | 70 | 223 |
| Guthe’s edited station days at transitions, origins advance by 6,585 / 10,572 | 48,873 | 200 | 144 | 223 |

The control that rounds a single mean interval from the absolute starting month gives no differences at shared months. The 98 is a consequence of an explicit integer clock. It is not a count of 98 independent observations. The last column shows why a tolerance of one day often removes the information. A historical day would still have to fall in the discriminating part of the window.

[Clock totals](results/evidence/day_offset_counts.csv) · [Each residue](results/evidence/day_offsets.csv) · [Signed errors](results/evidence/day_events.csv)

## 2. How much is the date of 790 worth?

Under an uninterrupted literal replay with the base day fixed, all five periodic phases from all four anchors reach the 790 event at least two days early. With a 6,585-day short step, a ±1 day test admits all five. A uniform one-day shift helps some literal replays. No primary record tells us to run either clock for centuries without readjustment. This is an additional reason to distinguish calendar days from month counts.

The same sensitivity affects the 25-step order experiment. Fix the base day at the local eclipse date, retain old warnings and accept dates within one day. The first row for each base is the earlier month test. The three outcomes use the same 53,130 orders.

| Endpoint | Clock | July 790 | September 1048 | Both |
|---|---|---:|---:|---:|
| 1083 | Month only | 53,130 | 4,851 | 4,851 |
| 1083 | 6,586 / 10,572 | 13,013 | 0 | 0 |
| 1083 | 6,585 / 10,572 | 53,130 | 4,851 | 4,851 |
| 1116 | Month only | 53,130 | 53,130 | 53,130 |
| 1116 | 6,586 / 10,572 | 9,867 | 48,279 | 9,867 |
| 1116 | 6,585 / 10,572 | 53,130 | 53,130 | 53,130 |

At 1083 with the literal clock all available 1048 forecasts are two days early. Moving the endpoint forward one day admits 4,851 for 1048 and 1,092 for both. With the rounded clock and **exact** dates, 2,964 orders there meet both. The earlier short proof for month membership does not automatically extend to calendar days.

[Periodic cases](results/evidence/dated_cases.csv) · [Order counts and offsets](results/evidence/dated_orders.csv) · [Contributing edges](results/evidence/dated_edges.csv) · [Phase totals](results/evidence/dated_phases.csv)

## 3. A three-date argument that removes the common day shift

The dates below occur in both modern retrospective lists. We selected them after seeing the residuals. Each date is assigned the same local day in every one of the 72 northern geometry settings tested. The entries in the last column give the lowest modeled solar area at the local peak across those settings.

| Julian day label | Local integer JDN | Offset from 1116 | Minimum area |
|---|---:|---:|---:|
| 29 April 580 | 1,933,022 | 1,649 | 80.90% |
| 16 July 790 | 2,009,802 | 939 | 70.43% |
| 30 September 981 | 2,079,641 | 1,649 | 17.73% |
| 18 March 1010 | 2,090,037 | 346 | 75.55% |
| 29 May 1025 | 2,095,588 | 534 | 91.12% |
| 10 September 1048 | 2,104,093 | 822 | 43.63% |

None is one of the eight month differences at 1116. The 580 and 981 events test the **same position**. Their separation tests accumulated calendar error.

**Assumptions.** Keep a constant integer duration S for each short step and L for each long step. Use S in {6,585, 6,586} and L from 10,570 through 10,574, the individual values in the published S2 simulation. They are an empirical test range, not universal bounds on lunar months. Allow any one integer shift of the entire calendar. Each required warning can be off by one day. A pair of warning dates can therefore differ from the measured interval by at most two days.

1. The first and third rows are 4,965 lunations and 146,619 days apart. They occur three complete cycles apart, six months before a cycle boundary. The schedule must have `|3(4L + S) − 146619| ≤ 2`. The only integer cycle length is **48,873**, forcing **S = 6,585 and L = 10,572** in this range.
2. In M5, the last step before this boundary is short. The 981 date uses month 217 of that table, six months before it ends. The 1010 date uses month 346 after the boundary. Neither has a second intended warning in M5. The forecast interval is `S + d346 − d217`.
3. In Figure 1 the day offsets are 10,217 and 6,409. In Guthe's transcription they are 10,216 and 6,408. The difference is **3,808** in both. The predicted gap is **10,393 days**. The measured gap is **10,396 days**. Three days exceed the two days available, regardless of the calendar's origin.

Even in the 69-station version the previous table would have to contribute at month 575 for the first two dates and 569 for the last. Both exceed its 405-month length. Keep the same day offsets for this check. The interval argument assumes the same association between a table center and an eclipse day throughout. A change of association at a restart can defeat it.

In M1–M4 the preceding step is long. The relevant offsets include month 352 at 10,395 days in Figure 1, or 10,394 in the earlier reading. The 981–1010 difference can be **10,394 days**, just inside the budget. Direct enumeration of all ten duration pairs, both readings and all phases gives the same survivors when the two original dates of 790 and 1048 are added. Only 6,585 / 10,572 survives, with M1–M4. Requiring exact days is much stronger, while tolerating two days admits alternatives including M5.

**Control for the low altitude of 981.** Substitute the triple 580, 1010 and 1025. Each covers more than 75% in every northern setting. This post hoc alternative gives the same constant-clock survivors. It reuses two dates and is a robustness test, not an independent replication. At 1083, the additional 1048 requirement already fails at the month level.

[Sky checks](results/evidence/witness_sky.csv) · [All signed errors](results/evidence/witness_errors.csv) · [All duration pairs, tolerances and shifts](results/evidence/witness_tests.csv) · [Scans and transcriptions](data/evidence/register_checks.csv)

## 4. Exactly where a one-day change helps

Start with the 25 steps of M5 ending in 1116 and the constant 6,585 / 10,572 clock. Try a single extra or missing day on any one step, within the stated individual duration ranges. For the six dates together, exactly **one** change works for each reading. Lengthen **step 20**, a 223-month step from March 964 to March 982, from **6,585 to 6,586**. With Figure 1 the signed errors in the date order above become +1, 0, +1, −1, +1, 0 days without any common shift. Guthe's reading also works with one common shift of +1 day.

This is an explicit counterexample to any stronger claim that M5 is impossible in general. It is also an after-the-fact correction. Can a rule based on the sky produce the desired duration?

[All successful one-step changes](results/evidence/witness_relaxation.csv) · [Protocol and limits](DAY_WITNESSES.md)

A [continuous 49-month calendar](LUNAR_MODELS.md) supplies another answer. It produces 6,586 days in that step for just 16 of its 49 starting positions. All pass the six-date test, but none then gives exactly 11,959 days over the next 405 months at 1116.

## 5. What the sky permits in 964 and 982

Recompute all 92 distinct restart epochs of the five sequences ending in 1083 and 1116, using JPL positions. Compare local day labels for geocentric conjunction with the first evening passing the [Yallop](https://astronomycenter.net/pdf/yallop_1997.pdf) and [Odeh](https://astronomycenter.net/pdf/2006_cri.pdf) visibility criteria. Both criteria use modern data and related formulas. They are sensitivity analyses. Neither independently recovers Maya practice.

At Chichén Itzá under S5 the March 964 conjunction falls near 11:26 mean solar time. The Moon is much too close to the Sun that evening. The first passing evening is 17 March. The March 982 conjunction occurs at about 19:17 **on the local 27th**, after sunset, although its global label is 28 March. All four crescent tests accept the evening of 28 March. Thus the modeled first evenings are 6,585 days apart.

| Rule used for every restart | Days in step 20 | Full M5 sequence passes all six dates with some common shift |
|---|---:|---|
| Conjunction day at local midnight | 6,585 | No |
| Conjunction day with change at sunset | 6,586 | Yes |
| First evening in Yallop A or A+B, or Odeh A or A+B | 6,585 | No |
| NASA UT new-moon day, modern comparison | 6,586 | Yes |

These conclusions hold in all 24 local site and rotation settings per criterion. The [subsequent controls](DAWN_CONTROL.md) add the 2025 supplementary inequality with signed and absolute azimuth differences, the last morning crescent under Yallop and Odeh, and a sunrise boundary for conjunction. All also give 6,585 for step 20 and fail the six-date M5 test. At Chichén Itzá under S5 the lunar altitude when the Sun reaches −4° is −1.12° on the first 964 evening, +12.39° on the next, and +7.94° on the first evening after the 982 conjunction. These cases are well away from the modeled cutoffs.

The sunset and UT rules alter several durations over the full sequence. The March 982 eclipse has no northern overlap under the model. The sunset result does not imply a local observer could see conjunction, and no sunset convention is inferred. A missed evening could also change a first sighting.

[Conjunctions](results/evidence/conjunction_times.csv) · [Twilight quantities](results/evidence/twilight.csv) · [All reset day labels](results/evidence/lunar_days.csv) · [All durations](results/evidence/lunar_intervals.csv) · [Six-date tests](results/evidence/lunar_tests.csv)

## 6. Does the apparent rescue transfer to other dates?

Exclude the six exploratory events. Compare 77 further northern events satisfying the peak altitude-dependent area criterion at S5 and 3°, and separately 51 further events in both modern lists with at least 50% peak area in all 72 settings. These sets can overlap. Both lie within the same fully exposed period for the two candidate histories. They were known from earlier work and form an additional check, not a blind validation.

For M5 at 1116 with Figure 1, the sunset rule passes the six selected dates only at shift −1. **Keeping that shift** yields **65 of 77** and **43 of 51** in all 24 settings. Reoptimizing after seeing the other dates yields 76 and 51 at shift zero, which loses the six-date fit. Using Guthe's day offsets gives 70 and 46 at the shift that passes the six. The rounded fixed clock with Figure 1 for each of M1–M4 passes the six and reaches **77 of 77 and 51 of 51** at shift zero. Other clocks can do so too.

The correct inference is bounded. A rigid M5 calendar is vulnerable to a small set of dated requirements. A physical rule can repair that set and still fail elsewhere. This does not show that an ancient user was trying to cover these particular modern lists.

[Comparison plan](TRANSFER_DAYS.md) · [Targets](results/evidence/calendar_targets.csv) · [Scores](results/evidence/calendar_transfer.csv) · [Missed dates](results/evidence/calendar_misses.csv)


## 7. How many calendar changes are actually necessary?

A separate exact calculation lets every 223-month step last 6,585 or 6,586 days, and each 358-month step 10,570 through 10,574 days. Minimize the number of steps different from 6,585 / 10,572. The base day may move by ±1. A second test removes that restriction. The result distinguishes a fitted change from the rule of binning *every* conjunction at sunset.

| Targets, ending in 1116 | Number | M5 minimum with Figure 1 days | M5 minimum with Guthe days |
|---|---:|---|---|
| Six exploratory dates | 6 | 1, step 20 | 1, step 20 |
| Six and the 51 strict transfer dates | 57 | 1, step 20 | 1, step 20 |
| Union of six, 77 and 51, collapsing duplicates | 90 | Impossible at month level | Impossible at month level |
| Same union without 1 March 713 | 89 | 1, step 20 | 2, two optimal history and shift pairs |

The same minima hold when the endpoint day is free. On the 57-date sample the unique one-step solution in both readings lengthens step 20. The 51 extra cases therefore **do not rule out this isolated correction**, even though they expose a problem with the general sunset rule. Dropping 713 was a diagnostic after identifying the sole M5 month miss. At the 8° cutoff none of the 24 northern site and rotation cases for 713 passes the peak area rule. At 0° all 24 do. A forested horizon, cloud and whether a warning existed remain open.

Finally allow any order of the 20 long and five short steps. The rounded clock can cover all 90 dates with **no** changes to individual durations in many orders. Each hypothesis below gets one common shift in {−1, 0, +1}. An order admitted at several shifts is counted once.

| Endpoint | Compatible by month alone | With Figure 1 days | With Guthe days |
|---|---:|---:|---:|
| 1083 | 4,851 | 1,374 | 1,029 |
| 1116 | 32,382 | 21,288 | 5,945 |

At 1083 all 1,374 Figure 1 survivors need the −1 shift. With the endpoint fixed exactly, none survives. At 1116, 19,950 Figure 1 orders survive at zero shift. Thus the apparent advantage of one date convention can move with the endpoint constraint. Comparing numbers of schedules is a measure of ambiguity within a fixed budget. We have no prior distribution on histories.

[Minima and example calendars](results/evidence/corrections.csv) · [Direct enumeration by shift](results/evidence/fixed_distinct.csv) · [Correction design](CORRECTION_CONTROL.md)

### A falsifiable follow-up

The strongest archival target is evidence about **how an earlier table ended and a successor day was chosen**, especially around months 217–223 and 346–358. A securely related dated instruction would distinguish continuing the old station clock, shifting the new origin or recomputing the Moon. An independent indication of an early alert at the 713 position would bear on the *order* even without a day count. Until then these are conditional rejections and constructive alternatives. No independent inscription for the proposed 964–982 change was found.


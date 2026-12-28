# The September date without the eclipse table

*The Maya Sky · 27 December 2026 · Exploratory control*

[Try the 34 dates](evidence.html#three) · [Main findings](EVIDENCE.md) · [Which table could issue a warning?](ORIGINS.md) · [Control design](DATE_CONTROL.md) · [Methods](EVIDENCE_METHODS.md)

**If we already know which lunation to date, three earlier eclipse days force 10 September 1048 in a simple calendar with a constant mean month.** The same calculation has no way to tell whether that lunation will contain an eclipse. This distinction matters when assessing a proposed agreement between the eclipse date and a restored station of the Dresden table.

The dates were selected after seeing the target. There is no evidence that these three inputs were used together. In particular April 1018 and February 1022 are only 47 lunations apart. They cannot both be restarts in the mixed model. Here they constrain the calendar and have no other role.

## 1. The arithmetic

The inputs are local mean solar dates at peak overlap, with a midnight boundary and Julian labels. The same label is obtained in each of 72 northern settings per event. The continuous input to the rounding rule is `a n + c`, with mean month a in days, month index n and one fixed offset c. Write `f(n) = floor(a n + c)`. Rounding to nearest is included through a change of c. Fix June 931 at day zero, so `0 ≤ c < 1`.

| Julian date | Months n | Days from 931 | Role |
|---|---:|---:|---|
| 18 June 931 | 0 | 0 | Reference |
| 18 April 1018 | 1,074 | 31,716 | Earlier date |
| 3 February 1022 | 1,121 | 33,103 | Earlier date |
| 10 September 1048 | 1,450 | 42,819 | Check after calculation |

From April 1018 we know `1074a + c ≥ 31716`. Thus `a > 31715/1074`. From February 1022, `1121a + c < 33104`, so `a < 33104/1121`. Extend the first lower bound by 376 months and the second upper bound by 329.

`31716 + 376 × 31715/1074 < 1450a + c < 33104 + 329 × 33104/1121`

The real value lies strictly between **42,819.2029** and **42,819.6254** days. Only **42,819** survives rounding down. The family is nonempty. For example, `a = 1447/49` with `c = 6/49` fits all three inputs.

Each date carries information in this small example. Keep just 931 and 1018 and the result can be 10 or 11 September. Keep 931 and 1022 and it can be 9 or 10 September. Keep the 1018 and 1022 day labels alone with a free origin and 15 possible days remain. Allow each of the three input dates to move independently by one day and the range becomes **8–12 September**. Of 27 input edits, 12 are inconsistent, nine admit several days, two force 10 September and four force another day.

[The date intervals](results/evidence/route_targets.csv) · [All edits and omissions](results/evidence/date_1048.csv) · [NASA 901–1000](https://eclipse.gsfc.nasa.gov/SEcat5/SE0901-1000.html) · [NASA 1001–1100](https://eclipse.gsfc.nasa.gov/SEcat5/SE1001-1100.html)

## 2. How easy is it to choose a successful example?

Use any positive geometric overlap at the four northern points, S5 rotation and a 3° cutoff. Retain only earlier events between 329 and 1,450 lunations before the target. This interval was chosen to span the original three dates. The 34 candidates for September 1048 yield 5,984 triples.

| Outcome using exact input dates | Triples |
|---|---:|
| Every compatible calendar gives 10 September | **94** |
| Every compatible calendar gives one other day | **30** |
| More than one possible day | 5,778 |
| No common constant month fits the three dates | 82 |

A counterexample uses November 932, February 956 and September 981. All the calendars fitting that triple give **9 September**, one day early. Choosing the oldest, middle and latest candidates by position yields June 931, May 979 and February 1022. This fixed choice permits two days. The viewer recalculates the interval for any triple. With a one-day input tolerance none of the 5,984 choices forces a single day.

**Transfer to 1151–1500.** Apply the same procedure to 127 distinct northern eclipses. The 674,152 triples are highly dependent. For 121 events at least one triple forces the right day and for 106 at least one forces a wrong day. **104 events have both kinds of triple.** The fixed oldest, middle and latest rule gives a unique day just once, correctly on 29 July 1478. It leaves the other 126 ambiguous. These results quantify the risk of choosing the three dates with the answer in view.

Another control holds the three **lags** fixed at 1,450, 376 and 329 lunations. Among 361 northern events with room for those lags in the 356–1500 frame, just five also have local eclipses at all three earlier months. They force the right day in 994, 1048 and 1102, and leave two days in 1200 and 1254. Switching to global TT labels, 1,506 of 2,439 have all three earlier global events. Of these, 310 force the correct day, 94 force a wrong one, 785 are ambiguous and 317 have inconsistent inputs. The two populations answer different questions.

[The 34 inputs](results/evidence/date_earlier.csv) · [Every triple](results/evidence/date_triples.csv) · [Later targets](results/evidence/date_selection.csv) · [Fixed lags](results/evidence/date_lags.csv)

## 3. What survives a search over calendars?

First use the repeating [49-month rule](LUNAR_MODELS.md). At the **931** epoch the exact 797 and 1018 intervals require `b ≤ 7` and `b ≥ 6`. Both b = 6 and b = 7 also give the September 1048 day. The residues in the 1116 test refer to a different epoch. Neither 797 nor 931 is an attested restart.

The two positions pass seven further day checks, July 790, April 823, May 830, March 964, February 1022, April 1083 and January 1116. These comprise the remaining dates in the three earlier pairs, the alternate locally possible issuer and the preferred endpoints. Of the 90 previously selected dates, three were part of the first four. Both positions give 73 of the remaining 87 days exactly and all 87 within one day. The seven additional cases overlap this set. They are not independent replications.

Now test every reduced mean `p/q` with `q ≤ 405` and every distinct starting position of a floor calendar. A position is represented by `floor((pn + b)/q)` with integer b from zero to q − 1. The reference day in June 931 stays fixed. The ±1 column gives the other day labels a tolerance of one day.

| Requirements | Exact ratios | Exact clocks | Ratios at ±1 | Clocks at ±1 |
|---|---:|---:|---:|---:|
| 797, 931, 1018 and 1048 | 21 | 1,155 | 92 | 15,702 |
| Add the seven dates | **5** | **39** | 65 | 11,510 |
| Union with the prior 90, 94 distinct dates | 0 | 0 | 23 | 3,615 |

Removing September 1048 from the first set leaves 4,442 exact clocks. Removing it from the second leaves **the same 39 clocks**. The difference follows from the availability of February 1022. The five exact ratios are 1,447/49, 6,733/228, 8,180/277, 9,627/326 and 11,074/375. These four longer fractions serve as mathematical controls. We have no evidence of their historical use.

For the 94-date set even an unlimited denominator cannot save an exact floor rule. From 12 April 777 to 26 August 778 there are 501 days in 17 months, requiring `a < 502/17`. The following 188 months to 8 November 793 take 5,553 days, requiring `a > 5552/188 = 1388/47`. That lower bound exceeds the upper bound. All three local day labels are stable across the 72 settings. This is a rejection of exactness, not of approximate forecasts.

[Pattern checks](results/evidence/route_residues.csv) · [Slope limits and ratios](results/evidence/clock_limits.csv) · [Drop one date](results/evidence/date_ablation.csv) · [Search plan](CLOCK_CONTROL.md)

## 4. What do the eight offsets discriminate?

Keep all 39 clocks without further adjustment. At the 139 occurrences of the eight [phase-sensitive offsets](EVIDENCE.md) for the 1083 and 1116 endpoints, the two 49-month positions disagree only on **19 August 426, 23 February 890 and 21 May 1175**. None has a northern overlap in the continuous S5 ±300 s test at the four points. Of the 11 occurrences with such an opportunity, the 39 clocks disagree only in September 397 and May 1204. All give dates within one day of each local peak. The two mean-month positions cannot be distinguished using these local events. The ordered **warning months** still differ between phases.

The 39 models also stay within one day for all 146 earlier northern events in 356–789 and all 127 later ones in 1151–1500 under S5 and a 3° horizon. Exact scores are much more variable.

| Comparison, number of exact days | 1,447/49 with b = 6 | 1,447/49 with b = 7 | Best of the other 37 |
|---|---:|---:|---:|
| 356–789, any overlap, 146 events | 123 | 122 | 97 |
| 356–789, at least 50%, 64 events | 56 | 55 | 42 |
| 1151–1500, any overlap, 127 events | 101 | 98 | 72 |
| 1151–1500, at least 50%, 53 events | 42 | 40 | 32 |

This measures the calendar's ability to date known eclipse months under a restrictive exact calibration. Other periods become available if that calibration changes. Neither old calendars nor local maxima are assumed to use the midnight day boundary in practice. The earlier time block includes three of the dates in the exactness counterexample. The later period is outside the eleven dates but its solar geometry was examined earlier in the project.

**A more useful archival target** would specify that an old warning at month 376 remained valid after a new table began, or give an actual starting month and a dated instruction for an adjustment. An additional retrospective fit to 10 September alone would provide weak evidence.

[All 139 occurrences](results/evidence/clock_eight.csv) · [All 39 scores by period and criterion](results/evidence/clock_transfer.csv) · [Each event](results/evidence/clock_dates.csv) · [How to reproduce](EVIDENCE_METHODS.md#three-dates-and-constant-months)

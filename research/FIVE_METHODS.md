# How to check the five-warning tests

*27 December 2026 · [Findings](FIVES.md) · [Sources](FIVE_SOURCES.md) · [Interactive tests](five.html)*

## Reproduce from the archive

Use Python 3.10 or newer with assertions enabled, on a CPU. From the extracted directory run these short checks against the included inputs and outputs.

```sh
python3 -B check_five.py
python3 -B check_five_extension.py
python3 -B check_monuments.py
python3 -B check_periods.py
python3 -B verify_five.py
```

The first four are independent implementations using only the Python standard library and no imports from the research programs. They share some inputs and precomputed geometry. They cannot independently vouch for the readings or the ephemerides. The fifth checks internal consistency including 2,902 forward comparisons. For a complete offline recomputation of all studies and all four single-file HTML viewers use the following.

```sh
python3 -B reproduce.py
sha256sum -c outputs.sha256 --quiet
```

The last command uses GNU coreutils. The checks in [reproduce.py](reproduce.py) pin each numerical input set and the successive design notes. The 27 December build covered 495 generated CSVs, including 203 for this study, and four HTML files. On 27 December 2026 the first 498 outputs were regenerated on Linux with Python 3.14.11 in 5 min 20 s after removing the entire results directory and all four HTML files from a clean extraction. The subsequent Glyph X table was generated in the same extraction in a second step. All 499 digests matched. The current runner includes both steps. Other math libraries can round last digits differently. Review differences before replacing a digest. The typeset PDFs and prose are separate from the numerical manifest.

The viewer opens directly from disk and embeds the calculations it needs. External source links are optional. If already available, Playwright and Chromium can run [the optional browser audit](viewer/verify_five_browser.py) with `python3 -B viewer/verify_five_browser.py`. Set `CHROME_BIN` to an existing compatible executable if necessary. Tests disable the GPU, block external browsing and compare eight calendar settings, 720 CSV results, 144 run and marginal results and 2,880 independently replayed cases. The optional [brief generator](viewer/print_five.py) uses ReportLab and Liberation fonts. It is outside the standard-library numerical rebuild.

## Final verification of station 65

The [updated manifest](outputs.sha256) covers 537 CSVs and four HTML files. Run `python3 -B verify.py --station65` for the independent check of the Copán bounds, four subtotal sets, D54a numbers, omitted-column fits and two eclipse dates. The full `verify.py` includes this check. The offline viewer builds from the same checked inputs. [The report](RESEARCH.md#station-65) separates date labels from elapsed dynamical time.

The [design](SIXTY_FIVE_DESIGN.md) and [input hashes](station65_inputs.sha256) identify the supplementary calculations under `results/correction`. The [inscription index](data/correction/inscriptions.csv) refers to [Villaseñor Montiel, pp. 235–250](https://tesiunamdocumentos.dgb.unam.mx/ptd2013/mayo/0695446/0695446_A5.pdf#page=98). The [older transcription](data/correction/teeple.csv) refers to [Teeple, Table 3](https://www.mesoweb.com/publications/CAA/CAA02.pdf#page=25). These compilations overlap. The supporting tables are exploratory. None supplies a surviving instruction for correcting column 11.

## Definitions and fixed inputs

1. A station is a position in the conventional 405-lunation table, numbered by elapsed moons. Column 4 is month 23. Column 23 is month 135. Month 405 is retained as the last issue. A hypothetical origin at zero is counted only where indicated.
2. A run is a maximal string of selected positions on the same six-month progression. An exact five at `m` has all of `m + {0,6,12,18,24}` and neither `m−6` nor `m+30`. Events on other progressions need not be absent unless testing consecutive catalog events. For cyclic repetition take residues in 1…period. For dated samples require both outside positions to be in range. No additional run can be inferred at a censored boundary.
3. The [69-position map](data/stations.csv) fixes the month labels for the main analysis. One of the nine groups crosses 405. The candidate family takes one contiguous segment of length 5, 6 or 7 in each maximal group of the full map. This precludes completely missing groups, holes within a group and new entries. It is a structural prior, not a reading of a written rule.
4. For day names use the [Guthe transcription](data/evidence/guthe_1921.csv) and a 260-day cycle. `raw` uses readable complete names without filling gaps, `bridge` fills 106 and 111 from the adjacent intervals, and `edited` uses all amended first names. With `bridge` the first names 8 Caban and 13 Chicchan follow independently of a global fit. Incomplete positions left unconstrained can still be active. Partial-sign tests impose additional restrictions separately.
5. The three day registers are `labels` (amended first names lifted relative to 11 Manik), `fig1` (the reference cumulative days) and `guthe` (amended upper totals). The first two differ at 35. The first and third differ by one day from 135 onward. The endpoint totals are 11,959, 11,959 and 11,958, respectively. The 11,960-day repeated calendar is a separate test. [All clocks](results/five/clocks.csv)
6. The four comparison lists each have 55 positions. The two switches in the viewer perform manual edits on top of them. A toggle does not refit a window.

| Code | Starting point | Added months | Removed months |
|---|---|---|---|
| `base55` | Published Figure 1 intended positions | — | — |
| `band5` | Reference | 23, 158, 246, 293, 381 | 106, 194, 241, 329, 376 |
| `band6` | Five swaps | 111 | 59 |
| `upper3` | Reference | 23, 158, 293 | 106, 241, 376 |

## The constraint and its scope

For month `m` in column `c`, compute `r(m) = D(m) − c × N` with `N = 173.30906` days. For first names, use the equivalent signed difference from 11 Manik on the 260-day circle. One common interval of width `W = 23.55` must contain the selected residuals. Positions on its edges qualify. Some tests allow arbitrary omissions among eligible months. A **complete** screen takes every eligible candidate. This distinction is crucial. The calculations use integer units of 0.00001 day for these quantities. The many digits show arithmetic margins, not historical measurement accuracy.

The following residuals from [the repaired names](results/five/day_spreads.csv) suffice to reproduce the exclusions.

| Month | Residual, days | Separation from 23 |
|---:|---:|---:|
| 23 | −14.23624 | 0 |
| 65 | +12.60034 | 26.83658 |
| 106 | +10.43692 | 24.67316 |
| 194 | +9.80102 | 24.03726 |
| 200 | +13.49196 | 27.72820 |
| 206 | +17.18290 | 31.41914 |
| 241 | +11.32854 | 25.56478 |

Any 23-containing subset must omit 106 and 241. Each is the final member of a six-position written group. At least five must survive by hypothesis. Thus the two runs are exactly 76–100 and 211–235. Separately, none of 194, 200 or 206 can intervene between 188 and 211, so the jump there must be at least 23 moons. The actual alternatives on these names jump 679 days. This second exclusion breaks the usual 11/17 rule even if one accepts five.

### Enumeration and sensitivity

[The counting program](five_layouts.py) propagates counts around the cycle, retaining the last selected position, count, number of fives and extreme residuals. A separate join of two parts scores every length-55 combination. [An independent calculation](check_five.py) counts paths within circular intervals by requiring their leftmost selected point and subtracting paths without it. See [variable sizes](results/five/counts.csv), [width limits](results/five/layout_limits.csv) and [explicit controls](results/five/layout_examples.csv).

* All group shapes give 31,492,800 lists of all sizes and 1,008,270 lists of 55. If 11/17 jumps and 23 are required but names are ignored, 1,652 of the size-55 lists qualify. Five of those have **no** fives.
* Without the 11/17 restriction, the raw test permits 52,488 lists containing 23 over all sizes. Of these, 54 have only one five, including 18 of size 55. The two local repairs leave 14,580 with 23 out of 70,713 total. All require at least two fives. With the full edited reading the same 14,580 remain among 78,732. At 55 there are three lists on either repaired reading, including two with 23. The raw reading admits 158 total at 55.
* With 55 positions, 23 and 11/17 jumps, the minimum widths for two, one and zero fives are respectively 24.03726, 24.67316 and 25.56478 days on edited names. Using the amended upper totals instead admits `upper3` with two fives, regular jumps and width 23.36240. Moving the one-day correction through all 70 cuts leaves 449 list-and-cut combinations of size 55 with 23. All require the two fives. Only 315 have standard day intervals throughout. [Register comparison](results/five/clock_layouts.csv) · [Sliding cut](results/five/sliding_day.csv) · [Candidates](results/five/sliding_lists.csv)

### Test the unlisted neighbors

For 70 the implied calendar day is `D(71)−29` or `D(71)−30` at nodal index 12. For 205 use `D(206)−29` or `D(206)−30` at index 35. In the principal clocks these residuals lie between 23 and 76 or between 23 and 211. Any complete window including the two endpoints must include the intervening candidate too. This inference only operates when the candidate set is expanded beyond the written map. [Bounds](results/five/shift_148.csv) · [All-month screen](results/five/all_months.csv)

Fold the table by 135. Twenty-two residues have all three written copies. The 70, 205, 340 class has only 340. The 71, 206, 341 class lacks 341. Exact 135-month periodicity requires a multiple of three positions. Removing 340 from the reference gives a periodic 54. Adding 70 and 205 to `band6` or `upper3` yields a periodic 57 with no exact five. The former arises in all three full grids, the latter in the upper calendar. A 405 repeated forecast with any such exactly periodic set is indistinguishable in months from three repeats of 135. [Fold](results/five/fold.csv) · [Closest periodic alternatives](results/five/symmetric.csv) · [Scores](results/five/symmetric_scores.csv)

### An independent bound using lunar time

On an uninterrupted sequence of conjunctions the adjusted displacement between the two excluded flanks must exceed `W`. With a fixed mean month of 29.53059 days the change over 36 months is `36 × 29.53059 − 6 × 173.30906 = 23.24688` days. This is too short for a full window. Variable months do allow **one** exact five. In the 49-month family 5 of 49 rotations permit it. Among 19,753 NASA spans with UT minute resolution, 7,475 satisfy the duration inequality. [Model clocks](results/five/clock_totals.csv) · [Bounds](results/five/timing_bounds.csv)

For **both** fives 135 months apart, one center must leave 106 above and 205 below the window. Their indices differ by 17. Therefore `D(205) − D(106) < 17 × 173.30906 − 23.55 = 2922.70402` days. The smallest 99-month NASA span here is 2923.27986 days. On 19,571 aligned trials, independent centers permit both in 1,169 cases and a common center in zero. The modeled crescent calendar in Supplement S2 gives 415 separate and two shared cases out of 7,834. Neither shared case permits 23 too. Their origin indices on the S2 scale are 6,335 and 7,004. The S2 calendar is a modern reconstruction. These are independent timing models for the assumed mechanism, not independent texts. [Direct windows](results/five/paired_fives.csv) · [Span extrema](results/five/duration_bounds.csv) · [Exceptions](results/five/pair_exceptions.csv)

## Scoring and comparisons

A fixed rule starts at `a + j × s` with `s` equal to 223, 358 or 405. A station `m` alerts at that origin plus `m`. The primary rule `retain` keeps each table through 405. Under `replace` include `m ≤ s`. Under `through18` include `m ≤ s + 18`, still capped at 405. Mixed rules M1–M5 place one 223 among four 358 steps. The absolute month is the unit of cost. Union duplicate alerts before counting. Long forward tests begin after any initially overlapping launches have expired. A historical backcast explicitly extends the chosen phase backward. First-pass tests from 755 and 926 start at zero with no negative-time table.

The primary solar test covers 4,329 lunations from `k = −10500` to `−6172`. [Inputs](data/restarts/new_moons.csv) and [computed solar circumstances](results/evidence/sky.csv) fix the target months. Any of the four northern sites with disk overlap at solar altitude ≥3° on S5 qualifies. Other views use ≥25% covered area, any eclipse worldwide, the wider spatial test in [CAPACITY.md](CAPACITY.md), or local umbral geometry at Copán. Candidate sites, seasons, thresholds, rotation alternatives and lists are dependent. A match within a month, a matching day name, a geometric opportunity and an observation are different outcomes.

For a target set `T` and distinct alerts `A`, hits are `|T ∩ A|`, misses `|T − A|`, unmatched alerts `|A − T|` and efficiency `100 × hits / |A|`. The scored comparison of 358 against each rival uses the same target and origin for all three. In the name test the three names stay fixed. In the retimed test the clock advances to the next launch using a rounded mean elapsed day count, then the table offsets yield a three-day set. The first, second or last row is fixed for the entire replay. [Fixed labels](results/five/fixed_names.csv) · [Clock tests](results/five/date_tests.csv)

**Null and selection controls.** Rotate the observed target over all 4,329 cyclic shifts, preserving its spacings around that circle. The 358 reference at each preferred origin reaches its largest hit count at just one shift. Yet the difference against 223 from 1116 is at least as large on 587 shifts, with at least that efficiency gain too on 522. Absolute alignment and relative performance ask different questions. Cutting and rejoining the time series can create artificial endpoints. Related starting years and known prior results rule out interpreting these counts as calibrated significance levels. [Rotations](results/five/rotations.csv) · [Gains](results/five/rotation_gains.csv) · [405-month blocks](results/five/rotation_blocks.csv) · [52 other start tests](results/five/origin_scores.csv)

## Where to look in the code

| Question | Programs | Key output |
|---|---|---|
| Layout and overlap | [Shared terms](five_core.py), [shape enumeration](five_layouts.py), [retention](five_retention.py), [schedules](five_schedules.py) | [Groups](results/five/groups.csv), [streams](results/five/streams.csv), [scores](results/five/forecasts.csv) |
| Names and missing months | [Calendar](five_calendar.py), [joint windows](five_pairs.py), [structure](five_structure.py), [fold](five_fold.py) | [Day spreads](results/five/day_spreads.csv), [symmetric alternatives](results/five/symmetric.csv) |
| Thresholds, phases and controls | [Sensitivity](five_controls.py), [transfer](five_transfer.py) | [Geometry](results/five/geometry_scores.csv), [origins](results/five/origin_rank.csv) |
| Xultun and Madrid | [Tail](five_xultun.py), [Madrid](five_madrid.py), [chronology](five_bricker.py), [families](five_family.py), [1997 tables](five_bbw.py), [mixed gap](five_gaps.py), [time](five_continuity.py) | [Xultun phases](results/five/xultun_phases.csv), [Madrid scan](results/five/bbw_scan.csv), [bounds](results/five/gap_limits.csv) |
| Copán geometry and five millennia | [Ten dates](five_lunar_case.py), [catalog](five_catalog.py), [returns](five_returns.py), [local dates](five_lunar_dates.py), [civil dates](five_civil.py), [926](five_926.py) | [Catalog](results/five/catalog_pairs.csv), [return tests](results/five/catalog_transfer.csv), [926 fits](results/five/handoff_align.csv) |
| Calendar and monuments | [520 days](five_520.py), [readings](five_stelae.py), [absolute dates](five_absolute.py), [755](five_755.py) | [Records](results/five/stelae_intervals.csv), [ordinary calendar](results/five/stelae_absolute.csv), [visibility](results/five/epoch_sensitivity.csv) |
| Four Copán records and neighbors | [Neighboring texts](five_adjacent.py), [periods](five_periods.py), [changed group counts](five_stress.py), [Glyph X](five_glyphs.py), [independent recurrence](check_periods.py) | [Intervals](results/five/period_cases.csv), [all group counts](results/five/period_free.csv), [day variants](results/five/period_short_days.csv), [panel tests](results/five/period_extra.csv), [head classes](results/five/glyph_controls.csv) |

For the [four-record analysis](COPAN_PERIODS.md), the main program enumerates the placements of five-month intervals separately inside each arc. Choices inside one group fix the date of a record, the group length and the sum required from subsequent groups. The independent verifier advances by five or six months from each allowed boundary and tracks the entire set of reachable day sums and origin offsets. It counts each sequence once even if many monthly fillings work. It checks the 226 control periods, the extra readings under the stated exclusions and each explicit 223-month example. The four-record calculation assumes periodic repetition. The three-record Glyph X check separately propagates reachable days through month 94 without a period. The checks share the transcribed readings.

## Sequence of decisions

[Initial design](FIVE_PROTOCOL.md) followed the existing fourteen-station study. The extensions were recorded locally in stages after observing earlier results. See [other witnesses](FIVE_WITNESSES.md), [clocks](FIVE_CLOCKS.md), [Madrid](FIVE_MADRID.md), [day families](FIVE_FAMILY.md), [controls](FIVE_CONTROLS.md), [folding](FIVE_FOLD.md), [1997 article](FIVE_BBW.md), [five-month gaps](FIVE_GAPS.md), [continuity](FIVE_CONTINUITY.md), [added centuries](FIVE_CATALOG.md), [transfer](FIVE_TRANSFER.md), [926](FIVE_926.md), [520 days](FIVE_520.md), [inscriptions](FIVE_STELAE.md), [absolute origins](FIVE_ABSOLUTE.md), [755](FIVE_755.md), [neighboring dates](FIVE_ADJACENT.md), [four-date restrictions](FIVE_PERIODS.md), [extra groups](FIVE_STRESS.md) and [head classes](FIVE_GLYPHS.md). The hypotheses evolved. These notes document choices and prior knowledge. Hashes cannot establish a public registration date. The positive 755 and 926 examples are exploratory.

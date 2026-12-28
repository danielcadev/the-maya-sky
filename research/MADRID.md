# Five eclipses in the Madrid Codex?

*27 December 2026 · [Main result](FIVES.md) · [Change the date tolerances](five.html#witnesses) · [Source register](data/madrid1997/references.csv)*

## Why this is the closest parallel

[Bricker, Bricker and Wulfing 1997](https://articles.adsabs.harvard.edu/pdf/1997JHAS...28...17B#page=15), printed pp. S29–34, Tables 3–5, propose five successive eclipses and discuss why the sequence would stop at five. The article predates the 2011 book. We inspected the article directly. The book's Table 11-17 is known to this audit through [Milbrath 2017](https://doi.org/10.1017/S0956536117000189), pp. 491–493. The three publications are linked by their interpretations.

The [Madrid facsimile](https://www.famsi.org/mayawriting/codices/pdf/1_madrid_rosny_bb_pp.01-21.pdf) gives ritual dates, imagery and an arrangement on pages 12b–18b. The hypothesis traverses a reconstructed 260-day almanac three times. The reading of images, the passes, the target ranges and the absolute years are separate inferences. The authors use Dresden intervals in their construction. The calendar can encode a commensuration without instructing anyone to issue five alerts. The [rival weather interpretation](https://doi.org/10.1017/S0956536116000444) is another reason to keep the function open.

The proposed intervals of 177, 177, 148 and 177 days give **0, 6, 12, 17, 23** in months. They are exactly the opening of the conventional Dresden map, including zero. The strict test in our project uses four six-month gaps and spans 709 days. The first gives a possible role to a terminal 23. The second puts its fifth alert at relative month 24.

## Separate the printed tables

Set 13 Manik at day 0 on 13 October 924 Gregorian, correlation 584283. Repeat each row at 65 days. Read 12b as row days 1–13, 13b column 7 at 20 and 17b columns 1–2 at 51–52. The passage number and row select which occurrence. Day offsets below give elapsed days. [Input](data/madrid1997/targets.csv) · [Recalculation](results/five/bbw_targets.csv)

| Event | Target offset | Hypothetical, Table 3 | Civil offset, Table 4 | Gregorian conjunction day at Uxmal | Name |
|---|---:|---:|---:|---|---|
| 1 | 20 | 20 | 22 | 924-11-04 | 9 Muluc |
| 2 | 196–208 | 197 | 199 | 925-04-30 | 4 Cimi |
| 3 | 376–377 | 374 | 377 | 925-10-25 | 13 Kan |
| 4 | 521–533 | 522 | 524 | 926-03-21 | 4 Chuen |
| 5 | 701–702 | 699 | 701 | 926-09-14 | 12 Lamat |

* The third and fifth hypothetical positions are two days short of the proposed glyph range. The actual first day is two days beyond the proposed 13b marker, at the first position of 14b. The four printed civil intervals recalculate to 177, 178, 147 and **177** days. Table 4 prints 178 for the last. The first mark in Table 5, 2 November, is the hypothetical one. The first actual eclipse is 4 November.
* The printed Long Counts at events 2 and 5 differ from their calendar dates by −1 and +1 day. At event 3 an 18 in the 20-day place carries to 10.4.17.0.4. Keep the printed and normalized values apart. These are features of the modern tables. [Audit of all fourteen entries](results/five/bbw_table5.csv)
* Fitting the year offset to 1 Pop at +72 days and 1 Yax at +252 gives a one-based month day of `1 + ((LC + 346) mod 365) mod 20`. This reproduces all five reported Haab dates, and thirteen of fourteen Table 5 entries including the constraints. The exception is the first seasonal entry at 10b. The rule is fitted internally. It is not a universal calendar prescription.
* [NASA entries 06952–06956](https://eclipse.gsfc.nasa.gov/SEcat5/SE0901-1000.html) are consecutive worldwide solar eclipses. The last catalog day is 10 September 926 Julian, 15 September Gregorian. Uxmal's civil new moon falls a day earlier. **Zero of the five** have a modeled solar overlap in the project's four northern locations under the primary criterion. Uxmal dates are calendar conversions even when an eclipse is invisible there. [Calendar comparison](results/five/bricker_dates.csv)

## Does the match require 924?

We scanned all global solar catalog sequences ending by 1500 with the mixed lunar offsets. A trial is assigned to its specified row and pass and to a day 0 bearing the name 13 Manik. We allow a distance of two days from each target range in this scenario. That allowance and the use of contemporary catalog times are our operational definitions. The test has no claim to replicate an unavailable numerical search in the 2011 book.

| Catalog test with correlation 584283 | Candidates | Pass |
|---|---:|---:|
| First event in 301–899, extra eclipses allowed | 300 | 0 |
| First event in 900–1500, extra eclipses allowed | 301 | 9 |
| Same later interval, require five consecutive eclipses | 60 | 2, starting in 924 and 964 |
| Same 60 and both seasonal markers at exact columns | 60 | 0 |
| Same 60 and one-column latitude at the second marker | 60 | 1, starting in 924 |

The nine starts are 924, 931, 939, 957, 964, 990, 997, 1062 and 1095. All are related to the first by combinations of 405 and 88 months. Thus multiple near-matches can belong to the same lunar pattern. Using Uxmal conjunction days leaves eight of 301 at the two-day tolerance. Report both clocks. [All scans](results/five/bbw_scan.csv) · [Nine witnesses](results/five/gap_nine.csv)

The 924 model places 1 Pop on row 2 of 12b. Then 1 Yax lands on column 7 of 17b, beside columns 5–6. It needs the one-column allowance. Under that wider seasonal filter there are twelve eligible later starting calendars. The first eclipse by itself at the first marker within two days already picks out 924 among them. Those five dates cannot provide five independent confirmations of the chronological anchor. [Seasonal controls](results/five/bbw_seasons.csv) · [Full calendar windows](results/five/bbw_calendar.csv)

The adjacent catalog events miss the nearest repeated marker by 11 and 14 days. A hypothetical 147- or 148-day extension in either direction would reach a 12b interval if another pass were allowed. The proposed stopping point therefore depends on the permitted interval and traversal. Rotating the 709-day sequence through all 260 possible day phases gives **zero** matches to all five markers, even at ±3 days. [Boundary arithmetic](results/five/bbw_flanks.csv) · [Rotations](results/five/bbw_rotations.csv)

## Could the Dresden warning models issue the mixed five?

We asked a deliberately easier question first. Permit any launch phase and let either of two overlapping tables issue each warning. The origins can differ by 223, 358 or 405 months. No third table can participate because 2 × 223 exceeds the 404-month range of written positions plus the 23-month span. On the 69 positions there are **137 distinct five-entry assignments** after pooling the rules. Of these, 25 use 23 somewhere and nine end there.

| Restart | Assignments | Minimum common width on repaired names | Minimum when 23 is used |
|---|---:|---:|---:|
| 223 | 113 | 24.56478 days | 25.30906 days |
| 358 | 31 | 25.30906 | 25.30906 |
| 405 | 9 | 25.30906 | 25.30906 |

All exceed the working 23.55-day width. This result already follows from the single five-month gap. The two stations must be five apart modulo the launch period. Enumerate these pairs and take their smallest adjusted spread. Requiring 23 anywhere in the full sequence raises the lower bound for 223. With a continuous time coordinate, five moons would have to last at least 173.30906 − 23.55 = **149.75906 days**. The maximum in 19,784 NASA spans here is 148.77083. A one-day error can matter. [Exact bounds](results/five/gap_limits.csv) · [Durations](results/five/gap_duration.csv) · [Independent implementation](check_five_extension.py)

The exclusions have limits. Using the rival upper totals and rounding the node step to 173.31 permits 16 assignments under 223, all omitting 23 as an issuer, with at most 54 eligible entries. Permitting arbitrary completions of incomplete readings also changes feasibility. Allowing **different lists on successive launches** admits three phases of 223 and one of 358 with the repaired lists and retention. In each rule one placement uses 23 as the **fourth** warning. The full-list shifts need a center change of at least 2.01478 days. The tabular displacements are only 0.25572 and 0.14734 days. A reset that generous is an additional hypothesis. [Completion limits](results/five/gap_capacity.csv) · [Partial signs](results/five/gap_partial.csv) · [Switches](results/five/gap_switches.csv) · [Drift](results/five/gap_motion.csv) · [Continuous clocks](results/five/gap_carry.csv)

Activating the opening directly in the reference adds 17 and 23. With 358 this costs 24 extra alerts for no extra hit from 1083 and one from 1116. The opening zero is an assumed event in this comparison. [Scores](results/five/bricker_models.csv)

## An independent published selection of later dates

[Milbrath 2016, pp. 20–21 and note 7](https://revistas-filologicas.unam.mx/estudios-cultura-maya/index.php/ecm/article/download/738/764/990) and [2017, Tables 1–2](https://www.academia.edu/36311988/MAYA_ASTRONOMICAL_OBSERVATIONS_AND_THE_AGRICULTURAL_CYCLE_IN_THE_POSTCLASSIC_MADRID_CODEX) discuss events on related day names. The June 1452 and March 1485 pair depends on the day boundary. The morning convention gives 1 Cimi and the noon alternative gives 13 Chicchan. The December 1452 event in the separate interpretation is not a locally visible member of that pair.

Milbrath's eight selected dates match all eight occurrences of 1 Cimi, 2 Manik or 3 Lamat among 61 Uxmal solar events above the 0.25 linear magnitude threshold in 1301–1520 on our 584283 clock. A 25% **area** cut is different. It keeps four of the eight in the four-site union. The selected names form the month-23 triplet, but a fixed 405 replay from either preferred start places the events as follows.

| Position | Julian dates | Middle name |
|---|---|---|
| 340 | 1372-09-27, 1405-06-26, 1438-03-25, 1470-12-22 | 3 Lamat |
| 23 | 1412-08-07, 1510-11-01 | 2 Manik |
| 111 | 1452-06-17, 1485-03-16 | 1 Cimi |

Positions follow one another by +88 modulo 405. All eight hit their own middle name. Only two fall at 23. In the six-swap replay 358 covers all eight months without using 23 for any of them. If one recalculates the day names at restart, both 358 and 405 can match all eight. A retrospective sample selected by name is a poor way to rank independent predictions. In 1151–1500 all 33 same-site pairs separated by 405 moons repeat a day name on this clock. The 11,960-day return is exactly 46 × 260. Inspect the [eight dates and the control](results/five/family_dates.csv), [thresholds](results/five/family_totals.csv), [issuers](results/five/family_models.csv), [retiming](results/five/date_tests.csv) and [calendar returns](results/five/same_totals.csv).

Holding the selection fixed outside 1301–1520 gives one joint match in 55 Uxmal events in 1083–1300. Among 88 events in 1521–1900, two occupy the three chosen month positions and only one has a name in the triplet. The 10 September 1550 event at position 111 bears 13 Chicchan. It still lies in the three days beginning at that position. A match to the local triplet of 111 differs from a match to the triplet of 23. [Out-of-period counts](results/five/triplet_transfer.csv) · [Dates](results/five/triplet_dates.csv)

This set of eight dates is unrelated to the eight phase-sensitive offsets in the [September 1048 study](ORIGINS.md).

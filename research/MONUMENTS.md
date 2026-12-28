# The 23 between two dates at Copán

*27 December 2026 · [Main result](FIVES.md) · [Interactive comparison](five.html#monuments) · [Sky at the proposed epoch](FIVE_LUNAR.md) · [Add Stela A and the other panels](COPAN_PERIODS.md)*

**Which 23?** A count difference at Copán can imply **23 months from one group start to the next measured start**, with intermediate groups unrecorded in these three texts. If the first boundary is zero, the endpoints in question are 65 and 88. An additional model is needed to place a boundary at month 23 from zero. A further assumption would turn a calendar boundary into an eclipse warning.

**Earlier diagram located · 28 December.** [Gaida and Tear, Tables 15–16](https://publications.dainst.org/journals/bava/article/download/5248/9165#page=51) already illustrate the group order with each short interval in second place. With an origin at the first boundary, their Copán order contains 23, 65 and 88 and differs from the first 16 Dresden endpoints only at 11 versus 12. [Priority review](PRIORITY.md) · [Comparison](data/priority/gaida_tear.csv)

## What the monuments can constrain

The [six records](data/monuments/stelae.csv) separate the dated inscriptions, uncertain readings and the older entries. The dates refer to events represented by texts, which may be retrospective. Glyph D/E gives information about lunar age, C about position in a group, A about a length in days. This calculation uses published numerical readings. It cannot authenticate or decipher damaged signs. [Sources with locators](data/monuments/sources.csv)

| Text | Long Count | Trial age | C | A | Important qualification |
|---|---|---:|---:|---:|---|
| Copán, Stela M | 9.16.5.0.0 | 2 | 5 | 30 | Compare 5 days. Both ages have been considered. |
| Copán, Stela N | 9.16.10.0.0 | 1 | 1 | 30 | The invisibility sign leaves the exact age open. |
| Copán, Temple 11, panel 2 | 9.16.12.5.17 | 11 | 6 | 30 | Retrospective. The C head is uncertain. Use the coefficient alone. |
| Naranjo, Stela 13 | 9.17.10.0.0 | 27 | 4 | 29 | 7 plus 20. |
| Naranjo, Stela 14 | 9.17.13.4.3 | 7 | 2 | 29 | Accession. Compare Teeple's 3. |
| Naranjo, Stela 8 | 9.18.10.0.0 | 21 | 2 | 29 | 1 plus 20. |

The [UNAM thesis of Villaseñor Montiel](https://repositorio.unam.mx/contenidos/81795), pp. 240 and 250, records 49, 50, 52, 128–130, is the main numerical witness. Compare [the Copán manual](https://www.famsi.org/research/copan/monuments/CopanMonumentManualPart6.pdf#page=62), p. 358, block 11, for the first tying on N. [Grube, Research Note 33](https://classicmayan.org/portal/doc/248), Fig. 11e and note 4, discusses the lunar expression. His calculated age near 0.74 day under 584285 supports testing a young Moon. It does not give a written integer. The [0C in Linden](https://www.mesoweb.com/pari/publications/RT10/Linden1996-OCR.pdf#page=6) is tested literally for sensitivity. A different indexing convention need not be a different observation.

### A calculation independent of an absolute date

1. Subtract the trial age from the day count of each record. The two Copán day gaps change from 1,800 and 837 to **1,801 and 827** days.
2. Divide each by 29.53059 and round to the nearest whole moon. This gives **61 and 28**, within 0.37 day of the products. The calculation uses an approximate mean only to identify an integer.
3. Subtract the change in C between each pair. This gives 61 − (1 − 5) = **65** and 28 − (6 − 1) = **23**. The outer difference is **88**, a useful consistency check but algebraically dependent on the two parts. A shared indexing shift cancels in the differences.

The rounded primary intervals survive ±4 days. Testing M at 5 and N at −1, 0, 1 or 2 keeps 65 and 23 with C = 1. Taking N as the end of a previous lunation at 27–29 days gives 64 and 24. Literal C = 0 with age 1 gives 66 and 22. Negative age is an uncertainty probe. [All 90 interval tests](results/five/stelae_intervals.csv)

A calendar exclusively in sixes fails the primary Copán test. Restrict groups to five or six moons and 23 can only be 6 + 6 + 6 + 5 in some order. Each of four orders is possible. Start at 65 and the first intermediate boundary could be **70 or 71**. If there is only one short group in the first 65 and one in the next 23, and a final six to 94, there are 11 × 4 = **44** arrangements. For the standard nine short gaps in the Dresden table, 31 of 69 rotations permit the three C ordinals. It is unsafe to read off the position of the short gap from its total. [Partitions](results/five/stelae_parts.csv) · [44 alternatives](results/five/stelae_sparse.csv) · [Rotations](results/five/stelae_rotations.csv)

## A calendar rival that reaches 679 days

Villaseñor Montiel already discusses a scheme with 53 moons over 1,565 days, using eight groups of six and one of five. See [Table 4.3 and accompanying discussion](https://tesiunamdocumentos.dgb.unam.mx/ptd2013/mayo/0695446/0695446_A5.pdf#page=103), printed pp. 175 and 182–183, and calculations 76–77. Those two calculations start from different groups. Here we require **one phase of one repeating sequence** for all three records. This is our extra test. We use the [transcribed month lengths](data/monuments/groups.csv) of the first nine groups, truncating the ninth by one final 29-day month. Six-moon group III has 178 days, the other seven 177, the short group 148.

With the primary ages and ordinal C, phases IV through VII reproduce all three C values and both elapsed intervals exactly. Only VI and VII also give all three A lengths. With no eclipse rule at all they give the following starts.

| Rule | Opening boundaries | Boundaries from 65 through 88 | Elapsed days at 23 |
|---|---|---|---:|
| 53 months from VI | 0, 6, 12, 18, 23 | 65, 71, 76, 82, 88 | 679 |
| 53 months from VII | 0, 6, 12, 17, 23 | 65, 70, 76, 82, 88 | 679 |
| Dresden, conventional origin | 0, 6, 12, 17, 23 | 65, 71, 76, 82, 88 | 679 |

Neither calendar duplicates both parts of Dresden. Each matches one. They offer a concrete explanation for finding 23, 679 and sets of five **boundaries** together. No entry in the inscriptions identifies all intermediate days as alerts. [Shared phases](results/five/stelae_calendar.csv)

### The absolute date fails

[Teeple](https://www.mesoweb.com/publications/CAA/CAA02.pdf#page=67), pp. 51, 59, 92–93, relates Copán counts to 9.16.4.10.8, 12 Lamat, a proposed D52a base. His four inferred boundaries are 0, 1,921, 2,599 and 2,776 days later, near months 0, 65, 88 and 94. The second is two days later than the 1,919-day table point. Two boundaries come from the same Temple 11 record. [Teeple's derived dates](data/monuments/derived.csv) and [day differences](results/five/stelae_teeple.csv) are distinct from the dates inscribed.

In both exact relative fits, M is 152 days after that proposed zero. Subtract its age of 2 and the four preceding moons totaling 118. The inferred calendar origin is **+32 days**. Both 679-day points would fall at +711. Count five completed moons instead and the shift is +2, with predicted lengths 29, 29 and 29 under the implemented test. This rescue loses the A readings. The indexing question is historically consequential.

A broader exclusion lets every moon be 29 or 30 days, retains the nine group totals in any compatible cyclic starting phase with the long six allowed to move, and tests both age choices at M. **Zero** grouped assignments match the required elapsed days with a zero within ±1 day, even if A is ignored. Free the group totals while keeping 53 moons and 1,565 days and a completed-count solution at zero becomes possible. The exclusion applies to the tested grouped family only. This test does not use all glyph variants or prove that the calendrical convention was uniform. [Absolute test](results/five/stelae_absolute.csv) · [Counts](results/five/stelae_counts.csv) · [Independent dynamic check](check_monuments.py)

### Carry the calendar back to Stela A

The two working phases fit three dates. Both predict the same wrong ordinal and month length at Stela A. Treating that earlier date as a check rules out every unmodified Dresden prefix tested here under a single continuous rule. Teeple and Villaseñor both allow a change around M. The [four-record experiment](COPAN_PERIODS.md) tests what such a change would have to explain. It also shows how a calendar can recover 23 and 679 days while failing the cumulative day count at 65.

## Naranjo as an external control

[Iwaniszewski 2018, Tables 1 and 3](https://zenodo.org/records/1478674/files/23_Iwaniszewski%2018%284%29.pdf#page=3) already reports the uniform count. With 4, 2, 2 the corrected gaps 1,183 and 6,023 days give 40 and 204 months, then **42 and 204** between inferred group starts. Both are multiples of six. None of 69 Dresden rotations accommodates the three ordinals. Change the middle coefficient to Teeple's 3 while holding the trial ages fixed and 31 rotations work. A 30-month, 886-day sequence fits the new coefficients and all three A lengths in one phase with a two-day discrepancy. No exact fit is obtained for that explicit sequence. Other 29/30-day orders can fit. [Flexible calendar counts](results/five/stelae_free.csv)

Teeple's inferred first two Naranjo positions agree with months 305 and 346. The third, 9.18.9.14.0, lies 16,272 days after his zero, near **551** moons. His second-pass column 25 would give 405 + 147 = **552**. The discrepancy is 28 days on the principal day count, 26 on the amended upper total or 29 after an 11,960-day return. Across all orders of 223, 358 and 405 the possible remainders at 551 are 105, 146, 193 and 328. None is written. All four become written one month later. Teeple himself was doubtful. This challenges the particular alignment and says little about forecasting practice.

## A broader way to use the same numbers

Teeple's [Table 8](data/monuments/teeple8.csv) gives a second control. All 70 day numbers, including zero, agree with 168 plus Figure 1 elapsed days modulo 520. Starting at **column** 23, month 135, his 47 corresponding printed elapsed totals are one lower. This is unrelated to **month** 23 at column 4. His 18 geographical marks include both ends. Twelve coincide with the 14 modeled four-site events in the 1116 pass including zero. The geographic definitions differ. [Line-by-line audit](results/five/teeple8.csv)

Use either the inclusive ranges 150–184, 323–354 and 497–11, or ±18 days at 167, 340 and 514. The first comes from the table itself. The second is a symmetric 111-day control motivated by [Linden p. 354](https://www.mesoweb.com/pari/publications/RT10/Linden1996-OCR.pdf#page=12) and [Aveni, Saturno and Stuart pp. 4–5](https://doi.org/10.1177/002182861304400101). Starting at 168 both screens retain all 69 Figure 1 positions, including 23, 65, 106 and 241. They yield no exact five. Among 520 shifted origins, 10 symmetric translations produce the two target fives on the written positions. All ten include 23. Only day 352 gives those fives in a 55-position set. That is a fitted translation. [Phase counts](results/five/broad_counts.csv) · [Individual sets](results/five/broad_phase.csv)

Testing **all** rounded conjunctions from month 1 to 405 gives 86 alerts on the symmetric day-168 screen. Neither broad screen makes an exact five at any translation of this rounded cycle. For continuous six-month steps of 176–179 days the residual advances by only a few days from one seasonal arc to the next. In the tested clocks the two flanks 36 months apart differ by at most 24 days after removing 1,040 days. A run entering and leaving an entire 37-day arc would need a larger displacement. [Direct scans](results/five/broad_limits.csv) also check the unequal arcs and every translation on 19,753 NASA date windows, 8,016 Supplement S2 windows and 49 calendar phases.

Freezing this wide screen for a 358-month replay yields **127 hits in 919 warnings** from both preferred starts. The 69-position version gives 125/750 and 124/750. Teeple proposed revision with time. These are deliberately fixed controls, useful for exposing the tradeoff between broad coverage and unmatched warnings. The narrow-window conflict between 23 and 65, which needs 26.83658 days on repaired names, does not apply to this alternative. [Scores](results/five/broad_scores.csv)

# Has anyone already proved the 39-group exclusion at month 65?

*28 December 2026 · [Main report](RESEARCH.md#station-65) · [Sources and access](data/priority/sources.csv) · [Offline check](check_priority.py)*

**The closest reconstruction we found dates to 1984.** Gaida and Tear already drew a Copán sequence with boundaries at 23, 65 and 88 lunations. I found no equivalent proof that **every** 39-group order misses day 1,919 under the conditions below. The defensible candidate for a contribution is that conditional impossibility, its shorter two-record proof and the checks showing when it disappears. Priority remains open.

The 39 groups are a modern test case. No inscription examined lists them. The target is the 11th column of the table, on [D54a](https://digital.slub-dresden.de/id280742827/57), after **65 elapsed lunations**. Column 65 is a different entry.

**Follow-up.** [Stela N and the later boundaries](STELA_N.md) separates the disputed one-day reading from a test using months 94, 211 and 223. Allowing age zero solves the month-65 problem alone.

## How much was already known?

| Precedent | Scope and limit |
|---|---|
| [Guthe 1921, Table II](https://www.gutenberg.org/files/42346/42346-h/42346-h.htm#table_2) and [Table IX](https://www.gutenberg.org/files/42346/42346-h/42346-h.htm#table_9) | The total 1,919, the alignment of entry 11 with month 65 and the distinction between written and emended signs are old. The lower steps alone sum to 10 × 177 + 148 = 1,918 through entry 11. This one-day subtraction is elementary. |
| [Teeple, pp. 59–60](https://www.mesoweb.com/publications/CAA/CAA02.pdf#page=34), [Table 8](https://www.mesoweb.com/publications/CAA/CAA02.pdf#page=62) and [p. 92](https://www.mesoweb.com/publications/CAA/CAA02.pdf#page=67) | Already connects Copán M, N and Temple 11 to groups 0, 11, 15 and 16. He gives 1,919 at group 11. His inferred M and N dates are [1,921 days apart](results/five/stelae_teeple.csv). Two endpoints come from Temple 11. His four endpoints do not include A. He proposes a change at M. Preprinted August 1930, collected in 1931. [Thompson, p. 244](https://www.mesoweb.com/publications/Thompson/Thompson1950-Chapter10.pdf#page=15) stresses the limited evidence. |
| [Lounsbury 1978, Tables 2–3](https://www.encyclopedia.com/science/dictionaries-thesauruses-pictures-and-press-releases/maya-numeration-computation-and-calendrical-astronomy) and [Thurston 1996, C2–C8](https://www.dioi.org/j602.pdf#page=2) | Lounsbury gives **both** 1,919 at 65 and 6,586 at 223. He uses the redundant day registers as checks. Thurston explicitly subtracts minimum group totals from the expected duration of 135 months and accounts for the extra days. Recovering a hidden column or using a day budget is not in itself a priority claim. |
| [Gaida and Tear, pp. 340–343](https://publications.dainst.org/journals/bava/article/download/5248/9165#page=39) and [351–353](https://publications.dainst.org/journals/bava/article/download/5248/9165#page=50) | Table 3 already lists A, M, N and the east panel of Temple 11. The authors discuss free ordering of fives and sixes in another pair. Tables 15–16 explicitly compare the three later texts with Dresden. A belongs to an earlier phase. See the comparison below. |
| [Villaseñor Montiel 2012, p. 269](https://tesiunamdocumentos.dgb.unam.mx/ptd2013/mayo/0695446/0695446_A5.pdf#page=132) | Calculations 74–77 already use the four records, including the trial ages used here, in successive pairs. Calculation 75 considers a one-day observational adjustment **from A to M** using 1,565 days in 53 months. Calculations 76–77 change the starting group. |
| [Iwaniszewski 2023, p. 112 n. 2 and Table 1](https://camjol.info/index.php/CE/article/download/17083/20356#page=2) | For `a` sixes and `b` fives, the equation 6a + 5b = 223 **with a > 5b** gives 33 sixes and 5 fives. This eclipse rule already rules out 39. Our test removes that frequency restriction and uses elapsed days instead. [Brack-Bernsen and Steele 2005](https://epub.uni-regensburg.de/57952/1/27.cnt_1Ecl.PredL.B-BSteele.pdf#page=1) give the familiar 38-part division in a separate tradition. |
| [Justeson 2018, corrected Table 3](https://doi.org/10.1017/S0956536118000081), [Justeson and Lowry 2025](https://pmc.ncbi.nlm.nih.gov/articles/PMC13141895/), [2026 erratum](https://pmc.ncbi.nlm.nih.gov/articles/PMC13674494/) and [Valencia 2026](https://doi.org/10.1017/S0956536126100893) | The station totals, proposed restarts after 223 or 358 months and the suggested link between M and Dresden all have precedents. A restart can change the subsequent arrangement. Our proof assumes exact repetition. In the 2025 model, month 65 is a connecting station. |

## The closest diagram

The [German paper](https://doi.org/10.34780/f3vmqe79) is in volume 6 dated 1984. The digital edition is dated 2026. Reading the numbered months in [Table 15 and the beginning of Table 16, p. 352](https://publications.dainst.org/journals/bava/article/download/5248/9165#page=51), we set the first group start to zero and add the group sizes.

| Sequence | First three endpoints | Remaining endpoints through the group containing the Temple 11 month |
|---|---|---|
| Copán, Table 15 | 6, **11**, 17 | 23, 29, 35, 41, 47, 53, 59, 65, 71, 76, 82, 88, 94 |
| Dresden, Table 16 | 6, **12**, 17 | 23, 29, 35, 41, 47, 53, 59, 65, 71, 76, 82, 88, 94 |

**Fifteen of sixteen endpoints agree.** These elapsed labels are our conversion of their drawings. Their Copán sequence is exactly one of our [44 orders](results/five/stelae_sparse.csv), with each short group in second place in its respective segment. Their text gives M age five, while our primary calculation uses two. The diagram specifies group positions. It does not prescribe our day lengths.

There is a decisive difference for the separate five-boundary experiment. Beginning at 211 on a 223-month circle gives 211, 217, 0, 6, **12**. Their illustrated Copán order has 11 there. That example cannot supply both runs. The comparison confers no warning status on the endpoints. [Row-by-row check](data/priority/gaida_tear.csv)

## A shorter proof with just A and N

**Question.** Can a group boundary exactly 65 moons before the beginning of N's month be 1,919 days earlier if a repeating 223-moon calendar has 39 groups? We require that boundary for comparison with Dresden. The two inscriptions alone do not identify it.

Use a continuous, exactly repeating calendar of **223 months in 6,586 days**. Each month lasts 29 or 30 days. A group of five lasts 148 days. A group of six lasts 177 or 178. The choice of 6,586 follows the reconstructed count. The [upper transcription at column 38](data/evidence/guthe_1921.csv) gives 6,585. Interpret C as a one-based position and Glyph A as the length of the current month.

1. Use [Stela A](https://www.famsi.org/research/copan/monuments/CopanMonumentManualPart1.pdf#page=86) at 9.14.19.8.0, age 15 in a sixth month of 29 days, and [Stela N](https://www.famsi.org/research/copan/monuments/CopanMonumentManualPart6.pdf#page=62) at 9.16.10.0.0, trial age 1 in a first month of 30 days. Subtract the ages. The month starts are **11,014 days** apart, rounded to 373 moons using 29.53059 days per moon. This rounding is a model input.
2. From the **end** of A's sixth month (the beginning of the next month) to the start of N's first, remove one whole turn. That leaves 373 − 1 − 223 = **149 moons** and 11,014 − 29 − 6,586 = **4,399 days**. This derived remainder is distinct from [Teeple's 4,400-day ratio](https://www.mesoweb.com/publications/CAA/CAA02.pdf#page=42). The rest of the turn contains 74 moons in 2,187 days.
3. Require the last 65 of those 149 moons to take 1,919 days. The other 84 then take 2,480. All three stretches now have fixed endpoints at group boundaries.

| Stretch | Months | Days available | Fewest groups possible | Minimum days with one more group |
|---|---:|---:|---:|---:|
| Required start to N | 65 | 1,919 | 11 | 12 groups need 7 × 148 + 5 × 177 = **1,921** |
| N to the end of A's month on the circle | 74 | 2,187 | 13 | 14 groups need 10 × 148 + 4 × 177 = **2,188** |
| End of A's month to required start | 84 | 2,480 | 14 | 15 groups need 6 × 148 + 9 × 177 = **2,481** |

The minimum group counts follow by dividing by six and rounding up. For a fixed number of months, each added group replaces five sixes by six fives. Minimum time rises by 6 × 148 − 5 × 177 = **3 days**. No row has room for even one more group. **The target therefore forces 11 + 13 + 14 = 38 groups.** With those minima the three stretches can take one, two and two 178-day groups respectively.

This version needs neither M nor Temple 11, neither bounded run, nor a specified order of short groups. It is a new derivation within the project, after seeing the answer. It shares the data and assumptions of the larger test.

## What the full count means

Relax the 1,919 target. With just A and N, keeping the comparison boundary, 39 groups allow **1,918 or 1,921**. Adding M with age two, fifth month and length 30 restricts the time to 1,801 plus the length of the four preceding months. Those four can total at most 119 days because the fifth takes 30 and any sixth needs at least 29. Thus 1,921 is excluded. The four-record solutions all give **1,918**.

| Orders of group sizes, anchored at the group containing M | 38 groups | 39 groups |
|---|---:|---:|
| Fit the four positions alone | 1,540 | 7,818,580 |
| Also admit the elapsed dates and month lengths | 1,540 | 7,007,000 |
| Among dated orders, admit 1,919 at 65 | 1,540 | 0 |
| Among dated orders, require both bounded runs instead | 0 | 7,920 |

The last two rows are separate filters. We count an order once if any assignment of month lengths works. The number 7,818,580 counts possible placements before the day test. It is neither a sample size nor a probability. The original [four-arc calculation](COPAN_PERIODS.md) counts 7,707,700 + 110,880 placements. Only the first case can give 1,918, and the group containing M must have six months. This leaves 10 × 4 × 35 × 5,005 = 7,007,000. [Counts](results/five/period_free.csv) · [Bounds](results/correction/budget.csv) · [38-group controls](results/correction/orders_38.csv)

**The main control is historical uncertainty.** [Grube, Fig. 11e](https://classicmayan.org/portal/doc/248) identifies a dark-Moon expression at N. His 0.74 day is calculated. Setting the trial age to zero permits day 1,919 even with both runs. The [witness](results/correction/witnesses.csv) is checked month by month. This change alone fails to reproduce all the dates through month 100. At 6,585 days the two-record exclusion also disappears, while the four dates together still fail. [Sensitivity](results/correction/sensitivity.csv)

These results exclude one continuous reconstruction under explicit assumptions. They cannot show that the Maya used 39 groups, inserted a correction, issued a warning for 1048 or followed a particular restart rule.

## Search scope and reproducibility

The test for a precedent was whether an earlier argument implies the same exclusion for all orders under comparable or weaker assumptions. A proof using the A and N interval alone would qualify. An argument requiring rare five-month groups excludes 39 for a different reason. Exact strings such as “7,818,580” were secondary to checking assumptions, diagrams and proofs.

* The [source register](data/priority/sources.csv) has 42 entries, including editions, supplements and related versions. It distinguishes scans, selected sections, abstracts and indirect reports. Where saved, a hash identifies the consulted file. The distribution omits the scholarly scans.
* [Search terms](data/priority/web_queries.csv) record 252 literal query strings in 99 batches, including English, Spanish, German and French and additional language checks. The strings are preserved in the languages used. Variants include Stela/Estela/Stele, C and D/E, 5.5.19, group 11, month 65, 6,585 and 6,586 days for 223 lunations, the 33/5 and 28/11 splits, dates, remainders and authors' name variants. Search results change. Word matches cannot rule out a diagram or poorly indexed text.
* The [17 index requests](data/priority/index_requests.csv) and [ID list](data/priority/index_ids.csv) document 405 OpenAlex IDs and 217 Crossref DOIs with 22 exact DOI overlaps. The OpenAlex citation queries returned 98 distinct IDs across three batches. These are discovery records, including irrelevant hits. They are not a count of papers read. The Crossref queries use ranked samples. Matching DOI strings does not collapse all versions. A separate lookup of [the German digital edition](https://api.openalex.org/works/W7140770026) illustrates why author and bibliography searches matter.
* Important limits remain. [Aveni, Closs and Hartung, pp. 88 and 94–95](https://journals.iai.spk-berlin.de/index.php/indiana/article/download/1815/1453#page=2) cite two undated manuscripts, *The Lunar Series at Copan* and *Calendar, Numerology and Astronomy at Copan*. Neither full text was located. Only partial access was obtained for [Bricker and Bricker 2011](https://doi.org/10.70249/9798893980257-046), [their 2020 book and programs](https://doi.org/10.70249/9781606180969), [Justeson 2017](https://doi.org/10.1017/S0956536117000177) and [Iwaniszewski 2021](https://doi.org/10.1007/978-3-030-64606-6_12). Prior computational work is evident, including [Fuls 2007](https://doi.org/10.1017/S0956536107000168). This search cannot establish a world first.

Run from the project directory with Python 3.10 or newer. No network is needed.

```sh
python3 -B check_priority.py
python3 -B check_periods.py
python3 -B verify.py --station65
sha256sum -c priority.sha256 --quiet
```

The [new check](check_priority.py) derives the three stretches from A and N, tests every possible 65-month day total, and builds a valid month assignment for each admissible arc class. It also checks the two-record proof by walking the full turn one group at a time without using the three-stretch bound. Shared durations and offsets allow the arc orders to be combined by multiplication. It checks the Gaida–Tear comparison and the age-zero counterexample against bundled extracts. The [earlier check](check_periods.py) uses a separate recurrence. Neither program establishes historical intention or bibliographic priority.

# Where September 1048 becomes one of the eight tests

*The Maya Sky · 27 December 2026 · Follow-up on earlier tables*

[Try the order test](evidence.html#orders) · [The eight offsets](EVIDENCE.md) · [Calendar days](DAY_RESULTS.md) · [Sources](EVIDENCE_SOURCES.md) · [Reproduce](EVIDENCE_METHODS.md)

**If a table started in June 931 and a later table in that chain warned about September 1048, the chain must pass through April 1018.** This result needs the 55 intended stations, successive restarts after 358 or 223 lunations, and enough time for the earlier table's warning at month 376 to remain valid. It holds even if the order is irregular. We found no Maya record establishing either premise. The result specifies what a new piece of evidence could test.

The date of 931 came from checking a published claim about earlier tables. That search used known eclipse dates. The argument is exploratory. A calendar coincidence alone cannot establish a restart.

## 1. The short proof

Dates are Julian. The integer k identifies a lunation in the [solar catalog](data/restarts/eclipses.csv). Subtracting k values avoids estimating months by dividing two calendar dates.

| Hypothetical event | k | Months since June 931 |
|---|---:|---:|
| 18 June 931, starting eclipse | −13,216 | 0 |
| 28 May 960, first restart | −12,858 | 358 |
| 8 May 989, second restart | −12,500 | 716 |
| 18 April 1018, third restart | −12,142 | 1,074 |
| 10 September 1048, target | −11,766 | **1,450** |

If the issuing table began after *l* long steps and *s* short steps, its station *m* satisfies

`1450 = 358l + 223s + m`, with `1 ≤ m ≤ 405`.

There are just four solutions with a station in the surviving 69. The pairs (l, s) are (0, 5), (1, 4), (2, 3) and (3, 0). The corresponding stations are 335, 200, 65 and **376**. Only the last belongs to the 55 classified as intended in [Justeson and Lowry's Figure 1](https://cdn.ncbi.nlm.nih.gov/pmc/blobs/7df6/13141895/093fe3c643e4/sciadv.adt9039-f1.webp). Therefore the first three steps must all be long. An earlier table launched before 931 cannot reach 1048. Admitting the 14 other stations or changing the step lengths breaks the uniqueness claim.

The date check is particularly simple. The two local peaks in April 1018 and September 1048 are **11,103 days** apart in all 72 northern settings. Figure 1 gives 11,103 at station 376. The upper count at [D57b, column 64](https://digital.slub-dresden.de/id280742827/60) gives 1.10.15.2, or **11,102**. Guthe agrees with the latter. Both readings are within one day if the origin is placed on the eclipse day. Both the station and the date depend on the lunar period, so their agreement does not constitute a second historical witness. Using these day differences for an earlier table assumes its date labels could be translated. It does not transplant the manuscript's fixed day names to 1018.

[All integer solutions](results/evidence/issuer_equations.csv) · [Station and day checks](results/evidence/issuer_sky.csv) · [Guthe’s tabulation](data/evidence/guthe_1921.csv)

**Two hidden restarts.** A continuous regional check excludes the 960 and 989 eclipses across the 14–21° N, 86–94° W rectangle with S5 ±300 s. A rule requiring local observation at *every* restart therefore fails on this path. The [lunar calendar comparison](LUNAR_MODELS.md) tests computed starts and the [three-date check](DATE_TEST.md) shows how little an exact day match alone establishes.

### What the eight offsets add

A periodic cycle consists of one short and four long steps. Number its phases M1 to M5 by the position of the short step **from the chosen origin**. Starting from 931, the first three steps are long only in M4 and M5. They differ in the required lifetime of the April 1018 table.

| Phase at June 931 | Next restart after April 1018 | Months the old warning must survive after that restart | September 1048 |
|---|---|---:|---|
| M1–M3 | No April 1018 start | — | Falls in a gap at 153 |
| M4 | After 223 months | **153** | Covered at 376 with retention |
| M5 | After 358 months | **18** | Covered at 376 with retention |

Keeping the old table for only 18 months leaves M5. Immediate replacement eliminates both. By contrast, making April 1083 a launch in this same periodic chain requires **M1** from 931, since 1,878 = 1,655 + 223. It cannot meet the 1048 requirement. The equivalent phase anchored at 1083 is called M5 there. The phase labels rotate. The warning dates of a fixed history do not change.

From April 1083 and January 1116, September 1048 has offsets 1,227 and 822. Neither belongs to the eight. From August 797 and June 931 it has offset **1,450**. Treating either earlier eclipse as a launch changes the family of histories under consideration. The conflict with a periodic 1083 launch was already implied by its five misses. This calculation identifies the particular earlier table that an irregular solution would require.

[All phases, overlaps and compatible bases](results/evidence/issuer_phases.csv)

## 2. Why check 797 and 931?

The prose following [Figure 9](https://pmc.ncbi.nlm.nih.gov/articles/PMC13141895/#F9) names an earlier table in 797 for the 1043 hypothesis, discusses 790 under 1076 and 1116, and describes no such earlier pair for 1083. We tested three readings separately. An eclipse may appear somewhere in a panel. A reconstructed table may **begin** at that eclipse. One column may even list **both** 0 and 405. These conditions have different answers.

| Proposed endpoint | Phase drawn in Figure 9 | Earlier column actually marked with both 0 and 405 | Other check across all five phases |
|---|---|---|---|
| 1043 | M1 | Column 19, 28 September 851 to 26 June 884 | Neither 797 solar eclipse can begin a cyclic predecessor |
| 1076 | M5 | Column 17, 16 July 790 to 14 April 823 | Only M5 puts a restart in July 790 |
| 1083 | M4 | None | M5 admits **797–830 and 931–964** |
| 1116 | M5 | None | M1–M3 permit the 790–823 table |

The two pairs for 1083 occur in both modern lists. They are absent as 0/405 columns in the drawn M4 history. In the published 1116 panel, July 790 is station 223 of the 772 table and the next table starts in 801. Thus the 1116 prose can describe an alternative phase. The literal 797-to-1043 claim is harder to recover.

- **26 August 797 to 9 June 1043** is 3,040 lunations. The only nonnegative solution is six long and four short steps. A repeated cycle has two short steps in any ten consecutive steps. The alternative eclipse on 3 March 797 gives 3,046 months and no solution. Even one short per aligned block of five fails for the 25 steps ending in 1043. Allowing any order gives 3,150 possibilities for August.
- **26 August 797 to 19 April 1083** is 3,533 months, or two cycles and one short step. The 931 eclipse is exactly one cycle later than 797. The two successful pairs are therefore related. They cannot be counted as two independent confirmations.

This is a discrepancy under specified readings. The published histories are illustrative, earlier variants are possible and we cannot infer the intended editorial correction. The [2026 erratum](https://doi.org/10.1126/sciadv.aem8465) addresses Figure 7.

[Inspect Figure 9](https://cdn.ncbi.nlm.nih.gov/pmc/blobs/7df6/13141895/9899c6545786/sciadv.adt9039-f9.webp) · [Direct transcription](data/restarts/figure9_histories.csv) · [Candidate launches](results/evidence/origin_candidates.csv) · [Every earlier phase](results/evidence/origin_history.csv)

## 3. The visibility of the issuing table

Add one deliberately strong premise. Suppose the specific table supplying the September warning had to **begin at a locally visible eclipse**. We do not require this of every restart. The paper's model allows calculated dates. The premise tests a stricter interpretation.

For endpoint A, every possible station m must satisfy `A − k1048 + m = 358l + 223s`. Test all stations, then check the sky at `k1048 − m`. With older tables retained, the count is over 53,130 distinct arrangements of twenty long and five short steps per endpoint.

| Endpoint | Possible intended stations | Orders covering 1048 | Orders with a northern eclipse at the issuing start | Cyclic phases meeting both |
|---|---|---:|---:|---|
| 1076 | 106, 241, 329, 376 | 53,130 | 33,880 | M1–M3 |
| 1083 | 241, 376 | 4,851 | **4,620** at 376 | None |
| 1116 | 59, 106, 194, 241, 282, 329 | 53,130 | **7,980** at 329 | None |

The result is the same for a 25% minimum at both events. At 1083, 231 orders use only station 241, starting in March 1029. At 1116 the five cyclic phases use 241 or 106, the latter starting in February 1040. Neither starting eclipse was visible in the northern region. The two alternative local origins are **47 lunations apart**. They cannot both be restarts in a chain whose shortest step is 223.

| Potential local origin | Local peak area, 72 settings | Days to 1048 | Figure 1 / Guthe | Area criterion at peak |
|---|---:|---:|---:|---:|
| 18 April 1018, month 376 | 47.51–60.56% | 11,103 | 11,103 / 11,102 | 0 / 72 |
| 3 February 1022, month 329 | 33.99–48.63% | 9,716 | 9,715 / 9,714 | 72 / 72 |

The last column requires solar area ≥ 0.25 + 0.69 × solar altitude / 90°. The Sun was high in 1018 and low in 1022. A different criterion can reverse which origin looks attractive. The 50% filter excludes September 1048 itself. The two sources for the station days differ in what they imply for 1022 if the origin day is fixed exactly. Allowing both dates to move by one day admits the two-day difference.

JPL DE441 and NASA Besselian calculations agree on which of the seven issuing eclipses have a local opportunity. The other five are excluded even across the continuous **14–21° N, 86–94° W** rectangle, with S5 ±300 s and a geometric horizon. The regional rectangle includes sea. It can exceed the four-site maxima. Both locally feasible origins have worldwide catalog eclipses at all 55 intended positions. Only February 1022 appears in the two modern lists.

**Check the lifetime.** In 1116 histories, 3,990 orders supply September at both stations 106 and 329 and 3,990 at 329 alone. Replacement cuts the number with a locally feasible issuer to 3,990, while all 53,130 still warn. Insisting that a table start existed at 1022 is different from insisting that the warning was still active in that table. At 1083 retaining the previous table for 18 months gives 1,540 orders with a local issuer. Replacement gives zero.

[Nonduplicated counts](results/evidence/issuer_orders.csv) · [Thresholds and policies](results/evidence/issuer_filter.csv) · [Continuous exclusions](results/evidence/issuer_bounds.csv) · [Geometry and dates](results/evidence/issuer_sky.csv)

## 4. Independent evidence and how much it would change

[Stela 3 from Santa Elena Poco Uinic](https://mayadecipherment.com/2024/04/05/the-solar-eclipse-record-from-santa-elena-poco-uinic/) is commonly associated with the eclipse of 16 July 790. It does not document the beginning of a table. The distinction has a measurable effect.

| Requirement | 1083 orders | 1116 orders |
|---|---:|---:|
| Cover July 790 at any intended station | 53,130 | 53,130 |
| Start a table in July 790 | 792 | 18,876 |
| Also cover September 1048 | 288 | 18,876 |
| Additionally require all 90 dates with Figure 1 days | 116 | 9,576 |
| Same 90 dates with Guthe's reading instead | 0 | 3,325 |

The day rows use the fixed 6,585 / 10,572 clock and a single permitted shift of −1, 0 or +1. They are a sensitivity test on [modern targets](DAY_RESULTS.md). The zero is conditional on the more restrictive assumptions. Launches in both July 790 and August 797 are impossible, since they are only 88 lunations apart.

There is a second exact count. Force 797 and 931 as launches ending in 1083. The path then consists of 14 steps with two shorts, five with one, and six with two. This leaves `91 × 5 × 15 = 6,825` orders. The 1048 alert forces the first three steps of that last segment to be long. The other three have two shorts, in three possible orders. Thus **1,365** remain with retention, **455** with 18 months and **zero** with replacement. Under retention 350 orders pass the 90-date test using Figure 1 and 335 using Guthe's days. Neither number estimates an ancient probability.

[Single launch tests](results/evidence/origin_counts.csv) · [All 256 endpoint and launch subsets](results/evidence/origin_joint.csv) · [Calendar conventions](results/evidence/origin_dates.csv)

## 5. How much did the search itself contribute?

Use S5 and a 3° solar cutoff. In the common 356–1500 frame with room for 405 subsequent months, 387 starting months have a northern eclipse. Of these, 40 have another after 223, 39 after 358 and **106** after 405. If both eclipses must reach 50%, 159 starting months remain, with 6, 6 and **11** returns respectively. These conditional rates concern paired eclipses. They do not score the intervening warnings.

Among 405-month pairs starting before September 1048, 57 have some northern overlap at both ends. Only 663, 797 and 931 put the September eclipse at a phase-sensitive offset. All three give **1,450**. With a 50% area minimum at both ends of the earlier table, five pairs remain and only 797 and 931 give a variable offset. Across all 18 shared rotation and horizon choices these same two pass this selection at both 25% and 50%. For unrestricted overlap, 692 can enter at offset 1,092. The cutoff here applies to the earlier pair alone.

The 797 and 931 pairs are unusually clean numerical examples. Both eclipses in each pair exceed 50% in all 72 settings under both sky calculations. The two 405-month intervals both span 11,960 local days. The start dates differ by 48,874 days, one more than the nominal 48,873-day clock. They link the same part of the repeating pattern. Their recurrence makes them a poor basis for counting independent evidence. The April 823 eclipse paired with July 790 reaches only 14.79–16.41% at the northern points.

[Baseline](results/evidence/origin_baseline.csv) · [All 405-month pair tests](results/evidence/origin_pairs.csv) · [Starting-date selection](results/evidence/issuer_selection.csv) · [NASA cross-check](results/evidence/origin_sky_check.csv)

**Priority for new evidence.** Look for a dated operation identifying the start or retirement of a table, especially at April 1018, February 1022, or the 18-month overlap. A securely identified restart in 1018 would be incompatible with the 1116 endpoint under these step lengths, even without an assumed warning in 1048. A 1022 restart would exclude 1083 under the same rules. We located no dated Maya instruction supporting either. The proposed contribution is a set of auditable conditional exclusions. The historical choice remains open.


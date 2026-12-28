# The Maya Sky · What can the Dresden eclipse table distinguish?

**Phase 1 · 27 December 2026 · Independent, noncommercial research**

The original question compared a single location with a region. That comparison has close precedents. We retain it as a diagnostic and prioritize a sharper question.

**Which solar eclipses would let an observer distinguish the reconstructed Dresden schedule from a regular sequence of 69 alerts in 405 lunations?**

The schedules agree on 61 alerts, including all 55 that Justeson and Lowry classify as intended. For their four proposed starts, none of the eight substitutions changes the events captured by our four-site network. A separate experiment over 1151–1500 finds a small advantage for the regular schedule. The evidence supports a study of when the models can be distinguished. It does not establish priority, identify a scribe's location or decide the table's historical purpose.

## Station 65

*Final check · 28 December 2026 · [Offline comparison](explore.html#station65) · [Reproduce](verify.py)*

**D54a supports 1,919 days. The discrepancy appears before station 65.** The evidence does not establish a correction made there or a Maya warning for the eclipse of 1048.

| Days | What is being counted | Check |
|---:|---|---|
| **1,918** | A [restricted Copán reconstruction](COPAN_PERIODS.md) | Ten 177-day groups plus one of 148. All 7,920 orders with the two bounded runs give this total. They admit [four sets of subtotals](results/correction/arc_options.csv), correcting our earlier claim of a unique set. |
| **1,919** | [D54a, column 11](https://digital.slub-dresden.de/id280742827/57), at 65 lunations | The upper number is 5.5.19, or 5 × 360 + 5 × 20 + 19. The lower interval is 8.17, or 177. With the column hidden, months 53 and 76 bound the answer at 1,565 + 354 = 2,244 − 325. |
| **1,920** | [NASA’s Julian dates of greatest eclipse](https://eclipse.gsfc.nasa.gov/SEcat5/SE1001-1100.html) | 9 June 1043 to 10 September 1048, under the proposed 1043 start. The [elapsed time between maxima](data/nasa.csv) is 1,919.960333 days in TT. |

**What may be new.** [Gaida and Tear, Tables 15–16](https://publications.dainst.org/journals/bava/article/download/5248/9165#page=51) already show Copán and Dresden groupings with 15 of the first 16 endpoints in common. Under our repeating 223-month, 6,586-day model, A and N alone force 38 groups if a 65-month stretch ending at N takes 1,919 days. With four records, all 7,007,000 dated orders of 39 groups give 1,918, even without the two runs of five. A trial age of zero at N permits 1,919. The [priority review and short proof](PRIORITY.md) delimit the claim. [Offline check](check_priority.py)

**Stela N.** A [second inscription on the same date and a sky check](STELA_N.md) favor testing age one while leaving zero open. In both versions of the Dresden day totals, requiring exact group boundaries at months 94, 211 and 223 forces 16 + 20 + 2 = 38 under the tested durations. This calculation uses no Copán age. It does not decide how Copán actually counted. [Offline check](check_stela_n.py)

**Where the day enters.** The [reported upper totals](results/correction/registers.csv) rise from 856 at month 29 to 1,211 at month 41. That requires 355 days. The strict model permits 354. The reported 1,033 at month 35 places the 178-day interval at 35–41. [Guthe’s emendation](https://www.gutenberg.org/files/42346/42346-h/42346-h.htm#table_2) moves it one group earlier. Both reach 1,919. The [same manuscript](results/correction/spans65.csv) also gives 5,905 − 3,986 and 9,891 − 7,972 for the corresponding spans in its other thirds. These repetitions share a source.

**The historical limit.** With 11 Manik as zero, day 1,920 is 7 Manik, the middle of the edited triplet. Changing the first sign from 6 Cib to 6 Cimi is a separate shift of 130 days modulo 260. [Justeson and Lowry](https://pmc.ncbi.nlm.nih.gov/articles/PMC13141895/) classify 65 as a connecting position. A calendar match cannot establish that an alert was issued.

Run `python3 -B verify.py --station65` offline. The [full check](verify.py) and [SHA-256 manifest](outputs.sha256) are included.

## 1. What survives on the pages

The primary source is the [Codex Dresdensis, Mscr.Dresd.R.310, SLUB](https://katalog.slub-dresden.de/id/0-1646762169). The library's [German provenance account](https://www.slub-dresden.de/entdecken/handschriften/maya-handschrift-codex-dresdensis/entstehung) tentatively places the surviving copy in northern or northeastern Yucatán in the Late Postclassic, possibly following an earlier exemplar. The date of a copy, the epoch of a calculation and the date of a celestial event can differ.

I inspected SLUB images of D24, D46, D50 and D51–58. The [digital viewer](https://digital.slub-dresden.de/id280742827/1) and [IIIF manifest](https://iiif.slub-dresden.de/iiif/2/280742827/manifest.json) use image indices that differ from conventional pagination after the blank pages.

| Conventional pages | SLUB images | Reading guide |
|---|---|---|
| D24, D46–50 | [24](https://digital.slub-dresden.de/id280742827/24), [49](https://digital.slub-dresden.de/id280742827/49) to [53](https://digital.slub-dresden.de/id280742827/53) | Venus introduction and five pages of numerical material, texts and vertically arranged scenes. |
| D51a–52a | [54](https://digital.slub-dresden.de/id280742827/54), [55](https://digital.slub-dresden.de/id280742827/55) | Introductory computations, multiples and dates. |
| D53a–58a | [56](https://digital.slub-dresden.de/id280742827/56) to [61](https://digital.slub-dresden.de/id280742827/61) | Read the upper register first, columns 1–30. |
| D51b–58b | [54](https://digital.slub-dresden.de/id280742827/54) to [61](https://digital.slub-dresden.de/id280742827/61) | Return left and read the lower register, columns 31–69. See the contrasting light and dark fields in [D57b](https://digital.slub-dresden.de/id280742827/60). |

Day signs, bar-and-dot numerals, pictures and damaged areas are visible. Identifying 69 possibilities, restoring numbers and assigning a solar, lunar or mixed function require interpretation. The [SLUB guide](https://www.slub-dresden.de/en/explore/manuscripts/the-dresden-maya-codex/content) describes both solar and lunar prediction. It supplies no independent log of 69 observations.

The pilot uses the **modern reconstruction** in [Justeson and Lowry, figure 1](https://cdn.ncbi.nlm.nih.gov/pmc/blobs/7df6/13141895/093fe3c643e4/sciadv.adt9039-f1.webp). Page layout was cross-checked against SLUB. This is not a new epigraphic edition. The authors read the first cumulative number as 7.17 and restore it to 8.17, or 177 days. The final cumulative count changes from 11,958 to 11,959 days. The ideal 11,960-day cycle equals 46 rounds of the 260-day ritual calendar. Sixty six-lunation intervals and nine five-lunation intervals total 405. Adding the base as another alert or using rounded multiples instead of the cumulative counts changes the comparison.

## 2. What earlier researchers have already tested

| Study | Relevance to the original question |
|---|---|
| [Lounsbury, 1978, tables 2–3](https://www.encyclopedia.com/science/dictionaries-thesauruses-pictures-and-press-releases/maya-numeration-computation-and-calendrical-astronomy) | Built an experimental table from conjunctions nearest 69 nodal passages, starting at ideal alignment. He anticipated that losing high-latitude eclipses might make little difference in the tropics. This is the closest conceptual precedent for the regular control. The transfer test includes a second control using mean nodal and lunar periods. |
| [Bricker and Bricker, 1983](https://doi.org/10.1086/202931) and *Astronomy in the Maya Codices* (2011, pp. 252–256) | Solar warnings and reuse have a long history. Their interpretation of three D52a dates as the boundaries and center of a season was consulted through [Iwaniszewski, pp. 116–117](https://camjol.info/index.php/CE/article/download/17083/20356/63989). A roughly 30-day season and a one-day tolerance test different claims. |
| [Marín and Lemus, 2017 USAC report, pp. 24–26 and code appendix](https://digi.usac.edu.gt/bvirtual/informes/cultura/INF-2017-32.pdf) and [2019 article, pp. 53–67](https://revistas.usac.edu.gt/index.php/cytes/article/view/616) | The closest precedent for the README. They used NASA catalogs, multiple starting dates, ±1 day, both eclipse types, 69 intervals and ten pictures. They considered eight locations and summarized results at 18° N, 90°30′ W. They report mean local counts around 11 solar and 33 lunar matches versus over 50 globally. Their scan conditional on eclipse starts provides an empirical reference. It does not directly isolate what a union of sites adds under identical detection rules. |
| [Justeson, 2017](https://doi.org/10.1017/S0956536117000177) and [2018 corrigendum](https://doi.org/10.1017/S0956536118000081) | Relates families separated by 88 lunations to the 260-day calendar and favors 1083–1116. All six corrected table 3 entries, columns 28, 40, 43, 51, 58 and 66, match the inputs used here. |
| [Iwaniszewski, 2020 volume](https://estudioslatinoamericanos.pl/index.php/estudios/article/download/373/288), [2023](https://doi.org/10.5377/ce.v14i2.17083), [2024](https://sedici.unlp.edu.ar/handle/10915/172129) and [2025](https://sedici.unlp.edu.ar/handle/10915/181195) | Distinguishes lunar counting at Xultún and Palenque from recycling eclipse warnings. Lunar eclipses visible from Copán could help explain the picture groups, three 135-month tritos periods and short-lived 88-month families. The 2023 study examines 300–800 CE and the 2025 study 300–600 CE. A later solar fit cannot by itself resolve how the pattern originated. |
| [Justeson and Lowry, 2025, *Science Advances*](https://doi.org/10.1126/sciadv.adt9039) | Use regional maximum magnitude and solar altitude to select 145 eclipses from 356 through the 1148 cutoff. The geographical focus changes from Classic Maya territory to northern Yucatán after 900. They distinguish 55 intended and 14 contrived stations, propose resets after 358 or occasionally 223 lunations, reconstruct 21 compatible histories, and favor 1083 or 1116. Regional visibility is already integral to their argument. |

**Assessment.** Local counts, global comparisons, alternative epochs and regular reference tables all have precedents. A useful contribution is a reproducible mapping from column to lunation, catalog entry, local circumstances and matched controls, including cases where the evidence cannot separate explanations. This was a targeted review of English, Spanish and German sources, references and corrections. Full texts were used where accessible. Some coverage rests on abstracts or bibliographic records, particularly Justeson 2017 and Iwaniszewski 2024–2025. This is not a claim of originality.

### Venus as an independent comparison

The conventional reading of D24 and D46–50 divides 584 days into 236 + 90 + 250 + 8. Five cycles total 2,920 days, eight 365-day years. Thirteen such blocks equal 65 Venus cycles, 104 schematic years and 146 ritual rounds. These identities are exact. Morning and evening appearances depend on geometry, horizon and atmosphere. See [Šprajc, *La estrella de Quetzalcóatl*, pp. 51–54](https://iaps.zrc-sazu.si/sites/default/files/Sprajc_EstrellaQuetzalcoatl_0.pdf#page=51) and [Bricker and Bricker, 2007, chapter 3](https://www.jstor.org/stable/j.ctt46ntzq).

[Lounsbury](https://www.encyclopedia.com/science/dictionaries-thesauruses-pictures-and-press-releases/maya-numeration-computation-and-calendrical-astronomy) examines four- and eight-day adjustments. [Aldana, 2016](https://escholarship.org/uc/item/6cr1s6jd) reconsiders the D24 text, 1 Ajaw dates, correction intervals and a possible tenth-century innovation at Chichén Itzá. A future comparison could score signed first-morning-appearance errors over complete blocks, with and without corrections, reserving blocks for validation. Substituting conjunction for first visibility would change the target. Choosing a calendar correlation from Venus and then validating it against the same appearances would be circular.

## 3. Audit of the 2025 paper

The [16 October 2026 erratum](https://doi.org/10.1126/sciadv.aem8465) restores missing integers beside the plus and minus signs in the fourth columns of figure 7. The authors report unchanged conclusions. The [corrected image](https://cdn.ncbi.nlm.nih.gov/pmc/blobs/7df6/13141895/a920a999428d/sciadv.adt9039-f7.webp) now shows offsets such as +4 and −3. It illustrates a hypothetical 11,960-day table with a shift at 7,797. The pilot uses the 11,959-day reconstruction in figure 1.

**Supplement.** The [Europe PMC package](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC13141895/supplementaryFiles) contains methods, S1 and S2. Lowry modeled first lunar crescents at Monte Albán with Horizons, a criterion based on Caldwell and Laney, ten-minute sampling and interpolation to a solar elevation of −4°. The authors label the interval 650–0 BCE. Subtracting integer days 405 entries apart across 8,052 S2 dates reproduces S1 rows 811–812.

| Duration | Intervals out of 7,647 | Share |
|---|---:|---:|
| 11,959 days | 1,117 | 14.607% |
| 11,960 days | 6,242 | 81.627% |
| 11,961 days | 288 | 3.766% |

These intervals overlap. The check validates the aggregation only. It does not rerun the crescent detection model. S1 and S2 contain neither historical observations nor a site-by-site solar eclipse matrix.

**Ambiguous visibility formula.** The [updated article](https://pmc.ncbi.nlm.nih.gov/articles/PMC13141895/) displays `Magnitude ≥ (Altitude − 0.25)/(0.94 − 0.25)`. With altitude in degrees this fails to reproduce the stated endpoints. Normalizing altitude to 0–1 also fails to recover 0.25 and 0.94 at the endpoints. [NASA distinguishes](https://eclipse.gsfc.nasa.gov/JSEX/JSEX-key.html) diameter magnitude from area obscuration. We separately apply a linear interpolation of the prose endpoints to each quantity. These are declared approximations. The 2026 correction addresses figure 7 only.

**Three reconciliation questions.** The [cross-check](results/figure_crosscheck.csv) preserves the printed dates and aligns by lunation.

- With the 1043 start, 10 September 1048 appears in [figure 2](https://cdn.ncbi.nlm.nih.gov/pmc/blobs/7df6/13141895/362d069952d5/sciadv.adt9039-f2.webp). Month 65 appears in the first panel of [figure 9](https://cdn.ncbi.nlm.nih.gov/pmc/blobs/7df6/13141895/9899c6545786/sciadv.adt9039-f9.webp). Figure 1 labels column 11, day 1,919, as contrived. NASA's indices give −11,766 − (−11,831) = 65. If classification is fixed, this conflicts with the statement that all four placements put every visible eclipse on an intended station. It does not directly challenge the two preferred starts.
- In the 1116 panel, months 123 and 405 correspond to 26 December 1125 and 14 October 1148. Neither appears in our reading of figure 2, which ends in 1140. The transcription leaves these gaps intact.
- Figure 2 prints 2 December 1062. The [NASA canon](https://eclipse.gsfc.nasa.gov/SEcat5/SE1001-1100.html) gives 3 December. We explicitly pair them as a candidate one-day discrepancy. The cause is unresolved.

## 4. Solar pilot · 1043–1148

**Unit of analysis.** The public [1001–1100](https://eclipse.gsfc.nasa.gov/SEcat5/SE1001-1100.html) and [1101–1200](https://eclipse.gsfc.nasa.gov/SEcat5/SE1101-1200.html) catalogs and [NASA Explorer](https://eclipse.gsfc.nasa.gov/JSEX/JSEX-index.html) supply 262 solar eclipses between 9 June 1043 and 14 October 1148 inclusive. These are modern back-calculations. For each start, exclude the anchor eclipse and include the following 405 lunations. NASA's lunation index allows a sequence test before addressing absolute calendar alignment.

The local point represents Chichén Itzá. The network adds Uxmal, Tulum and a point on Cozumel, following places named in the paper. An event qualifying at multiple points counts once. This is a sparse northern Yucatán sample. It implies neither full regional coverage nor historical communication between sites.

### How much does a wider search add?

The baseline uses the canon's ΔT and any positive geometric overlap with the Sun's center at or above a flat 0° horizon. World matches are alerts coinciding with a solar eclipse anywhere on Earth. All alert counts use a denominator of 69.

| Julian start | World events in window | Dresden world matches | Regular world matches | Chichén Itzá | Additional network matches | Unmatched in network |
|---|---:|---:|---:|---:|---:|---:|
| 9 Jun 1043 | 80 | 66 | 69 | 11 | 0 | 58 |
| 7 Mar 1076 | 81 | 67 | 68 | 13 | 0 | 56 |
| 19 Apr 1083 | 82 | 65 | 69 | 13 | 0 | 56 |
| 16 Jan 1116 | 81 | 66 | 67 | 12 | 0 | 57 |

For 1083, **13/69** of alerts match a regional eclipse and **13/13** of regional eclipses receive an alert. Of the other 56 alerts, 52 correspond to eclipses elsewhere and four lack any worldwide solar eclipse that lunation. Calling 81.2% of alerts false alarms presupposes that every entry promises a local eclipse. This is a fraction among alerts, distinct from the false positive rate among uneventful months. Restricting the test to the 55 intended entries gives 13/55 and 42 unmatched. At the 1043 start the same restriction misses one of eleven events.

### Dependence on assumptions

Examples for 1083 follow. The two linear criteria use the same threshold `0.25 + 0.69 × altitude / 90°` at each site's accessible peak. One applies it to area, the other to magnitude. Neither is a validated perception model.

| Rule | ΔT | Horizon | Local | Network only | Union |
|---|---|---:|---:|---:|---:|
| Overlap | NASA | 0° | 13 | 0 | 13 |
| Overlap | NASA | 3° | 12 | 1 | 13 |
| Overlap | NASA | 8° | 10 | 0 | 10 |
| Area ≥50% | NASA | 0° | 7 | 0 | 7 |
| Linear area | NASA | 0° | 9 | 0 | 9 |
| Linear magnitude | NASA | 0° | 10 | 1 | 11 |
| Linear area | NASA + 60 s | 0° | 8 | 2 | 10 |
| Linear area | S5 | 0° | 8 | 2 | 10 |
| Linear area | S5 | 3° | 8 | 0 | 8 |

**A case worth visualizing.** On 4 December 1108, column 54, month 317, the accessible peak at Chichén Itzá occurs at the horizon. Modeled coverage falls from 25.26% to 22.29% when S5 replaces the canon's ΔT. The 25% rule changes from a match to a miss. Tulum and Cozumel remain above threshold. A higher horizon removes the case. This decision depends on a fraction of the disk near sunrise, exactly where this simplified model is weakest.

**Earth rotation.** ΔT is TT minus UT1. It changes the rotation angle under the shadow. One minute corresponds to roughly 0.25° longitude. [NASA's historical uncertainty table](https://eclipse.gsfc.nasa.gov/SEcat5/uncertainty.html) gives 54 s around 1000 and 31 s around 1200. The ±60 s shifts are coherent stress tests without probability weights. We also substituted the spline from [Morrison et al., 2021](https://doi.org/10.1098/rspa.2020.0776), [supplement S5, p. 35](https://s3-eu-west-1.amazonaws.com/pstorage-rs-4828782598/26513566/rspa20200776_si_001.pdf#page=35). It gives 1,284.77 s in April 1083 versus 1,150.4 s in the canon. This isolates rotation while retaining the original Besselian elements. Adopting a different lunar ephemeris would also require checking its secular acceleration convention.

**Calendar alignment.** With correlation 584,283, D52a's 9.16.4.10.8, 12 Lamat, has been read as 6 November 755 Julian. The four later candidate starts are a separate reconstruction. [Kennett et al., 2013](https://doi.org/10.1038/srep01597) provide radiocarbon support for the GMT family without resolving one-day differences. [Martin and Skidmore](https://www.mesoweb.com/pari/publications/journal/1302/Correlation.pdf) discuss 584,283, 584,285 and 584,286. Justeson and Lowry place the formal base at 13 Muluc and the end at 12 Lamat. Their candidate eclipses do not all fall at the same offset from these days.

A separate sensitivity test adds reconstructed cumulative days to the catalog anchor day. For 1083, eight of the 13 geometric matches fall on the exact local day and all 13 within ±1 day. Moving the origin forward by two days leaves only three at that tolerance. This tests relative offsets. It neither converts the Long Count nor asserts a midnight Maya day boundary. Julian calendar dates, Julian day numbers and proleptic Gregorian dates must stay separate.

**External comparison.** Across 1043–1148 we read 21 dates from figure 2. With a flat horizon and NASA ΔT, linear area selects 26 events, 19 shared with the figure. Linear magnitude selects 30, 21 shared, allowing the explicit 1062 pairing. Recovering all entries while adding nine does not reproduce the published selection. The precise geographic domain, horizon decisions and unambiguous selection formula remain unresolved.

### Controls

1. **Equal alert budget.** Choose the nearest integer lunation to `405 × i / 69` for i = 1…69. The model receives the duration, alert count and anchor. It tests only the internal arrangement. The Dresden-to-regular substitutions are 17→18, 71→70, 111→112, 152→153, 206→205, 246→247, 287→288 and 381→382. All eight Dresden entries are classified as contrived. Neither model captures an exclusive regional event across the 192 combinations of start, horizon, ΔT and visibility rule. These scenarios are correlated.
2. **Gap order.** Rotate the 69 gaps, keeping the same start and end. For 1083, excluding both endpoints, 17 of 69 rotations including the identity cover the same 12 interior geometric events. The regular schedule also covers all 12.
3. **Internal labels.** Rotating only the labels over 68 interior columns yields 11 of 68 configurations matching all 12 events on intended stations. The rotations provide descriptive comparisons. They do not adjust for historical selection of starts. The paper's chi-square test of 17-month intervals concerns another question.

## 5. Transfer experiment · 1151–1500

**Hypothesis.** With equal alert budgets, the eight distinctive Dresden choices capture more regional solar eclipses than their regular alternatives. The [local protocol](PROTOCOL.md) was saved and hashed before scoring the later interval. This is a mechanical transfer test beyond the paper's 1148 cutoff. It grants both schedules the same starting eclipse. It does not reconstruct historical reuse.

The later catalogs contain 822 solar eclipses. Among them, 749 starts from 18 February 1151 through 23 February 1468 admit 405 subsequent lunations by the end of 1500. The last eligible start lands exactly on the 21 November 1500 eclipse after 405 lunations. The primary rule uses any geometric overlap at or above 3°, S5 ΔT and the same four-point union. Each start is evaluated separately. A physical eclipse can appear in many overlapping runs.

| Sample | Starts | Regional event–start pairs | Dresden matches | Regular matches | Mean difference per run, Dresden minus regular |
|---|---:|---:|---:|---:|---:|
| Primary | 749 | 8,718 | 6,775 | 6,959 | −0.246 |
| Regionally visible starts only | 112 | 1,294 | 1,191 | 1,207 | −0.143 |
| NASA ΔT, 3° | 749 | 8,797 | 6,834 | 7,023 | −0.252 |
| S5, 0° | 749 | 9,113 | 7,068 | 7,268 | −0.267 |
| S5, 8° | 749 | 8,250 | 6,404 | 6,574 | −0.227 |

**The proposed advantage fails this test.** The primary network contains 127 distinct eclipses. Across overlapping runs, 444 event–start pairs are captured only by Dresden and 628 only by the regular control. The difference is −184/749, less than one quarter of a match per 69 alerts. Dresden wins 167 runs, the regular schedule wins 263 and 319 tie. In 225 of those ties there are no exclusive captures. Equal totals can conceal different events.

The mean-period nodal control inspired by Lounsbury captures 6,969 pairs. Dresden scores above 62 of 69 rotations (89.9%), below the protocol's 95% criterion. Removing each of ten successive target blocks in turn gives mean differences between −0.239 and −0.194. Removing any one site also leaves the difference negative. Absolute starting gamma ≥1, where the shadow axis passes at least one equatorial Earth radius from the center in the fundamental plane, gives a small reversal of +3 pairs in 266 starts. The result is conditional on the anchor distribution.

The largest individual gap is at months 17 versus 18, with 41 versus 86 matches. Months 381 versus 382 favor Dresden, 75 versus 66. The full [disagreement list](results/transfer_disagreements.csv) preserves the event behind each count. The [summary](results/transfer_summary.csv) includes shifted networks, single sites and gamma strata. No independent-trial p-value is appropriate for these nested windows.

### Interpretation and next experiment

The later test gives no reason to favor Dresden for maximizing four-site geometric recall under arbitrary eclipse restarts. A historical specialist might instead have cared about calendar placement, a restricted family of starts, lunar precursors or ritual timing. The test does not adjudicate those goals. Its main value is exposing how an apparently perfect fit at selected starts can coexist with a tie against a simple control.

**Limits.** The model uses the solar center, sea level and constant horizons. At 0° part of the disk can lie below the horizon. It does not clip the overlapping area to the skyline or model refraction, relief, vegetation, clouds, extinction, attention or human perception. The locations are approximate. The test does not model lunar eclipses or Venus.

**Next falsifiable comparison.** Keep these results fixed. Compare repeated 405-month restarts against explicit 358/223 histories with no event-by-event phase adjustment. Specify the history from the paper before scoring, record unique events missed and days under warning, and require improvement at equal warning cost on withheld blocks. Separately reproduce the Copán hypothesis using the [NASA lunar canon](https://eclipse.gsfc.nasa.gov/LEcat5/LEcatalog.html), Moon altitude and an initial exclusion of penumbral events. Score short-gap positions and picture boundaries against reorganized sequences of equal size. Keep solar and lunar outcomes separate.

**Later visual experience.** Link each selection to the SLUB page, the column, its restored count, the proposed chronology and then the simulated horizon. Let readers follow December 1108, inspect the eight swaps and toggle site, network and world without changing denominators. Label visibility as modeled possibility. Check image reuse terms before redistributing facsimiles.

See the [reproduction guide](REPRODUCE.md) for sources, definitions, validation and offline commands.

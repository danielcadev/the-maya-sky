# Copán Stela N · Should the model use day zero or day one?

*28 December 2026 · [Previous test](PRIORITY.md) · [Offline check](check_stela_n.py)*

**Use 1 for the main calculation and retain 0 as a real alternative.** Here age means elapsed calendar days from a chosen month start. Changing the convention for every record cancels in date differences. Changing only N moves one inferred boundary. The historical reading remains open. A separate test excludes 39 groups under exact calendar rules even if N is left unread.

## What can be read independently of Dresden?

* **Copán itself.** On the [east side, blocks 10–14](https://www.famsi.org/research/copan/monuments/CopanMonumentManualPart6.pdf#page=62), block 10 is the age slot. The manual leaves part undeciphered. Block 11 places the month first in its group. Block 14 gives 30 days. The “first” in block 11 cannot settle the age.
* **The disputed dot.** [Thompson, p. 240](https://www.mesoweb.com/publications/Thompson/Thompson1950-Chapter10.pdf#page=11) interpreted a dot in the age sign as one dawn. [Linden, Table 3 and its key](https://www.mesoweb.com/pari/publications/RT10/Linden1996-OCR.pdf#page=6) likewise codes a prefixed one under D/E. His separate `0C` concerns position. [Iwaniszewski 2007, Table 5, row 16](https://www.academia.edu/1767044/Glyphs_E_andD_in_the_Lunar_Series_from_Quirigua_Guatemala_and_Copan_Honduras) lists 1D. These readings all concern one stone.
* **A competing reading.** [Sheseña, pp. 11–14](https://revistas.ucm.es/index.php/REAA/es/article/download/REAA1010120007A/22497/23658#page=5) and [Grube, Fig. 11d–e](https://classicmayan.org/portal/doc/248) interpret an eye or seeing sign, with different proposed readings. Related forms occur on Copán Stela 9 and at other sites around the dark Moon. Such a phase spans more than one day. [Villaseñor, record 50](https://tesiunamdocumentos.dgb.unam.mx/ptd2013/mayo/0695446/0695446_A5.pdf#page=103) describes invisibility, then uses one day in [calculations 76–77](https://tesiunamdocumentos.dgb.unam.mx/ptd2013/mayo/0695446/0695446_A5.pdf#page=132).
* **A different stone on exactly the same date.** For 9.16.10.0.0 on Quiriguá Stela F, [Stuart, Fig. 2a](https://mayadecipherment.com/2020/08/01/yesterdays-moon-a-decipherment-of-the-classic-mayan-adverb-akbiiy/) reads the Moon's arrival as occurring yesterday or last night. This favors one elapsed day at Quiriguá. His second example, O′, precedes Zoomorph G by 22 days. [G gives age 23](https://www.mesoweb.com/publications/CAA/CAA02.pdf#page=26), supporting 23 − 22 = 1 for that phrase. An earlier reading assigned F a tentative zero because no numeral was apparent (Iwaniszewski, Table 1, row 4 and note 3). N uses a different expression. Quiriguá and Copán even assign different month positions on the shared date, sixth and first respectively [Zender and Skidmore, p. 10](https://www.mesoweb.com/es/informes/Xultun.pdf#page=10).

## A sky check without the eclipse table

Under correlation 584285 the shared date is **13 March 761 Julian**. [NASA](https://eclipse.gsfc.nasa.gov/phase/phases0701.html) places conjunction on 11 March at 11:42 UT. At both sites the 11th fails all four crescent tests. The 12th passes all four, a day earlier than Stuart's preferred evening. The Moon sets about 77 minutes after the Sun that evening. With the evening of first visibility labeled zero, the 13th gives **one day**. A first sighting delayed by one evening gives zero. The model assumes clear skies and an unobstructed horizon.

**An earlier calculation agrees.** [Iwaniszewski, Tables 2, 6 and 7b](https://www.academia.edu/1767044/Glyphs_E_andD_in_the_Lunar_Series_from_Quirigua_Guatemala_and_Copan_Honduras) already identified 12 March at both sites. His Copán row for N distinguishes 0.5 day at sunrise and 1 day at sunset since first visibility from 2.01 and 2.51 days since conjunction. Our calculation reproduces the evening with different criteria.

[The Bonn calculator](https://classicmayan.org/calendar-calculations/) returned **0.74 (A)** and **2.70 (M)** for this date with 584285 and the default reference 9.17.0.0.0. This reproduces Grube's 0.74. [Bonn's documentation](https://classicmayan.org/portal/doc/171) distinguishes a phase calculation from a mean calendar count. Neither number is written on N. At 12:00 UT on 13 March, about **2.01 days** had elapsed since the NASA conjunction. Rounding the calculator output to a scribal age would be unjustified.

With the first evening fixed at 12 March, correlations 584283, 584285 and 584286 put N on 11, 13 and 14 March respectively. The first falls before the modeled crescent. The other two give ages one and two. A single date cannot select a correlation.

**Check against other dates.** The two Quiriguá texts are 8,978 days apart, but the modeled evenings of 12 March 761 and 9 October 785 are 8,977 days apart. The same rule therefore gives one day at F and two at O′. A common shift cannot make both one. The rule also gives 17 days at Stela A against 15 and three at M against two or five.

At Temple 11 the strict criteria (class A) give 11 and the broader criteria (A+B) give 12. The latter include marginal cases where unaided sighting is uncertain. This matters even if the absolute correlation is discarded. The modeled first evenings at N and Temple 11 are **827 or 826 days apart**. Their Long Counts differ by 837 days. Holding the Temple age at 11 implies N = 827 − 837 + 11 = **1**, or **0** with the broader visibility criterion. The sky cannot decide uniquely.

## A later entry checks N

[Prager, Figs. 5–6](https://classicmayan.org/portal/doc/191) identifies the explicit 11 at Temple 11. Use the [sixth month of 30 days](data/monuments/stelae.csv). In the proposed alignment N starts at month 65 and that sixth month ends at 94. [D54a](https://digital.slub-dresden.de/id280742827/57) gives 1,919 and [D55a, third column from the left after the picture](https://digital.slub-dresden.de/id280742827/58) gives 7.12.16 = 2,776. Both numbers survive in [Guthe's unedited table, columns 11 and 16](https://www.gutenberg.org/files/42346/42346-h/42346-h.htm#table_2).

The interval required by Dresden is **857** days. Copán gives 837 − 11 + 30 + age at N = **856 + age at N**. Only 1 matches. This checks a proposed alignment without using the disputed 88-month total. It cannot independently decipher the sign.

## Can 39 be excluded without choosing N?

**Yes, for an exact match.** Use the existing five-month groups of 148 days and six-month groups of 177 or 178. Keep three boundaries only. Month 94 ends the Temple group in the alignment, 211 starts the previously tested [run of five](COPAN_PERIODS.md), and 223 ends the proposed cycle. The minimum group count is the number of months divided by six, rounded up. An extra group replaces five sixes with six fives. The minimum rises by 6 × 148 − 5 × 177 = 3 days.

| Months elapsed | Upper totals, differenced | Reconstructed days | Required groups | Minimum days with one more |
|---|---:|---:|---:|---:|
| 0–94 | 2,776 | 2,776 | 16 | 2,777 |
| 94–211 | 3,454 | 3,455 | 20 | 3,456 |
| 211–223 | 355 | 355 | 2 | Three groups need at least 15 months |

Both give **16 + 20 + 2 = 38**. For example, 21 groups in the middle stretch would require nine fives and twelve sixes, or at least 9 × 148 + 12 × 177 = 3,456 days. This calculation uses no Copán ages, no station 65 and no assumption about how often short groups occur. The day totals alone round to 94, 211 and 223 moons at 29.53059 days per moon. The upper totals at [D51b](https://digital.slub-dresden.de/id280742827/54) and [D52b](https://digital.slub-dresden.de/id280742827/55) are 6,230 and 6,585. The [reconstruction](data/stations.csv) uses 6,231 and 6,586. Both readings come from the same manuscript.

**A separate Copán check.** Keep day 2,776 at month 94 and repeat 223 months exactly in 6,586 days. The ends of the sixth months at [A](https://www.famsi.org/research/copan/monuments/CopanMonumentManualPart1.pdf#page=86) and Temple 11 are 11,842 days or approximately 401 moons apart. Their complement in two turns is 45 moons in 1,330 days. That leaves 84 moons in 2,480 days. The three stretches force **16 + 8 + 14 = 38**, without M's or N's age. With 6,585 days the 45 moons have only 1,328 days against a minimum of 1,329. Neither count then fits these two records.

**Limits.** A [39-group example](results/correction/witnesses.csv) with N = 0 reaches 1,919 but gives 2,775 at month 94. Moving only the reconstructed day at month 211 from 6,231 to 6,232 permits 39 in the three-boundary test. No such change is assumed for the manuscript. A constructed 38-group example fits all four trial dates, the reconstructed entries through 100 and day 6,231. It cannot reproduce both proposed runs of five. These are selected tests. A full match to every entry, an instruction to repeat the calendar and historical use of either count remain unestablished.

## Reproduce

Run `python3 -B check_stela_n.py` and `sha256sum -c priority.sha256 --quiet` offline. [Five lunations of JPL DE441 samples](data/monuments/stela_n_de441.csv) use [the existing reader](prepare_evidence.py) for [JPL Horizons](https://ssd.jpl.nasa.gov/horizons/), targets 10 and 301 geocentric and 10 for rotation, every six hours over ±108 hours from each mean center. [NASA phase times](data/restarts/new_moons.csv) use the annual offsets in the phase table. [Yallop and Odeh](EVIDENCE_SOURCES.md) each use A and A+B with a clear horizon, [Copán](https://whc.unesco.org/en/list/129/maps) and [Quiriguá](https://whc.unesco.org/en/list/149/maps) site coordinates, and S5 rotation at nominal and ±300 seconds. The first passing evening was stable under all three rotation settings. The models share inputs and cannot recover actual sightings.

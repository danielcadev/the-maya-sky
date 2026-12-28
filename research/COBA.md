# A separate test from Cobá Stela 1

*The Maya Sky · 27 December 2026 · External comparison*

[Main findings](EVIDENCE.md) · [Lunar models](LUNAR_MODELS.md) · [Three-date control](DATE_TEST.md) · [Design](COBA_CONTROL.md) · [Follow-up](COBA_FOLLOWUP.md) · [Calculation](EVIDENCE_METHODS.md#cobá)

**Cobá provides a test of a lunar counting assumption outside the eclipse lists.** An unbroken 1,447-day count over 49 months cannot reproduce the three lunar ages below, even allowing every order of 29- and 30-day months and an error of a day at each date. The conflict requires the remote Era date. The two historical entries alone do not exclude this broad family.

The inscription predates the proposed Dresden epochs and comes from another community. Nobody observed the Moon at the mythical Era. The argument tests a retrospective computation. Transferring a single rule between these sources is a deliberately strong experiment. We found no evidence of an uninterrupted shared calendar from Cobá to 1048.

## 1. Independent evidence and prior explanations

The readings come from [Stanislaw Iwaniszewski, Table 3, p. 36](https://cienciasespaciales.unah.edu.hn/dmsdocument/14834-revista-ciencias-espaciales-otono-2020-pdf#page=36), checked against [Andreas Fuls, section on Cobá](https://doi.org/10.1017/S0956536107000168). [David Stuart, pp. 2 and 6](https://www.mesoweb.com/stuart/notes/Coba.pdf#page=6) discusses the Long Counts and events. These are different readings of one monument. We use the three complete, unbracketed entries from Stela 1. The restored anniversary date is omitted. The date of the accession and its role in any backward calculation have been debated.

| Event | Long Count | Days since Era | Lunar age | Glyph C numeral | Interpreted length from Glyph A |
|---|---|---:|---:|---:|---:|
| Era | 13.0.0.0.0 | 0 | 23 | 1 | 30 |
| Period ending | 9.12.0.0.0 | 1,382,400 | 25 | 1 | 30 |
| Accession | 9.12.10.5.12 | 1,386,112 | 19 | 1 | 30 |

Fuls discusses a 29.5-day calculation from the accession. [Iwaniszewski, pp. 36–38](https://doi.org/10.5377/ce.v13i2.11261) gives a different reconstruction, using a distance of 115 × 11,960 days and other operations. Using 11,960 for a long distance has clear precedent. Neither reconstruction requires the full set of assumptions below. In particular a distance calculation can use different conventions for the age and for the number of the month.

## 2. A six-day shortfall without a correlation constant

The start of a month has day coordinate **date minus lunar age**, up to a common convention. The three coordinates are −23, 1,382,375 and 1,386,093. The Era to accession interval between month starts is **1,386,116 days**. Two uncertain ages allow 1,386,114 through 1,386,118. A common shift, a different day zero or an inclusive age convention used consistently cancels.

In an unbroken 49-month calendar, 958 periods take 1,386,226 days. Four months before that boundary, the elapsed days range from 1,386,106 to **1,386,110** because those four months take 116–120 days. Three months before the boundary even the smallest value is 1,386,136 days. Thus **no whole month start lies inside the interval**. This needs neither a fixed run order nor a rule for Glyph C. A rephasing, an alternative reading or a change in computation between entries can escape the result.

## 3. What does the month numeral add?

Assume that the Glyph C numeral advances every lunar month and repeats after six. Since each numeral is 1, the elapsed month counts must be divisible by six. Ignore head variants, which can add further restrictions. Test any repeating 29/30 sequence with the indicated period and day sum. The first column of results uses just the Era and accession ages with ±1 per reading. The final column requires all three ages and the same clock throughout.

| Days per months | Possible months, ages only | Divisible by six | All three with uniform C |
|---|---|---|---|
| 59/2 | 46,987 | No | No |
| 1,447/49 | None | — | No |
| 2,392/81 | 46,938 | Yes | Yes |
| 4,400/149 | 46,939 | No | No |
| 11,959/405 | 46,942 | No | No |
| 11,960/405 | 46,938 | Yes | Yes |

The 29.5-day example is instructive. The interval between the two **dates** is 46,986 × 29.5 plus 25 days, as in Fuls. Once the two **ages** are subtracted, the implied start interval is half a day short of 46,987 × 29.5. A continuous month counter advances by one extra month because the age wraps around. A computation using the quotient of elapsed days alone can keep the C numeral unchanged. This distinguishes the two procedures and does not establish which was used.

The two surviving periods have exactly the same mean. They fit the three ages even without adjusting them if arbitrary sequences are admitted. Requiring Glyph A to mean 30 days at the current month, or alternatively at the preceding month, preserves those two families. Every simple floor calendar in the table fails the joint test, including at ±1 day per age. All six broad families can fit the two historical ages and C alone at ±1, ignoring A. The Era entry is doing essential work.

[Transcribed fields](data/evidence/coba.csv) · [All 288 cases and example sequences](results/evidence/coba_schedules.csv)

## 4. A 42-month test of the survivors

Both surviving periods imply 46,938 months from the Era month to the accession month. Another 42 months make 46,980, which equals 580 × 81 or 116 × 405. The total must therefore reach 1,387,360 days. Those last 42 months take **1,244 days** at the exact ages or 1,242–1,246 with the allowed errors.

Even the shortest permitted block needs 24 months of 30 days, leaving 18 of 29 days. Eighteen separators permit at most 19 groups of long months. There must be **at least five neighboring 30–30 pairs** within the block. Repeating alternating 17- or 15-month runs allows at most three such junctures in the 41 internal gaps. Consequently neither survivor works with that additional structure. This is a conditional constraint on the *arrangement* of months.

## 5. Can the same sequence also fit the 69 station days?

Allow an arbitrary relative rotation between the two texts. Ask whether **some** word with the given total fits both the three ages with uniform C and all 69 restored station days, the latter within one day. Every rotation can use its own word. This is a permissive compatibility screen. It does not date either source from the other.

| Period | Fits Figure 1 by itself | Feasible rotations at exact ages | At ±1 per age | Exact ages, A gives the current month |
|---|---|---:|---:|---:|
| 2,392 days / 81 months | Yes | 0 of 81 | 76 of 81 | 0 of 81 |
| 11,960 days / 405 months | Yes | 230 of 405 | 405 of 405 | 117 of 405 |

The 405-month sequence has much greater freedom. Repeating an 81-month sequence five times is a restricted member of it. With two days of tolerance for the stations, even the 81-month version admits 67 rotations at the exact ages. With Guthe's 11,958-day ending the 11,960-day total fails the one-day test before adding any evidence from Cobá. Counts of rotations are measures of flexibility. They have no probabilistic interpretation.

A meaningful follow-up would be a secure independent reading of the month-length glyphs, an explicit operation joining the Era and the historical dates, or a check of additional well-preserved ages on one contemporary monument. A different operation at the Era would remove the reason to join all three observations. This comparison offers **no basis to rule out a local Dresden calendar from Cobá alone**.

[All 48 transfers and witnesses](results/evidence/coba_transfer.csv) · [Independent verification](verify_controls.py)

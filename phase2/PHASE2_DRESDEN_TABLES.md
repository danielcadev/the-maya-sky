# Three tests of the Dresden tables

## Protocol fixed before scoring

**Scope.** The three scripts read the preserved v1 study and public ephemerides. They write no data files. Dates and geographic sites are fixed before comparison.

- **Moon.** Retain v1’s 1083 start, 358-month restarts and four-site 1151–1500 sample. Pair each new moon with its following full moon. Count umbral eclipses above 3° at any v1 sample, then check maximum eclipse alone. Rotate the schedule through all 358 phases. Separately condition on worldwide umbral opportunities and test visibility.
- **Venus.** Use the D24 Long Count and Aldana’s two corrected starts. Test 61 then 65 consecutive morning returns, two correlations and two horizons. Compare against 584 days, a rounded 583.92-day rule and all cyclic placements of the two correction levels. Score mean absolute day error.
- **Mars.** Check the published 818 entry separately. Test the unchanged 780-day extrapolation on complete cycles in 1151–1500. Compare the same marks at shifts of 0, 260 and 520 days and at all distinct phases. Score the entry during retrograde and the internal divisions against apparent turning points and maximum elongation.


## 1. The Moon and the 14 extra stations

The 55-station reading follows [Justeson & Lowry (2025)](https://doi.org/10.1126/sciadv.adt9039). Lunar interpretations have an independent history, including [Iwaniszewski (2023)](https://doi.org/10.5377/ce.v14i2.17083). We test whether regional visibility adds information once worldwide eclipse opportunities are fixed.

The [NASA lunar catalog](https://eclipse.gsfc.nasa.gov/LEcat5/LEcatalog.html) and [v1 geometry](../research/results/roles/transfer_lunar_sky.csv) give **117 of 470** solar misses with potential lunar visibility. Of the 14 extra stations, **9** have at least one such match. Their lunar month numbers are 17, 23, 111, 152, 158, 246, 287, 293 and 381. Months 23 and 381 coincide after a 358-month restart. Month 65 has none.

| Schedule | Solar misses | Lunar matches (partial / total type) | Above 3° at maximum | Rotated expectation, phases at least as good |
|---|---:|---:|---:|---:|
| Original 55 | 470 | 117 (69 / 48) | 91 | 36.93, 56/358 |
| Extra warnings only | 155 | 58 (1 / 57) | 47 | 11.70, 18/358 |
| All 69 | 625 | 175 | 138 | — |

The extra stations add 157 distinct months, two with regional solar hits. We use the Moon’s altitude at five instants from umbral ingress through egress at Chichén Itzá, Uxmal, Tulum or Cozumel. Penumbral-only events are excluded. A total-type event can be only partly visible. Weather, perception and actual sightings are unknown.

The rotation control averages solar-miss match rates, scaled to the observed sample size. A stricter control holds worldwide eclipse opportunities fixed. Of 507 umbral events in months without regional solar hits, 312 qualify locally. Randomly allocating those 312 visibility labels gives **112.00 expected vs 117** among 182 opportunities and **59.69 vs 58** among 97 extra opportunities (exact upper tails 0.196 and 0.696). Drawing 14 of 69 station labels at random gives 6.49 qualifying labels on average, with 9 or more in 11.42% of draws. Eclipse seasons account for much of the overlap. Evidence for local lunar targeting is weak.

## 2. Venus depends on the starting date

**Prior work.** John E. Teeple identified the correction scheme ([1926](https://www.jstor.org/stable/661554), [1930, pp. 94–98](https://www.mesoweb.com/publications/CAA/CAA02.pdf#page=69)). Floyd G. Lounsbury discussed the arithmetic and dating ([1978, note 12](https://www.encyclopedia.com/science/dictionaries-thesauruses-pictures-and-press-releases/maya-numeration-computation-and-calendrical-astronomy), [1983](https://as.amphilsoc.org/repositories/2/top_containers/30899)). Gerardo Aldana reinterpreted the sequence in 2016. Our audit ranks the admissible intervals and separates their length from the proposed starting date.

Following [Aldana 2016, pp. 65–69](https://escholarship.org/uc/item/6cr1s6jd), take [D24](https://digital.slub-dresden.de/id280742827/24) 9.9.9.16.0 plus 37,960 days, then 33,280 or 68,900 days. The first interval is 57 × 584 − 8. Their difference is 61 × 584 − 4, an inferred interval. In this reading of [D46–50](https://digital.slub-dresden.de/id280742827/49), cycles 122–182 subtract eight days, cycles 183–247 subtract twelve cumulatively.

At Chichén Itzá (20.68° N, 88.57° W), first morning return means the first dawn with Venus at least 3° above the chosen skyline when the rising Sun reaches −6°. We interpolate daily topocentric apparent coordinates. This is a geometric proxy with no atmospheric extinction model.

| Correlation | Skyline | 584 days | D24 | Rounded 583.92 days |
|---|---:|---:|---:|---:|
| 584283 | 0° | 619 | 1,879 | 2,471 |
| 584285 | 0° | 435 | 1,627 | 2,219 |
| 584283 | 3° | 905 | 2,173 | 2,765 |
| 584285 | 3° | 661 | 1,921 | 2,513 |

Cells are absolute error sums in days over 126 returns. Divide by 126 for mean error. **584 days wins all four absolute tests**, best at 435/126 = 3.452 days. All 126 cyclic placements of the correction levels tie in each case. The absolute comparison cannot identify their timing or settle the calendar correlation.

**Isolating interval length** by subtracting paired return dates cancels the epoch. At 0° / 3°, the error sums for 69 overlapping 57-cycle pairs are 306 / 307 uncorrected, 246 / 245 with −8 and 85 / 96 with the rounded mean. For 65 overlapping 61-cycle pairs they are 311 / 312, 109 / 144 with −4 and 98 / 137 with the mean. Both cuts improve elapsed time over 584, yet simple mean arithmetic does better.

**Preserving 1 Ahau.** A signed adjustment c must satisfy 584n + c ≡ 0 (mod 260). We enumerated all 282 solutions with 1–125 cycles and |c| ≤ 292 days. Every observed span is within 120 days of 584n. For any larger adjustment, moving 260 days toward zero strictly improves every error because 292 − 130 > 120. At fixed lengths, −4 for 61 and −8 for 57 uniquely minimize every pair’s error. Among 147 candidates through 65 cycles they rank first and second against 583.92n (0.88 and 3.44 days) and from the same 61 modeled dawn starts (mean errors 1.672 and 3.574 days at 0°, 2.197 and 3.525 at 3°). Across all 125 gaps, 122/−8 wins on dawn pairs (1.50 days, only four pairs), with 61/−4 second and 57/−8 fourth. No modeled start actually lands on 1 Ahau under either correlation or skyline. The alignment tests ritual-day preservation conditionally.

## 3. Mars has a strong entry and weak subdivisions

Use [D43b–45b](https://digital.slub-dresden.de/id280742827/46), [Bricker, Aveni & Bricker 2001, Table 1](https://doi.org/10.1073/pnas.98.4.2107), 9.19.7.15.8 + 584283 (JDN 2019911). In 818, the +78 entry falls between stationary days +53 and +118, near greatest solar elongation at +85. The proposed entry is known from earlier research.

- **Entry.** In 163 complete later runs, +78 is retrograde **162 times**. The same ritual day at +338 or +598 scores 0 each. Of 780 daily placements, 16 match or beat 162. Only three preserve the ritual day, giving a coarse rank of 1/3.
- **Internal marks.** Repeat [19 + 19 + 19 + 21](https://bibliotecapleyades.net/CIENCIA/dresden/dresdencodex05.htm) ten times. Across 489 turning points and elongation maxima, the nearest mark is **2,527/489 = 5.168 days** away on average. Shifting every mark by 260 or 520 days gives **4.597 and 4.810 days**. Of 78 distinct daily alignments, 71 do at least as well. The fine divisions show no advantage.

The ritual control keeps all 40 marks and permutes the three 260-day placements. Geocentric Mars-system longitude decreasing to the next daily sample defines retrograde. The two direction changes and local elongation maximum all exceed 90° solar separation. Sampling is near 23:30 local mean time. These are geometric phases, with no assumption of a surviving observation log or uninterrupted historical reuse. All phase ranks include ties.

## Verification

Run `python3 -B phase2/verify_phase2.py` from the repository root with NumPy and internet access. It checks v1 manifests, rebuilds the alert sets and calls [NASA/JPL Horizons](https://ssd.jpl.nasa.gov/horizons/manual.html) (DE441, JDUT, targets 10, 299 and 4). It prints numeric input digests, checks the Venus schedules and distances to Mars marks independently, and writes no data files. The sealed inputs are under `research/`.

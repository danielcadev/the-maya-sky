# Does the Dresden Seasonal Table correct solar drift?

**The published alignment catches five consecutive March equinoxes. A 364-day calendar with the same start does equally well under strict scoring. Neither maintains the alignment.**

## What was tested

[Bricker & Bricker 1988, Table 3, Fig. 15 and pp. S21–24](https://articles.adsabs.harvard.edu/pdf/1988JHAS...19....1B#page=18) and [Bricker & Aveni 2014, pp. 11–14, Table 1](https://www.mesoweb.com/pari/publications/journal/1501/Bricker-Aveni.pdf#page=3) give a specific, partly reconstructed reading of D61–69. With correlation 584283, 10.6.1.1.5 + 91 days opens the upper register on 11 October 949. The inferred lower entry follows 218 days later. Each register repeats after two 91-day rows.

- D68a column 23 opens a six-day equinox window on 20 March 950. The row sums agree with JDN 2068119 and 10.6.1.13.16 in the 1988 table. The 2014 prose prints .14.
- D66b column 4 marks one day on 21 June 950, 93 days after the March opening. September and December follow by repetition at +182 days. Their identification is less direct.

## Results

We compared the published spacing with equal 91-day quarters, retaining the March anchor and identical window widths. Each score counts 20 events. The null rotates both registers together through all 182 distinct daily placements.

| Gregorian years | D68a March / September | D66b June / December | Published hits | Equal-quarter hits |
|---|---:|---:|---:|---:|
| 950–954 | 5 / 1 | 0 / 0 | 6 | 6 |
| 955–959, continued without adjustment | 0 / 0 | 0 / 0 | 0 | 0 |

March falls on window days **1, 2, 4, 5, 6**, reproducing the published sequence. Both 950 solstices fall one day late. For 950–954 the rotation mean is 70/182 = 0.385 hits. **7/182** published-spacing rotations and **6/182** equal-quarter rotations reach six hits. The anchor was identified retrospectively, so these ranks cannot establish intent. Allowing ±1 day gives 9 vs 7 hits. Separately, using 584285 gives 8 vs 6. The small solstice advantage depends on dating assumptions.

**Drift.** Twenty quarters equal 1,820 days, also seven Tzolk'ins. Five tropical years exceed that by 6.211 days. Horizons gives 6.210–6.226 days across the four seasons from 950 to 955. Adding six days after one block restores 6/20 hits in 955–959. This modern check demonstrates the effect of a reset. The tested sequence alone supplies no evidence that such a reset was used.

### Chichén Itzá zeniths and possible resets

In 950–959, Horizons apparent declination (quantity 2) crossed 20.68° N on May 23 and July 20–21 locally. These are geometric proxies. With no designated zenith column in this reading, we counted each date once if it opened any interval in either register. **5/20** matched, against 5.38 expected and 131/182 common rotations doing as well. Bare 91-day boundaries scored 0/20. Giving each quarter 13 evenly spaced starts, matching the number of intervals, scored 6/20.

[Bricker & Bricker, Table 1 and pp. S9–10](https://articles.adsabs.harvard.edu/pdf/1988JHAS...19....1B) give 13 distinct reconstructed Ring/Serpent bases (266–1052, counting 958 once). Excluding each register’s first base and the reference case of 949 leaves ten candidate resets. We applied +91 uniformly, then scored the next ten equinoxes per upper entry or solstices per lower entry, plus ten zeniths per entry. The two 371 entries share zeniths. Counts are event–register pairs.

Fresh versus continued from the preceding same-register base gave **2 vs 0** seasonal hits (2/80 equinoxes, 0/20 solstices) and **12 vs 15** zenith hits per 100. Rotating both schedules together matched or exceeded those gains in **61/182** and **153/182** phases. Starting uniformly at +182 gave 2 vs 11 and 15 vs 11 (178/182 and 23/182). Neither rule reliably restores alignment. The test assumes no individually fitted offsets and establishes no historical restart sequence.

## Reproduce

Run `python3 -B phase3/verify_phase3.py` with internet access. It uses only the standard library. [NASA/JPL Horizons](https://ssd.jpl.nasa.gov/horizons/manual.html) supplies DE441 apparent geocentric solar longitude of date (quantity 31) every six hours in UT. Interpolate 0°, 90°, 180° and 270° crossings and use proleptic Gregorian local mean dates at Chichén Itzá (88.57° W). Daily resampling changes no local date. The verifier independently expands both calendars, checks all rotations and writes no files.

# The Maya Sky

Independent, noncommercial research by Daniel Castrillón on the astronomy of the Dresden Codex.

## Stela N · 28 December 2026

[Day zero or one?](STELA_N.md) · [Offline check](check_stela_n.py)

Use one elapsed day as the working value and keep zero as an alternative. The reading is uncertain. A separate test at months 94, 211 and 223 forces **38 groups** under the exact day rules, independently of the age at N. Run `python3 -B check_stela_n.py`.

## What may be new at station 65? · 28 December 2026

[Priority review](PRIORITY.md) · [Gaida and Tear comparison](data/priority/gaida_tear.csv) · [Source register](data/priority/sources.csv) · [Verify](check_priority.py)

Gaida and Tear already drew a Copán grouping that reaches months 23, 65 and 88. The possible contribution is a narrower mathematical exclusion. Under the stated readings and calendar rules, **day 1,919 at month 65 forces 38 groups**. This follows from two records even without the proposed runs of five. A one-day change in the assumed age at N removes the month-65 exclusion. No historical use of a 39-group calendar or claim to first publication follows.

Run `python3 -B check_priority.py` and `sha256sum -c priority.sha256 --quiet` offline.

## Station 65 · Final check · 28 December 2026

[Final report](RESEARCH.md#station-65) · [Offline comparison](explore.html#station65) · [Numerical evidence](results/correction/registers.csv)

The strict Copán model gives **1,918 days**, D54a records **1,919**, and the proposed 1043 and 1048 eclipse dates are **1,920** Julian calendar days apart. The model already falls short by month 41. The comparison leaves a correction at station 65 and an actual warning for 1048 unproven.

Run `python3 -B verify.py --station65` for the short check, `python3 -B verify.py` for the full pilot verification and `sha256sum -c outputs.sha256 --quiet` for the complete output manifest.

## Five consecutive eclipse warnings? · 27 December 2026

[Six-page brief](Five-Brief.pdf) · [Interactive experiment](five.html) · [Findings](FIVES.md) · [Madrid](MADRID.md) · [Copán and Naranjo](MONUMENTS.md) · [Four-record test](COPAN_PERIODS.md) · [Lunar tests](FIVE_LUNAR.md) · [Primary sources](FIVE_SOURCES.md) · [Reproduce](FIVE_METHODS.md)

**Five dates can mean different things.** The 1997 Madrid proposal gives 0, 6, 12, 17 and 23 moons, the same as Dresden's opening with an inferred zero. Three Copán dates admit two ordinary calendar readings that reach 23 in 679 days. Neither fits the proposed zero. No separate text examined requires five warnings at six-month intervals with both neighbors excluded.

**Month 23 on D53a would change two other groups.** The alternative selections put 23 at the start of a six or seven. A narrow shared window and two repaired day names force five at 76–100 and 211–235. Include the unlisted neighbors 70 and 205 and these fives become sixes. [Try the switches](five.html#plate).

**Try to break the match.** Add Stela A to three Copán dates. The literal 223-, 358- and 405-month interval sequences all fail as one uninterrupted lunar calendar. Change the number of groups at 223 from 38 to 39 and impose the two fives. With fixed 148-day short groups and 6,586 days, 7,920 orders reach 23 on day 679. Every one misses day 1,919 at month 65. [Change one assumption](five.html#orders) · [See the derivation](COPAN_PERIODS.md)

**Test the starting year.** With 127 later four-site solar opportunities, 358 leads the three fixed rules from 1083 and 1116. The ranking reverses in favor of 405 from 755 and 926. A separate five-millennium lunar test gives 62 exact paired returns at 223, 36 at 358 and none at 405 among 120 selected origins. Two early cases refute an apparent exclusion of an eclipse at 23. [Try local visibility](five.html#handoff).

Open `five.html` offline. Run `python3 -B check_monuments.py` for a short independent check of the inscriptions, calendar rival and 755 results. Run `python3 -B check_periods.py` to verify the four-record test independently. The [reproduction guide](FIVE_METHODS.md) documents the earlier 499-output build and the final update. Earlier studies follow.

## D53a and the fourteen connecting stations · 27 December 2026

[Read the six-page brief](Stations-Brief.pdf) · [Try the offline experiment](stations.html) · [Examine all 14 stations](ROLES.md) · [Test without assuming 55](CAPACITY.md) · [Check Copán](COPAN.md) · [Inspect the data](results/roles/station_index.csv) · [Review the sources](ROLE_SOURCES.md) · [Reproduce the calculations](ROLE_METHODS.md)

**What can the manuscript tell us without picking a year?** Column 4 on D53a points to 679 days, or 23 lunations. Its first day and the first day of month 241 on D53b cannot both fit one 23.55-day nodal window. After two local repairs there are three possible sets of 55 under that test. Two include 23. Only the reference keeps groups of six or seven throughout.

**Positions 23 and 65 are incompatible within the same selection.** The edited first days put the fourteen connectors in groups of nine and five. All 45 cross-group pairs exceed the common window even after widening it by two days. Without assuming a count, the maximum at 23.55 days is 55 under the two local repairs. [Change the center](stations.html#phase) to see shorter lists that let 223 or 405 win.

**A lunar example tests the alternative.** From June 503 at Copán, replacing five positions gives 36 of 36 modeled lunar opportunities and all nine group starts. The fixed calendar names fail for every one. The same joint success never recurs for that reading in 1,018 later windows. [Try the alternative](stations.html#case503).

**The restart comparison depends on the target.** From the two preferred solar starts, 358 leads the other fixed rules on both coverage and hits per warning through all 16,384 shared additions. The linked 23 and 381 positions are indistinguishable in the continuing 358 schedule. Mixed rules and a recalculated 405 can compete. The [lunar test](stations.html#copan) shows why changing the epoch or eclipse type can reverse a ranking.

Run `python3 -B check_d53.py` for the short independent test. Run `python3 -B reproduce.py` for the full offline rebuild. The previous studies below document how the question arose.

## September 1048 and the eight months · 27 December 2026

Start with the [six-page research brief](Research-Brief.pdf) or the [interactive evidence explorer](evidence.html). Read the [main findings](EVIDENCE.md), [earlier table audit](ORIGINS.md), the [test in calendar days](DAY_RESULTS.md), [source audit](EVIDENCE_SOURCES.md) and [reproduction guide](EVIDENCE_METHODS.md). All pages and numerical inputs are included. The prior explorer and reports remain below.

**Motivation for the station audit.** The [anchor-free pair check](NEXT_TEST.md) explains why a warning in February 919 would conflict with one in September 1048 for any ordering of 223- and 358-month steps, and how changing a single station can remove the conflict. Run `python3 -B check_pairs.py` on the bundled tables.

**How much is a correct date worth?** Using the month of the eclipse as given, an ordinary calendar rule fits the date exactly from three earlier dates. Across 5,984 choices of three, 94 force the correct day and 30 force a wrong one. [Try choosing the dates](evidence.html#three) or read the [short proof and the transfer test](DATE_TEST.md). No choice forces a single day if each earlier date can move by a day.

**An independent check of lunar counts.** The [49-month audit](LUNAR_MODELS.md) finds an extra short table under the published grouping rule. Run `python3 -B check_49.py` to inspect the count. The [separate test of Cobá Stela 1](COBA.md) uses three inscribed lunar ages without a correlation constant. Its strongest exclusions require the calculation for a mythical date.

**When does 1048 become one of the eight?** Under the additional hypothesis that a table began in June 931, September 1048 is exactly 1,450 lunations later. The 55 intended stations force three long steps and a warning at month 376 of an April 1018 table. The corresponding day interval is 11,103. The [proof and the check of Figure 9](ORIGINS.md) identify the assumptions, alternative readings and conflicting dates. The explorer separates a required warning from a required restart.

**A missed month and a missed day are different tests.** The September eclipse is absent in all five periodic phases from 1083, including the full 69 stations. All five cover it from 1116 with the 55 intended stations and retention. The sky by itself leaves several phases indistinguishable. In a fixed 48,873-day model, 98 of 223 shared warning months have different warning-day sets.

A day test uses three dates and a two-day bound on the error in each interval. It rejects one rigid 1116 clock, then identifies the precise one-day change in 964–982 that rescues 57 dated requirements. A wider test explains why that correction cannot supply a missing month. The evidence is conditional. No historical forecast for 1048 or evidence of an actual adjustment in 982 was found.

Run `python3 -B reproduce.py` with Python 3.10 or newer to rebuild and verify the numerical studies offline, using the standard library and CPU. All four HTML explorers work directly from disk.

## Restart study · 27 December 2026

**Can the eclipse record distinguish a 358-month restart from a mixture of 358 and 223, or from a 405-month table whose warnings are recalculated?**

Open the [offline explorer](explore.html), read the [results and proof](RESTARTS.md), inspect the [source audit](RESTART_SOURCES.md) or follow the [reproduction guide](RESTART_METHODS.md). The [comparison plan](RESTART_PROTOCOL.md), [order test](ORDER_PROTOCOL.md) and [405-month control](BLOCK_CONTROL.md) record which questions were added when.

With 55 intended stations and both overlapping tables retained, the 358 rule matches 123 or 122 of 127 regional geometric eclipses in 1151–1500 from the two preferred starts. Fixed 405 matches 80. Fixed 223 matches 95 or 112. A modern control that recomputes warnings every 405 months reaches 122–123. Hit counts alone cannot identify historical practice.

Only eight months per 1,655-month cycle distinguish the five phases of the mixed rule. The [1048 case](results/restarts/case_1048.csv) shows why the rule for retaining old tables matters. An independent counting method checks the [53,130-order experiment](results/restarts/order_summary.csv).

## Earlier single-table study · 27 December 2026

**Can visible solar eclipses distinguish the Dresden alert sequence from a regular schedule with the same 69 alerts in 405 lunations?**

The original question asked how many alerts match a solar eclipse at one location, how many match only across a larger region, and how much those counts depend on dates, Earth's rotation and the horizon. Earlier studies already cover substantial parts of that question. We keep it as a diagnostic and test where the schedules actually disagree.

- [Research review and findings](RESEARCH.md) covers the manuscript, competing interpretations, Venus, the 2026 correction, the supplement audit and both solar experiments.
- [Transfer protocol](PROTOCOL.md) records the decision rule before the second experiment was scored.
- [Reproduction guide](REPRODUCE.md) lists sources, conventions, limitations and file definitions.

### Single-table result

The two schedules agree on 61 of 69 lunations. For the four proposed historical starts, they capture the same regional events across 192 modeled scenarios. For 749 later test starts, the regular schedule averages 0.246 more matches per run. This tests a mathematical property of two fixed schedules. It cannot establish historical practice, the origin of the manuscript or whether anyone noticed an eclipse.

### Run only the earlier study

Use Python 3.10 or later, standard library only. Run from this directory.

```bash
python3 -B pilot.py
python3 -B transfer.py
python3 -B verify.py
```

Start with [pilot counts](results/summary.csv), [figure cross-check](results/figure_crosscheck.csv) and [transfer counts](results/transfer_summary.csv). Always distinguish the physical document, a modern reconstruction and what the sky model permits. An alert without a local eclipse need not be a historical error.

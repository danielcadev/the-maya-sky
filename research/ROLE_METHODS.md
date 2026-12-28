# Reproduce the fourteen-station study

*The Maya Sky · 27 December 2026*

[Findings](ROLES.md) · [Copán](COPAN.md) · [Source audit](ROLE_SOURCES.md) · [Viewer](stations.html) · [Earlier numerical methods](EVIDENCE_METHODS.md)

## Run locally

Extract the whole archive. Open `stations.html` directly in a browser. All charts and scores use embedded data. Local supporting documents need the rest of the folder. External publication and manuscript links require a connection.

Use Python 3.10 or later without optimization. All numerical work uses the standard library and a CPU. Run the following in the project root.

```sh
python3 -B check_d53.py
python3 -B check_rows.py
python3 -B verify_roles.py
python3 -B verify_capacity.py
python3 -B verify_copan.py
```

The first command is a short calculation from the unedited names, column map and catalog dates. The separate [row check](check_rows.py) tests all one-column repairs using the day names alone, checks the partial labels and exceptions in the three-day sequences, then locates the corresponding forecasts in the bundled results. The three verifiers also use those results. For a complete rebuild, including the earlier research and four self-contained viewers, run the following.

```sh
python3 -B reproduce.py
sha256sum -c outputs.sha256 --quiet
```

The last command uses GNU coreutils. This earlier release covered 292 generated CSV files and three HTML files. The [current manifest and verification](FIVE_METHODS.md) cover 495 CSV files and four HTML files. A difference in a platform’s floating-point routines can change the final printed digits. Inspect any difference before replacing a manifest. Source files, prose and typeset briefs are distributed separately from that calculation manifest. The rebuild checks the input and design hashes before running the scripts. No external downloads enter the rebuild.

A clean Linux extraction of the earlier release on 27 December 2026 was rebuilt using Python 3.14.11 with the entire results directory and all three generated HTML files removed first. The run completed in 4 minutes 30 seconds and matched all 295 digests byte for byte. The separate read-only row test was checked against the same results.

The optional browser check uses an existing Playwright and Chromium installation. Run `python3 -B viewer/verify_stations_browser.py`. Set `CHROME_BIN` if needed. It disables the GPU, goes offline, compares 25,680 hit and warning pairs with the Python output, tests keyboard controls and CSV export, and checks seven viewport widths. The browser uses explicit issuer lists, while the main scorer uses sets of bits.

## Analysis order and limits

| Stage | Design record | Scope of the record |
|---|---|---|
| Fourteen stations | [Protocol](ROLE_PROTOCOL.md) | Earlier 1048 and restart results were known. New classification, clock variants and paired additions were specified before the expanded scores. |
| Calendar and geography | [Role methods below](#calendar-tests) | Follow-ups include group layouts, the free day-name window, joint constraints, alternative month assignments, geographic envelopes and the 21% threshold. |
| Early lunar example | [Copán plan](COPAN_PROTOCOL.md) | The published positions and a coarse visibility check had been seen. |
| Anchor dependence | [Transfer plan](COPAN_TRANSFER.md) | Initial scores from May 301 and the 135-month alternative were known. |
| Group representatives | [Interval plan](ENDPOINT_PROTOCOL.md) | The five printed 23-month gaps and preliminary checks motivated the test. |
| June 503 | [Selection checks](COPAN_503_PROTOCOL.md) | The promising match was known before the joint test was applied. |
| Variable list lengths | [Calendar capacity test](CAPACITY_PROTOCOL.md) | The 55 results and initial capacities were known. The separate complete-window scores were computed after this record. |
| Later lunar catalogs | [Temporal transfer](LUNAR_TRANSFER_PROTOCOL.md) | The test was recorded before obtaining the later topocentric geometry. The worldwide catalog and earlier work were already available. |

These are locally hashed analysis records. They provide integrity checks without an external timestamp or registration. No single probability of historical intent is estimated. Overlapping windows, common ephemerides, grouped dates, repeated phases and choices made after inspecting results prevent an independent-trials interpretation.

## Inputs and identifiers

- [Station map](data/stations.csv) contains the 69 lunations and Figure 1 days. [Guthe’s table](data/evidence/guthe_1921.csv) supplies the unedited and edited readings. [Additional plate checks](data/roles/registers.csv), [picture locations](data/roles/pictures.csv), [Figure 7](data/roles/figure7.csv) and [88-month pairs](data/roles/iw_linear.csv) are separate transcriptions. The [source audit](ROLE_SOURCES.md) documents access and page numbers.
- `column` runs from 1 to 69. `month` counts elapsed lunations, 1 to 405. A start is zero. An ending position at 405 can coincide with the next start. The 14 connectors are the complement of the published 55 within the listed 69. A missing number is left empty. Zero denotes an actual zero where a count or a Boolean is expected.
- `k` is the signed lunation index in the [new moon list](data/restarts/new_moons.csv). The [solar catalog](data/restarts/eclipses.csv) attaches to the new moon. Each [lunar catalog](data/roles/lunar.csv) entry is the full moon **following** the indexed new moon. The dates differ by 12–17 civil labels. A change in phase attribution relative to the target is a change of model.
- Solar catalog dates and `tt` use dynamical time at greatest eclipse. Epoch labels use UT new moons. Copán dates use local mean solar day at greatest eclipse. The source convention is Julian through 4 October 1582 and Gregorian from 15 October. The relative-day test uses integer noon day numbers. Dates from the same event can differ across clocks.
- [Input hashes](role_inputs.sha256), [early lunar data](copan_inputs.sha256), [Table 7](endpoint_inputs.sha256) and [later lunar data](lunar_transfer_inputs.sha256) protect the new inputs. The project also checks all earlier input manifests. The main analysis never executes source-page JavaScript.

## Calendar tests

[role_evidence.py](role_evidence.py) makes the [69-column register](results/roles/register.csv), family graph, layout rotations, clock variants, successor dates and epoch-free pair counts. The manuscript count uses place values 1, 20, 360 and 7,200. A day name combines residues modulo 13 and 20. Internal day ordinals use 1 Imix at zero. Guthe’s first day is the reference for the name test. The inferred following two days are explicitly marked.

[role_design.py](role_design.py) splits the 405-month circle at each gap of five, preserving a six-month run over the endpoint. It enumerates all 6,960 ways to place one contiguous run of six in eight groups and seven in the ninth. It then tests 17-, 88- and 135-month relationships. [role_bands.py](role_bands.py) starts from the names without using the 55/14 labels to locate an arc.

For a legible first name with ordinal `t` in column `c` form `(t − c × 173.30906) mod 260`. Arithmetic uses units of 0.00001 day. A set fits a width `w` if the complement of its largest circular gap is at most `w`. Equivalently, try every first known point on the arc. Unclear labels are free. For each arc include that first point and choose 54 more from the other available positions. Every accepted set has a unique first known point because the arc is shorter than half the circle. The verifier also counts solutions by pairwise compatibility. We test first-day windows of 23.55, 24.55, 25.55 and 30 days at spacings 173.30906 and 173.31. `raw` leaves four names open, `bridge` restores only columns 18 and 19, and `edited` uses all of Guthe’s edits.

[role_dates.py](role_dates.py) compares fixed local names with the 790 reference under three correlations. The distance to a series uses the closest of the three consecutive days on the 260-day circle. This is a different test from the freely placed window, whose absolute day phase is unspecified.

[role_capacity.py](role_capacity.py) removes the requirement of 55 and varies the location of the whole window. Its separate [report](CAPACITY.md) documents the pairwise limits, shortest arcs, change points, witnesses and counterexamples. [verify_capacity.py](verify_capacity.py) checks the 45 cross-group exclusions, capacities, center sweep and 66,144 fixed schedules. The two groups of nine and five refer to the edited names. If both disputed positions are set aside, the surviving group sizes are eight and four.

## Warning months, costs and alternative rules

[role_models.py](role_models.py) uses the same set of positions for each model in a paired comparison. For a table beginning at `a`, an active position `m` issues `a + m`. A rule determines the next start. The main case lets the old list finish. Replacement ends it at the step and the intermediate control allows 18 more months. Mixed schedules M1–M5 use one 223 step in the indicated slot and four 358 steps. In a long periodic interior under fixed step `s`, retained warnings are exactly residues `(a + m) mod s`. A boundary can break this identity, so the explicit day and date examples keep issuers.

The [station index](results/roles/station_index.csv) is the compact data dictionary for individual gains and costs. Each bit value in the `bit` column selects that row. The least significant bit is 17 and the highest is 381, in order of increasing month. In the [full sweep](results/roles/all_masks.csv), zero means the 55 reference months and 16,383 means all 69. Every addition uses set union. Each warning and event counts once even when multiple lists could issue it. Gains and costs in the index are marginal relative to 55. Adding two individual gains can count a shared event twice.

Hits count target months in the warning set. Misses are target months outside it. Unmatched warnings are warnings without the chosen target. The hit rate divides hits by unique warnings. A comparison of two rates uses integer cross-products. A calendar-based warning need not have aimed at the same local region. Printed group representatives are intentionally incomplete, so their unmatched warnings have no reliable false-alarm interpretation. Recalculated 405 clocks are separate modern controls with a larger choice of positions.

[role_joint.py](role_joint.py) searches histories that can account for multiple events at once. [role_pairs.py](role_pairs.py) tests pair gaps and the alternative mapping of columns to lunations. For a pair, endpoint lags `x,y` and counts of steps determine the gap `358L + 223S + y − x`. A feasible pair may use a different history from another pair. The joint test requires a single history, shared choices of active positions and, when imposed, a common day window. [check_d53.py](check_d53.py) verifies the core 934-month exclusion directly.

## Geographic checks

The [earlier geometry notes](EVIDENCE_METHODS.md) give the JPL DE441 tracks, disk intersections, spline for Earth rotation and Besselian checks. The main local sample takes the union at Chichén Itzá, Uxmal, Tulum and Cozumel at 3° minimum solar center altitude under S5. A 25% threshold refers to the fraction of the apparent solar disk area covered. Percent area and linear eclipse magnitude are different. A later 1501–1900 solar transfer uses NASA geometry.

[role_resolution.py](role_resolution.py) tests all 822 worldwide solar events in 1151–1500 inside 14–21° N, 86–94° W with rotation S5 ±300 s and a geometric horizon. [bessel_bounds.py](bessel_bounds.py) bounds whether a position and time can meet a threshold. The rectangle includes water and the favorable settings can differ by event. The results for positive overlap and 21%, 25% and 50% are 161, 109, 101 and 78. The 21% screen is exploratory.

[role_crosscheck.py](role_crosscheck.py) independently applies the DE441 disk model on an 8 × 5 grid with an additional outward rotation at each end of the longitude range, 56 settings in total. It recovers the same event sets. At the exact NASA witness coordinates and times, 447 of 449 positive checks pass. The two discrepancies are 13 August 1170 and 15 July 1292, with NASA area fractions 0.000008324 and 0.000000094. Both have other positive JPL witnesses. A finite search alone cannot certify absence. [Event bounds](results/roles/sweep_events.csv) · [Sampled points](results/roles/check_grid.csv) · [Exact comparisons](results/roles/check_witnesses.csv)

## The Copán calculation

[prepare_lunar.py](prepare_lunar.py) extracts the NASA catalog. [prepare_copan.py](prepare_copan.py) optionally refreshes positions from JPL using the NASA umbral durations and greatest-eclipse times. These two scripts need a network connection for an empty cache. The distributed tables already contain the required values. The 18 logged batches give geocentric and direct topocentric samples for 784 early and 1,696 later partial or total eclipses. [Early requests](data/roles/copan/requests.csv) · [Later requests](data/roles/copan/late_requests.csv)

1. Sample five times at offsets `−D/2, −D/4, 0, D/4, D/2` where `D` is the published umbral duration in minutes, centered on greatest eclipse. The endpoints approximate contacts. There is no continuous contact solver for the lunar test. Use a geodetic ellipsoid at zero height, longitude positive east and apparent equatorial directions. The Copán point is 14°50′16.8″ N, 89°08′31.2″ W. Subtract the observer vector before taking altitude. For a different adopted ΔT, adjust hour angle by the negative sidereal rotation during the difference from the Horizons time estimate. Using TDB minus UT as the native estimate neglects millisecond-scale TDB–TT variation.
2. [role_copan.py](role_copan.py) verifies native reconstructed altitude against direct JPL altitude. Over all 12,400 Copán samples the largest absolute disagreement is below 0.0001°. The test varies five rotations, three subsets of samples and three horizons. The main test is strictly positive altitude at any sample under NASA rotation. No allowance is made for terrain, refraction, clouds, eclipse contrast or observation by people.
3. [copan_transfer.py](copan_transfer.py) runs local and paired controls, including all 12,085 triples of disjoint 88-month links. [copan_variants.py](copan_variants.py) computes the offset check and 5,455,872 paired choices of origin and addition set over 250 lunar and 83 solar starts. `full_405` indicates if all 405 months of follow-up were available. The 788–793 example lacks that follow-up and is excluded from complete-window denominators.
4. [copan_endpoints.py](copan_endpoints.py) sums the printed gaps and compares with the six- and five-count totals. A modern check groups elapsed months `m` by `6 × round(m × 29.53059 / 173.30906) − m`. It reproduces the five-count label in every printed row. It does not recover all choices of representative. The 88-month double group is left intact. [copan_503.py](copan_503.py) counts alternative layouts by multiplying per-group choice counts, retaining the coefficient for 55 total positions. For the joint test the chosen run must cover all local months in its group and its first member must itself be local. Repeating with the final member checks the convention.
5. [lunar_transfer.py](lunar_transfer.py) reuses the geocentric geometry at four northern sites by changing latitude and apparent sidereal time for longitude. It reports the planned three later periods and two post hoc continuous spans to include censored windows at period boundaries. The full moon following the last listed new moon on 22 December 1900 falls outside the catalog. Its index is excluded from the final lunar denominator. The continuous totals overlap the period totals and must never be added to them.

## Verification and navigation

[verify_roles.py](verify_roles.py) checks the calendar, forecast totals and paths by alternative counting and graph methods. [verify_copan.py](verify_copan.py) rebuilds direct-altitude counts, catalog joins, group sums, all 19,812 fixed origin–target scores at the early transfer, the paired 16,384 choices at May 301, and the continuous later screen. It checks long-period scores by expanding the scheduled lists. Agreement tests the implementation and the saved inputs. It does not turn the two modern computed catalogs into independent historical observations.

Start with [the 14 rows](results/roles/station_index.csv), [55-set alternatives](results/roles/band_alternatives.csv), [solar scores](results/roles/scores.csv), [Copán dates](results/roles/case503_dates.csv) and [later transfer](results/roles/transfer_lunar_shapes.csv). Source data live in `data/`, generated tables in `results/` and viewer sources in `viewer/`. [build_stations.py](build_stations.py) produces the standalone HTML. The PDF briefs summarize selected findings and are excluded from the numerical rebuild. To typeset [the six-page note](Stations-Brief.pdf) on Linux with ReportLab and Liberation fonts available, run `python3 -B viewer/print_stations.py` separately. The [authoring script](viewer/print_stations.py) includes its data references.

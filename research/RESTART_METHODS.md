# Reproduce the restart experiments

[Findings](RESTARTS.md) · [Source audit](RESTART_SOURCES.md) · [Explorer](explore.html) · [Earlier calculation guide](REPRODUCE.md)

## Local run

Use Python 3.10 or later, CPU and the standard library. Run inside the extracted `the-maya-sky` folder. All numerical inputs and results are included. No network request, browser, package installation, server or GPU is required to recompute the science. The optional visual file works when opened directly in a browser. Source links require internet access.

```bash
sha256sum -c restart_inputs.sha256
sha256sum -c restart_protocol.sha256
sha256sum -c order_protocol.sha256
sha256sum -c block_protocol.sha256
python3 -B restarts.py
python3 -B orders.py
python3 -B diagnostics.py
python3 -B block_control.py
python3 -B verify_restarts.py
python3 -B build_viewer.py
```

Run the scripts in order and keep assertions enabled. `-B` avoids bytecode caches. The verifier checks the earlier transfer visibility file, which is included. If starting with empty results, run [pilot.py](pilot.py) and [transfer.py](transfer.py) first. For a full rerun from the supplied data, use `python3 -B reproduce.py`. It also runs the original verification and rebuilds the explorer.

Expected checks include 19,789 consecutive lunations, 3,796 eclipse element sets, 2,176 monthly score rows, 1,728 daily cases, 914 external-program site checks, 128 block scores and a dynamic-programming check of all 53,130 step orders per candidate. The interactive builder checks 1,152 displayed hit counts against the monthly CSV. Program output stays local.

## Input provenance

All files below contain numerical research extracts or references. The [input digests](restart_inputs.sha256) cover new data and reused station, crescent and solar files. The [figure source list](data/restarts/figure_sources.csv) links to images with digests. Original article and supplement by John Justeson and Justin Lowry, [Science Advances 11, eadt9039](https://doi.org/10.1126/sciadv.adt9039), 2025. Numerical transcriptions and transformations are identified below. Use is noncommercial. The manuscript is held by SLUB Dresden.

| Input | Meaning |
|---|---|
| [Stations](data/stations.csv) | Reconstructed Figure 1 columns, conventional page and register, integer day offset, month and classification I or C. The first review documents the restorations. |
| [Figure 2](data/restarts/figure2_columns.csv) and [Figure 9](data/restarts/figure9_histories.csv) | Hand transcriptions retaining printed labels and the order of entries. The panel name is the article's candidate year. Each gap is measured from the preceding column. Month zero is a base. |
| [Solar catalog](data/restarts/eclipses.csv), [new moons](data/restarts/new_moons.csv), [source URLs and SHA-256](data/restarts/sources.csv) | Fred Espenak and Jean Meeus, NASA GSFC [Five Millennium Catalog](https://eclipse.gsfc.nasa.gov/SEcat5/SEcatalog.html), [catalog key](https://eclipse.gsfc.nasa.gov/SEcat5/SEcatkey.html) and [phases](https://eclipse.gsfc.nasa.gov/phase/phases1101.html). The index includes all new moons from 301 through 1900, even without a solar eclipse. |
| [Additional elements](data/restarts/extra_elements.csv), [earlier elements](data/nasa.csv), [transfer elements](data/transfer.csv) | Three disjoint extracts covering every catalog solar eclipse from 301 through 1900. The first fills gaps in the previous two. Source arrays are from [NASA JSEX](https://eclipse.gsfc.nasa.gov/JSEX/JSEX-index.html) with 28 Besselian fields. |
| [JSEX reference](data/restarts/jsex_reference.csv) | The public [JSEX program](https://eclipse.gsfc.nasa.gov/JSEX/program.js) by Chris O'Byrne and Fred Espenak evaluated independently in Node.js. Reference events cover 1151–1900 at NASA ΔT and have positive magnitude and an unrestricted peak above 4°. The 1° margin avoids comparing clipped and unrestricted peaks. |
| [S1](data/restarts/s1_reset.csv), [S2 dates](data/crescents.txt) | The [supplement package](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC13141895/supplementaryFiles) holds two workbooks. S1 source cell numbers accompany the values. S2 first-sheet column E, entries 2–8053, uses floor(JD + 0.5). The dates are simulated first crescents at Monte Albán. |

Optional internet-connected reconstruction uses `python3 -B prepare.py` followed by `python3 -B prepare_restarts.py`. These write a cache under `work/`. Compare the rebuilt inputs to the original manifests. A mismatch requires inspecting the upstream changes. Rebuilding never performs an automatic revision of hand readings.

To regenerate the external-program comparison with Node.js use the following commands. [reference.js](reference.js) checks the upstream JavaScript digest before running it. This is the only optional step using Node.

```bash
mkdir -p work
curl -fsSL https://eclipse.gsfc.nasa.gov/JSEX/program.js -o work/program.js
node reference.js --restarts > work/restarts_reference.csv
diff -u data/restarts/jsex_reference.csv work/restarts_reference.csv
sha256sum -c restart_inputs.sha256
```

## Time and geometry

1. Solar dates label global greatest eclipse in dynamical time. New-moon dates label UT. The join key k follows the NASA lunation index. For new moons, recover it by rounding `(JDN − 2451550.1) / 29.53059` with integer noon dates. Require consecutive k values, exact agreement of catalog and element dates, and agreement of each eclipse with its new moon to within one civil day. Define period membership by the UT new-moon year. Use Julian dates through 4 October 1582 and Gregorian dates from 15 October.
2. [pilot.py](pilot.py) evaluates the Besselian shadow geometry at the four northern test points defined in [the earlier guide](REPRODUCE.md). Peak means maximum geometric magnitude while the Sun's center is above the horizon threshold. Compute area at that instant. The modeled discs use local radii derived from the penumbral and umbral cone sizes. Their relative orientation in the explorer is standardized for legibility. The displayed area uses actual projected center separation and radii.
3. S5 uses the [Morrison et al. supplement, Table S5](https://s3-eu-west-1.amazonaws.com/pstorage-rs-4828782598/26513566/rspa20200776_si_001.pdf#page=35), rows 2–7 at noon on the Julian date. [orders.py](orders.py) extends the pilot's spline below 1000. S5 replaces the JSEX ΔT without fitting a longitude. The later period uses NASA alone. The case study includes S5 ±60, ±120 and ±300 seconds as deterministic perturbations. They are not confidence intervals.
4. The common calculation samples 120 s steps and refines the peak on a local interval. The verification repeats the scan at 30 s, checking event sets, local days and threshold flags. The individual case table uses 15 s. Against JSEX, maximum differences in magnitude, area fraction and elevation were approximately 0.00000248, 0.0004993 and 0.0394°. These programs share eclipse elements. This tests implementation rather than historical accuracy.
5. In the optional linear proxies the test is either area or diameter magnitude ≥ `0.25 + 0.69 × altitude / 90` at a site's own peak. We did not optimize a detection score at other times. The formula is an interpolation between reported endpoints. See [the earlier formula audit](RESEARCH.md). A 0° horizon admits partially hidden disks. Neither threshold represents a measured probability of noticing an eclipse.

## Counting rules

- [restarts.py](restarts.py) emits each individual table's forecasts, going back far enough to include any predecessor crossing the evaluation boundary. For backward tests repeat the five-step cycle into negative time. Each alert belongs to positive month m of the table, up to 405. Retiring a table keeps the reset month and drops larger m. The primary score is the cardinality of the intersection of the warning set with the target set.
- The budget check uses the expectation of uniform thinning without replacement. The main analysis takes the minimum over the eight schedules in the same setting. The supplemental block experiment uses the minimum for a pair. Never compare raw counts across samples without checking their denominators.
- [history_audit.py](history_audit.py) preserves all repeated entries in the transcription, then deduplicates by k for scoring. Figure 2 uses a ±1-day match to global greatest eclipse, with exact dates as a control. Figure 9 starts from each candidate, sums the printed gaps and joins the listed month offsets to the catalog. Headers are retained for audit. The Figure 9 target list is the union of the panels unless `own_panel` is specified.
- The day test propagates an integer anchor at the catalog date plus a common shift of −1, 0 or +1 day. In each step use the selected reset length for the reset station itself. Other stations keep their restored offsets even in a surviving old tail. The mean control rounds total elapsed months times 29.53059 only once. Match the same k and any qualifying site's local mean solar day at peak. Take the union of all days in the ±0, ±1 or ±2 windows. The unit of cost is a distinct warning day for an in-period lunation.
- [orders.py](orders.py) represents warnings as integer bit sets and enumerates the five short positions among 25 steps. The two endpoints are excluded. `agree` requires every active table to have a station for the event. For the 55-station mask the new-table warnings inside an overlap are a subset of the old ones. Agreement and replacement therefore coincide in this test. Ties compare exact matched event sets and fix the final step as an additional cost control.
- [verify_restarts.py](verify_restarts.py) counts monthly schedules by periodic residues. Its independent order calculation advances from one reset to the next using step count, short-step count, previous gap and the set of events missed so far. Multiplicities of identical states combine. Since two steps always exceed 405, at most two tables are active. The verifier also checks directly tabulated examples and reconstructs the 1048 counts from the last three steps.
- [diagnostics.py](diagnostics.py) adds post hoc controls. The equal-duration spacing test constrains the minimum intervening long steps between successive short steps **inside** a 25-step history, without a wrap-around restriction. For minimum d the count is `C(25 − 4d, 5)`. The anchor check uses every global eclipse in 1001–1116, leaving room for at least a full 405-month template before evaluation. It reports absolute gamma bands below 0.5, 0.5 to below 1 and at least 1. All starts share the same later targets.
- [block_control.py](block_control.py) ranks full 405-month blocks by mean distance to a node in integer hundred-thousandths of a day. Ties prefer smaller months. The optional terminal constraint reserves the last station if necessary. The verifier recomputes those rankings in exact decimal arithmetic. The [block plan](BLOCK_CONTROL.md) specifies the assumptions.

## Where to inspect results

All files here are under [results/restarts](results/restarts/). The first columns of most tables identify the test period, target definition, candidate year, station mask and overlap policy. In the forward tables `start` is a candidate year. In the order tables `end` is that candidate year at the end of a backward reconstruction.

| Files | Contents |
|---|---|
| [scores](results/restarts/scores.csv), [pairs](results/restarts/pairs.csv), [decisions](results/restarts/decisions.csv) | Distinct hits, cost, eligible events, missed events, warnings without matches, duplicate issues, paired differences and the prespecified monthly robustness check. M in decisions includes all five phases. |
| [events](results/restarts/events.csv), [by_era](results/restarts/by_era.csv), [world_snapshot](results/restarts/world_snapshot.csv) | Event-level indicators for the main targets, 50-year time slices and the separately defined global snapshot. |
| [phase_offsets](results/restarts/phase_offsets.csv), [phase_months](results/restarts/phase_months.csv), [phase_test](results/restarts/phase_test.csv), [seams](results/restarts/seams.csv) | Complete-cycle coverage, variable dates, numbers of distinct event sets and the old and new tables' behavior in their overlap. Boundary i separates Mi and M(i+1). Missing date or area means no global eclipse or no modeled site, respectively. |
| [daily](results/restarts/daily.csv), [daily_events](results/restarts/daily_events.csv), [lunar_intervals](results/restarts/lunar_intervals.csv) | Day accuracy, signed forecast errors for the two preferred starts with retention and no anchor shift, and lunar duration frequencies. Blank signed errors indicate no warning that month. |
| [local_sky](results/restarts/local_sky.csv), [early_sky](results/restarts/early_sky.csv), [case_sensitivity](results/restarts/case_sensitivity.csv), [case_1048](results/restarts/case_1048.csv) | Geometric events, earlier northern-site countercheck, five selected cases with eight ΔT settings and three horizons, and the last-three-step calculation. Suffix offsets outside 1–405 lie outside a table. |
| [figure2_audit](results/restarts/figure2_audit.csv), [figure9_columns](results/restarts/figure9_columns.csv), [figure9_evidence](results/restarts/figure9_evidence.csv), [source_delta](results/restarts/source_delta.csv), [source_pairs](results/restarts/source_pairs.csv), [reconciliation](results/restarts/reconciliation.csv) | Transcription joins, discrepancy flags, source-specific pair counts and the bounded 145-event subset check. |
| [order_summary](results/restarts/order_summary.csv), [order_histogram](results/restarts/order_histogram.csv), [order_events](results/restarts/order_events.csv), [order_misses](results/restarts/order_misses.csv) | Per-family distribution, histogram by last gap, number of orders capturing each event and dated misses of each periodic phase. |
| [order_equivalence](results/restarts/order_equivalence.csv), [order_examples](results/restarts/order_examples.csv), [order_spacing](results/restarts/order_spacing.csv) | Ties to each periodic sequence, concrete nonperiodic alternatives at equal cost, and minimum-spacing controls. |
| [anchor_control](results/restarts/anchor_control.csv), [anchor_contrasts](results/restarts/anchor_contrasts.csv) | Hit and alert counts per alternative start and paired summaries for all starts, locally qualifying starts and three gamma strata. |
| [block_lists](results/restarts/block_lists.csv), [block_scores](results/restarts/block_scores.csv), [block_pairs](results/restarts/block_pairs.csv), [block_exclusive](results/restarts/block_exclusive.csv) | Regenerated month lists, summary results, full pairs and exact disagreements with fixed 358. Block numbering starts at one. |

## Explorer

[build_viewer.py](build_viewer.py) embeds the results in [explore.html](explore.html). The source files in [viewer](viewer/) are templates. Open the generated HTML. No local server, tracking, remote fonts or runtime requests are required. The first panel and its column trace follow the active settings. The block control and day comparison label their fixed samples. The backward and 1048 sections have independent controls to avoid carrying a date selection into a different experiment. JavaScript checks the active table months against the computed hit indicators.

## Verification record

The study was rebuilt offline on CPU using Python 3.14.11, from an extracted copy with all result CSVs and the generated HTML removed. The 52 result CSVs and the explorer were byte-identical to the delivered files in that environment. The [output manifest](outputs.sha256) allows a local comparison with `sha256sum -c outputs.sha256`. Platform-dependent rounding of floating-point results can affect byte-level comparisons on another computer. The scientific verifier also checks event identities and numerical tolerances.

The [optional browser test](viewer/verify_browser.py) uses an existing Playwright installation and Chrome or Chromium with GPU disabled. Run `python3 -B viewer/verify_browser.py` when available. Set `CHROME_BIN` to a local executable if needed. The test ran offline in Chrome 159 at widths from 320 to 1,390 pixels. It checked 17,072 event-to-table traces, 2,716 displayed disc pairs, 200 order views and 16 final-step cases. The page made no external requests in those tests. Visiting a source link is a separate online action.


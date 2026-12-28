# Reproducing The Maya Sky

For the full project, follow the [current reproduction guide](ROLE_METHODS.md) and run `python3 -B reproduce.py`. The narrower commands below reproduce the original pilot.

## Offline run

Python 3.10+ with the standard library is sufficient. Tested with Python 3.14.11 on CPU. The programs read bundled, public numerical extracts and write CSV files only to `results/`. Run from this directory without the Python optimization flag, since validation uses assertions.

```bash
python3 -B pilot.py
python3 -B transfer.py
python3 -B verify.py
```

The pilot prints the first 16 baseline rows in the order in [summary.csv](results/summary.csv). The full file contains 192 rows. The transfer program prints the number of starts, the last start, the two regular controls' differences and the primary row. Expect 749 starts and a mean difference of −0.245661. The verifier recomputes both analyses in a temporary directory. The main runs may replace previous result CSVs. Keep any manual annotations separately.

## Input ledger

All source material was accessed on 27 December 2026. The [research review](RESEARCH.md) gives the interpretive context. Numerical extracts are supplied for noncommercial research. The [article and its supplement](https://pmc.ncbi.nlm.nih.gov/articles/PMC13141895/) credit John Justeson and Justin Lowry, 2025, under [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). The transformations below are ours. The distribution omits the manuscript scans and full publications.

| File | Source and transformation |
|---|---|
| [stations.csv](data/stations.csv) | Hand-entered restored cumulative days and I/C classifications from [figure 1](https://cdn.ncbi.nlm.nih.gov/pmc/blobs/7df6/13141895/093fe3c643e4/sciadv.adt9039-f1.webp). Lunations use nearest integer days / 29.53059, consistent with the bracketed series. Conventional page and register follow SLUB. I means intended and C contrived in that particular reconstruction. |
| [fig2.txt](data/fig2.txt), [fig9.csv](data/fig9.csv) | Hand-entered dates from 1043 onward in [figure 2](https://cdn.ncbi.nlm.nih.gov/pmc/blobs/7df6/13141895/362d069952d5/sciadv.adt9039-f2.webp) and final month columns of each panel of [figure 9](https://cdn.ncbi.nlm.nih.gov/pmc/blobs/7df6/13141895/9899c6545786/sciadv.adt9039-f9.webp). Panel one is keyed to the 1043 start described in the article text. No silent additions to figure 2. |
| [crescents.txt](data/crescents.txt), [s1.csv](data/s1.csv) | [Europe PMC supplementary package](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC13141895/supplementaryFiles), inner ZIP ending in tables_s1_and_s2.zip. S2 sheet 1 E2:E8053 converted with floor(JD+0.5). S1 sheet 1 E811:G812 gives durations and reference fractions. |
| [nasa.csv](data/nasa.csv), [transfer.csv](data/transfer.csv) | Fred Espenak and Jean Meeus, NASA/TP-2006-214141, [Five Millennium Canon](https://eclipse.gsfc.nasa.gov/SEcat5/SEcatalog.html). The [JSEX](https://eclipse.gsfc.nasa.gov/JSEX/JSEX-index.html) arrays [1001](https://eclipse.gsfc.nasa.gov/JSEX/SE1001.js), [1101](https://eclipse.gsfc.nasa.gov/JSEX/SE1101.js), [1201](https://eclipse.gsfc.nasa.gov/JSEX/SE1201.js), [1301](https://eclipse.gsfc.nasa.gov/JSEX/SE1301.js) and [1401](https://eclipse.gsfc.nasa.gov/JSEX/SE1401.js) provide the 28 elements per eclipse. Joined by Julian date to each century's catalog for lunation k and, in the later sample, signed gamma. |
| [jsex_reference.csv](data/jsex_reference.csv) | 131 above-horizon reference cases from Chris O'Byrne and Fred Espenak's [NASA JavaScript Solar Eclipse Explorer](https://eclipse.gsfc.nasa.gov/JSEX/program.js). The sample uses all four sites for pilot events with positive magnitude and peak altitude above 1°. |
| ΔT coefficients in [pilot.py](pilot.py) | [Morrison et al. supplement, table S5](https://s3-eu-west-1.amazonaws.com/pstorage-rs-4828782598/26513566/rspa20200776_si_001.pdf#page=35), rows 4–7. Evaluate at noon on the Julian catalog date, using Julian leap years. |

## Optional extraction from upstream sources

`python3 -B prepare.py` uses the network on an empty cache, keeps raw downloads in `work/` and rebuilds the two NASA inputs, S1 extract and crescent days. It reads the arrays as numbers without executing external code. It checks the five JavaScript files and both workbooks against SHA-256 digests. Catalog HTML can change, so compare the output against `inputs.sha256`. Manual transcriptions and the reference sample remain separate. To recreate that sample with Node.js and curl, the optional script checks the upstream script's digest before evaluation.

```bash
mkdir -p work
curl -fsSL https://eclipse.gsfc.nasa.gov/JSEX/program.js -o work/program.js
node reference.js > work/reference.csv
diff -u data/jsex_reference.csv work/reference.csv
sha256sum -c inputs.sha256
sha256sum -c protocol.sha256
```

## Computation

The four approximate test points in degrees are Chichén Itzá (20.68, −88.57), Uxmal (20.36, −89.77), Tulum (20.21, −87.43) and Cozumel (20.50, −86.95). Longitude is positive east. These are reproducible representative points, not surveyed observation platforms.

For each eclipse the model evaluates polynomial shadow coordinates, declination, hour angle and cone radii on the Besselian fundamental plane. It projects a sea-level ellipsoidal observer onto that plane. The hour angle includes east longitude and subtracts ΔT/13713.44 in radians. For local cone radii a and b and center separation d, the partial magnitude is (a−d)/(a+b). The central convention reports the Moon/Sun diameter ratio. The overlap calculation uses radii (a+b)/2 and (a−b)/2. It returns the covered fraction of the solar disk.

Search the published validity interval every 120 seconds and refine the peak in the neighboring interval under each altitude constraint. The linear criteria are applied at that peak, without searching for a more favorable threshold at a different time. The geometry does not model the horizon obscuring part of the disk. No eclipse is inferred from an empty row. To distinguish a worldwide eclipse below the chosen horizon from no worldwide eclipse, join on k to the full input catalog.

For a start at index k₀, test 1 ≤ k−k₀ ≤ 405. A regional target is the union over sites under one rule. For the relative day check, use the catalog anchor's integer day plus the restored cumulative day and a common offset. Compare to the local mean solar day of peak, using midnight and east longitude. A match at any qualifying site counts once. This day check is separate from the main lunation score.

## Output map

| Results | Meaning |
|---|---|
| [summary](results/summary.csv), [detail](results/detail.csv) | Four starts × four ΔT scenarios × three horizons × four rules. Local plus network-only equals network. Unmatched refers to alerts, missed to visible events. I and C count matching alerts of each class. Detail covers baseline NASA ΔT and a flat horizon. |
| [visibility](results/visibility.csv), [calendar](results/calendar.csv) | Positive geometric cases, peak quantities and rule flags. ΔT scenario 0 means the catalog value, ±60 are second offsets, S5 replaces the curve. Calendar covers offsets −2…+2 and tolerances 0…2 days under baseline geometry and each filter. |
| [models](results/models.csv), [schedule control](results/schedule_control.csv), [label control](results/label_control.csv) | World event dates on the union of schedules. Interior matches under rotations of gaps or labels. The latter two controls exclude the final month and the anchor. |
| [supplement](results/supplement.csv), [figure cross-check](results/figure_crosscheck.csv), [figure 2](results/figure2.csv) | S1/S2 comparison, source reconciliation and baseline modeled versus listed dates. Empty figure dates mean absent from the transcribed list. Empty sites mean no qualifying network point. |
| [transfer summary](results/transfer_summary.csv), [anchors](results/transfer_anchors.csv), [visibility](results/transfer_visibility.csv) | See [the frozen protocol](PROTOCOL.md). Each event–anchor pair counts once per network. Gamma strata use inclusive lower bounds and exclusive upper bounds. Shifted longitudes are hypothetical controls. |
| [disagreements](results/transfer_disagreements.csv), [blocks](results/transfer_blocks.csv), [rotations](results/transfer_rotations.csv) | Every exclusive primary capture, block deletion results with a fixed 749-start denominator, and all gap rotation scores. Rotation zero is the reconstructed sequence. |

## Validation limits

The finer scans use 15 seconds for the pilot and 30 seconds for transfer. Tests require stable event sets, rule flags, local day assignments and all summary CSVs. The 131 Explorer comparisons tolerate 0.00001 in magnitude, 0.00051 in area and 0.04° in altitude. The maximum differences observed were about 0.0000022, 0.000483 and 0.0391°. The programs use slightly different peak definitions. Agreement checks the implementation against the same underlying canon. It cannot independently validate medieval Earth rotation, the original human visibility threshold or any historical interpretation.

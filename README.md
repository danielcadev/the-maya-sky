# The Maya Sky

**[Explore The Maya Sky in your browser](https://danielcadev.github.io/the-maya-sky/)**

Explore the [month wheel](https://danielcadev.github.io/the-maya-sky/#months), compare [127 eclipses](https://danielcadev.github.io/the-maya-sky/#warnings) or [move one calendar date](https://danielcadev.github.io/the-maya-sky/#groups). Select a page number in the calendar experiment to see the original dots and bars. No installation or download is needed.

**Can solar eclipses tell us how Maya calendar specialists reused the Dresden Codex eclipse table?** Several schedules predict the same eclipses. The calendar totals impose a tighter constraint on how the months can be grouped.

Independent, noncommercial research by Daniel Castrillón. [Download the complete study](https://github.com/danielcadev/the-maya-sky/archive/refs/heads/main.zip) · [Research index](research/README.md) · [Reproduction guide](research/RESTART_METHODS.md)

## What we tested

John Justeson and Justin Lowry propose overlapping uses of a 405-month table in [*The design and reconstructible history of the Mayan eclipse table of the Dresden Codex*](https://doi.org/10.1126/sciadv.adt9039), *Science Advances* 11 (2025). Their [2026 erratum](https://doi.org/10.1126/sciadv.aem8465) concerns Figure 7. We use their Figure 1 reconstruction and distinguish its 55 proposed warning stations from the full set of 69.

The [Dresden manuscript](https://digital.slub-dresden.de/id280742827/54) supplies numbers and signs. The station classification and restart rules are modern interpretations. The results below are our tests. A **warning** is a distinct lunar month flagged by a model. A **hit** means a target eclipse fell in that month. Neither establishes that anyone issued a warning or saw an eclipse.

## Three findings

### 1. Only 8 of 1,655 months distinguish the five restart orders

Four intervals of 358 lunar months and one of 223 span **1,655 months**. Moving the short interval gives five possible orders. With 55 stations and overlapping tables kept active, each order flags 227 months. All five share 223 warning months and their union contains 231. That leaves **231 − 223 = 8** months where the orders disagree. The other 1,647 positions provide no information about the order.

The regional eclipse sample for 1151–1500 yields only **three distinct sets of hits** from the 1083 start and **one** from 1116. These month-level matches cannot identify a unique order. Using all 69 stations changes the count of variable positions to 40.

[Derivation](research/RESTARTS.md#3-only-eight-months-carry-phase-information) · [Month positions](research/results/restarts/phase_offsets.csv) · [Distinct hit sets](research/results/restarts/phase_test.csv)

### 2. Recalculating each 405-month block matches 358 with five fewer warnings

The primary test includes **127** geometrically possible solar eclipses in 1151–1500 at one or more of Chichén Itzá, Uxmal, Tulum and Cozumel. It uses the S5 Earth rotation model, a 3° solar-center horizon and any positive overlap. The entries below show **hits / distinct warning months**.

| Starting year | Repeat the same 405-month list | Restart after 358 months | Recalculate every 405 months |
| --- | ---: | ---: | ---: |
| 1083 | 80 / 588 | 123 / 593 | **123 / 588** |
| 1116 | 80 / 588 | 122 / 594 | **122 / 589** |

At each start, the recalculated control captures **exactly the same eclipses** as the 358 rule with **five fewer warning months** over the entire test period. The warning lists themselves differ.

This exploratory control ranks months by distance to a lunar node, keeps 55 per block and requires the final month. It uses a mean month of 29.53059 days and a nodal spacing of 173.31000 days. At the paper’s 173.30906 days the tie breaks by one eclipse in opposite directions at the two starts. The tie also fails in 1501–1900. The control tests the cost of repeating an unchanged list. Historical use of recalculation remains unproven.

[Control design](research/BLOCK_CONTROL.md) · [Scores](research/results/restarts/block_scores.csv) · [Event-by-event comparison counts](research/results/restarts/block_pairs.csv)

### 3. Three exact boundaries force 38 groups and exclude 39

This separate test concerns a proposed 223-month calendar grouping at Copán. Assume that five-month groups last 148 days, six-month groups last 177 or 178 days, and months **94, 211 and 223** end groups. Two readings of the same manuscript give the following elapsed days for each segment.

| Months | Upper totals, differenced | Reconstructed totals, differenced | Only possible group count |
| --- | ---: | ---: | ---: |
| 0–94 | 2,776 | 2,776 | 16 |
| 94–211 | 3,454 | 3,455 | 20 |
| 211–223 | 355 | 355 | 2 |

The first segment would need at least 2,777 days for 17 groups. The middle would need at least 3,456 for 21. Three groups cannot fit in the last 12 months. Both readings therefore force **16 + 20 + 2 = 38**. This proof uses **neither the lunar age on Stela N nor the day at station 65**.

The exclusion is exact under those assumptions. Moving the reconstructed boundary at month 211 from day 6,231 to 6,232 allows 39 groups in this test. The arithmetic cannot establish which calendar people used. Earlier work by Gaida and Tear already proposed a related grouping. We make no claim of priority.

[Proof and counterexample](research/STELA_N.md#can-39-be-excluded-without-choosing-n) · [Upper totals](research/data/evidence/guthe_1921.csv) · [Reconstruction](research/data/stations.csv) · [Prior work](research/PRIORITY.md)

## Check the results offline

Download and extract the ZIP, or clone this repository. From its top directory, use Python 3.10 or later and GNU `sha256sum`. The numerical tests use the standard library and run on the CPU.

```bash
sha256sum --quiet -c SHA256SUMS
cd research
for manifest in *.sha256; do sha256sum --quiet -c "$manifest" || exit 1; done
python3 -B verify_restarts.py
python3 -B check_stela_n.py
python3 -B check_priority.py
```

For a complete numerical rebuild, stay in `research/` and run the following commands. They regenerate the result tables and four offline viewers from the included inputs.

```bash
python3 -B reproduce.py
sha256sum --quiet -c outputs.sha256
```

Open `research/explore.html` locally for the restart experiments and station 65. The other viewers are `evidence.html`, `stations.html` and `five.html` in the same folder. Optional browser tests in `research/viewer/` use Playwright and Chrome.

## Sources and preservation

The [source notes](research/REPRODUCE.md) and [restart audit](research/RESTART_SOURCES.md) identify the numerical extracts, transformations and rights information. The original paper and supplement are credited to Justeson and Lowry under [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). The website uses eight unmodified scans from [SLUB Dresden, Mscr.Dresd.R.310](https://katalog.slub-dresden.de/id/0-1646762169), identified with the Public Domain Mark. The [IIIF manifest](https://iiif.slub-dresden.de/iiif/2/280742827/manifest.json) numbers the scans 54–61, corresponding to conventional pages 51–58. The opening spread displays details of three pages. The viewer draws the highlights separately over the scans.

The website reads the study’s existing CSV files directly. To preview it locally, run `python3 -m http.server 8000 --bind 127.0.0.1` from the repository root and open the address printed in the terminal. There is no build step. Local fonts are [Newsreader](site/newsreader-OFL.txt) and [DM Sans](site/dmsans-OFL.txt).

The `research/` directory preserves the study, all 12 `verify*.py` files and all 64 original SHA-256 manifests byte for byte. Run the original guides from that directory. [English search notes](SEARCH.md) explain the source-language titles and verbatim search terms retained as evidence. [SHA256SUMS](SHA256SUMS) covers every distributed file except itself.

# The Maya Sky

**[Explore The Maya Sky in your browser](https://danielcadev.github.io/the-maya-sky/)**

What can the dates in the Dresden Codex tell us about the sky? Compare [Venus corrections](https://danielcadev.github.io/the-maya-sky/#venus), [move the Mars table](https://danielcadev.github.io/the-maya-sky/#mars) or inspect the [original eclipse pages](https://danielcadev.github.io/the-maya-sky/#groups). The experiments run in your browser.

Independent, noncommercial research by Daniel Castrillón. [Download the complete study](https://github.com/danielcadev/the-maya-sky/archive/refs/heads/main.zip) · [Research index](research/README.md) · [Reproduction guide](research/RESTART_METHODS.md)

## Four tables, five tests

The eclipse table has two rows below because a warning month can be tested against both solar and lunar events. The last column reports our computational checks. The underlying historical interpretations come from the cited studies.

| Table and experiment | Earlier work | What this audit measures |
| --- | --- | --- |
| [Eclipses · Sun](https://danielcadev.github.io/the-maya-sky/#months), D51–58 | [Justeson & Lowry (2025)](https://doi.org/10.1126/sciadv.adt9039) reconstructed overlapping schedules. | Only **8/1,655** months distinguish five orders. A recalculated 405-month control matches the 358-month hits with **five fewer warnings**. Exact boundaries at Copán force **38 groups** under the stated assumptions. |
| [Eclipses · Moon](https://danielcadev.github.io/the-maya-sky/#moon), D51–58 | [Bricker & Bricker (1983)](https://doi.org/10.1086/202931) studied eclipse warnings. [Iwaniszewski (2023)](https://doi.org/10.5377/ce.v14i2.17083) examined lunar intervals. | **117/470** solar misses have a possible local lunar eclipse. Holding worldwide opportunities fixed gives **112 expected** (p = 0.196). **9/14** extra stations match at least once. The added months give **58 vs 59.69** expected. |
| [Venus](https://danielcadev.github.io/the-maya-sky/#venus), D24, D46–50 | Teeple described the corrections. Cauty (1998) gave the general rule for preserving 1 Ahau and calculated both errors. | Among **147 combinations** (**146 distinct durations**), **61 × 584 − 4** ranks **#1** and **57 × 584 − 8** ranks **#2**. The order holds for the mean cycle and modeled dawns at both horizons. Starting from D24, uncorrected 584-day cycles give the smallest error in all four tests. |
| [Mars](https://danielcadev.github.io/the-maya-sky/#mars), D43b–45b | [Bricker, Aveni & Bricker (2001)](https://doi.org/10.1073/pnas.98.4.2107) linked the +78 entry to retrograde motion. | In **162/163** later 780-day runs Mars appears to move backward at +78. For internal marks **71/78** alternative placements, including the original, tie or beat its timing. |
| [Seasons](https://danielcadev.github.io/the-maya-sky/#seasons), D61–69 | [Bricker & Bricker (1988)](https://articles.adsabs.harvard.edu/pdf/1988JHAS...19....1B) and [Bricker & Aveni (2014)](https://www.mesoweb.com/pari/publications/journal/1501/Bricker-Aveni.pdf#page=3) proposed dates and seasonal windows. | Both the reading and equal quarters go from **6/20 to 0/20**. Zeniths give **5/20** vs **5.38 expected**. Resets give **2/100** vs **0/100** continued. **61/182** rotations match or exceed the gain. |

### Venus and 1 Ahau

**Earlier work.** John E. Teeple described the corrections in [1926](https://www.jstor.org/stable/661554) and [1930, pp. 94–98](https://www.mesoweb.com/publications/CAA/CAA02.pdf#page=69). Floyd G. Lounsbury studied their arithmetic and dating ([1978](https://www.encyclopedia.com/science/dictionaries-thesauruses-pictures-and-press-releases/maya-numeration-computation-and-calendrical-astronomy), [1983](https://as.amphilsoc.org/repositories/2/top_containers/30899)). [André Cauty (1998), *Amerindia* 23, pp. 16–17](https://amerindia.cnrs.fr/wp-content/uploads/2021/02/Lire-et-faire-parler-un-texte-Par-qui-et-comment-les-pages-24-a%CC%80-29-du-Codex-de-Dresde-peuvent-elles-e%CC%82tre-traduites-Andre%CC%81-CAUTY.pdf#page=16) derived the rule `584n + c ≡ 0 (mod 260)` and calculated the errors against a 583.92-day mean cycle, **0.88 days late** for 61 cycles and **3.44 days early** for 57. [Bricker & Bricker (2007)](https://www.ictal.org/public/downloads-old/2013-2017/meso-urton.pdf#page=135) compared predictions with modeled morning appearances. As [Gerardo Aldana (2016)](https://escholarship.org/uc/item/6cr1s6jd) explains, the 61-cycle interval is inferred by subtracting two numbers on page 24.

**Why 147 combinations give 146 distinct durations.** We pair a cycle count `n` (1–65) with a whole-day adjustment `c` (−292 to +292). A multiple of 260 days returns to 1 Ahau if it starts there. The 147 qualifying pairs include 65 cycles with no adjustment. Two pairs give the same duration, `32 × 584 + 292 = 33 × 584 − 292 = 18,980 days`. They stay separate because they predict different numbers of Venus cycles.

**Our audit.** We rank each pair by how far its duration falls from `583.92 × n` days. We then compare all pairs from the same 61 starting dawns at Chichén Itzá, modeled with [NASA/JPL Horizons DE441](https://ssd.jpl.nasa.gov/horizons/manual.html) for 0° and 3° horizons. We test the proposed starting date separately. None of the modeled starts fell on 1 Ahau, and extending the search to 125 cycles changes the ranking. The results cannot establish which rule Maya observers used.

[Phase 2 report](phase2/PHASE2_DRESDEN_TABLES.md) · [Phase 2 verifier](phase2/verify_phase2.py) · [Phase 3 report](phase3/PHASE3_SEASONAL_TABLE.md) · [Phase 3 verifier](phase3/verify_phase3.py)

## Reproduce the new comparisons

From the repository root, run Python 3.10 or later with internet access for the public Horizons queries. Phase 2 also needs NumPy. The verifiers use the CPU and leave the original study unchanged.

```bash
python3 -B phase2/verify_phase2.py
python3 -B phase3/verify_phase3.py
```

## What we tested

Explore the [month wheel](https://danielcadev.github.io/the-maya-sky/#months), compare [127 eclipses](https://danielcadev.github.io/the-maya-sky/#warnings) or [move one calendar date](https://danielcadev.github.io/the-maya-sky/#groups). Select a page number in the calendar experiment to see the original dots and bars.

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

Download and extract the ZIP, or clone this repository. From its top directory, use Python 3.10 or later and GNU `sha256sum`. The original eclipse tests below use the standard library and run on the CPU.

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

## Licenses

Daniel Castrillón licenses the original **source code** under the [MIT License](LICENSE) and the original **documentation, reports, figures and research results** under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). For pages that combine both, MIT covers the code and CC BY 4.0 covers the original content.

Third-party material retains its own terms. See the source credits below for the article, input data, manuscript scans and fonts.

## Sources and preservation

The [source notes](research/REPRODUCE.md) and [restart audit](research/RESTART_SOURCES.md) identify the numerical extracts, transformations and rights information.

**Source credit.** John Justeson and Justin Lowry, [*The design and reconstructible history of the Mayan eclipse table of the Dresden Codex*](https://doi.org/10.1126/sciadv.adt9039), *Science Advances* 11 (2025), eadt9039. The [article](https://pmc.ncbi.nlm.nih.gov/articles/PMC13141895/) states [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). This supersedes the article license label in the archived `research/REPRODUCE.md`. That file documents the numerical extracts and transformations, including those from supplementary Tables S1 and S2. The [2026 correction](https://doi.org/10.1126/sciadv.aem8465) concerns Figure 7. Each source retains its own terms.

**Manuscript.** The website uses eight unmodified scans from [SLUB Dresden, Mscr.Dresd.R.310](https://katalog.slub-dresden.de/id/0-1646762169), identified with the Public Domain Mark. The [IIIF manifest](https://iiif.slub-dresden.de/iiif/2/280742827/manifest.json) numbers the scans 54–61, corresponding to conventional pages 51–58. The opening spread displays details of three pages. The viewer draws the highlights separately over the scans.

The original eclipse viewer reads the study’s CSV files directly. [The other views](site/tables.js) enumerate the Venus intervals in the browser and use compact numerical results from the Python scripts. The Venus arrays store dawn dates relative to the 584-day schedule. The Mars array stores the error sums for the 78 shifts. To preview the site locally, run `python3 -m http.server 8000 --bind 127.0.0.1` from the repository root. There is no build step. Local fonts are [Newsreader](site/newsreader-OFL.txt) and [DM Sans](site/dmsans-OFL.txt).

The `research/` directory preserves the study, all 12 `verify*.py` files and all 64 original SHA-256 manifests byte for byte. Run the original guides from that directory. [English search notes](SEARCH.md) explain the source-language titles and verbatim search terms retained as evidence. [SHA256SUMS](SHA256SUMS) covers every distributed file except itself.

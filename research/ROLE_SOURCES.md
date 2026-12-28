# Evidence for the roles of the fourteen stations

*Source audit · The Maya Sky · 27 December 2026*

[Findings](ROLES.md) · [Calculation notes](ROLE_METHODS.md) · [Full earlier review](RESEARCH.md) · [Restart literature](RESTART_SOURCES.md) · [Supplement and historical evidence](EVIDENCE_SOURCES.md)

## What would count as independent evidence?

A dated advance instruction tied to a particular position would constrain its use directly. A separate inscription can constrain a calendar or the date of an event. A second reading of the same manuscript can check a transcription. A different modern calculation can test arithmetic and geometry. Only the first kind would identify a warning on its own. The sources below vary in precisely this respect.

## Primary artifact and older transcriptions

**Dresden, SLUB, Mscr.Dresd.R.310.** [Catalog](https://katalog.slub-dresden.de/id/0-1646762169) · [Digitization](https://digital.slub-dresden.de/id280742827) · [German institutional guide](https://www.slub-dresden.de/entdecken/handschriften/maya-handschrift-codex-dresdensis/inhalt) · [Mexican INAH guide](https://www.codicededresde.inah.gob.mx/bienvenida/). These identify the object and its conventional astronomical interpretation. A catalog description cannot assign individual warnings.

Read the numbered series across D53a–58a, then D51b–58b. D51a and D52a are introductory material. The physical page number and the digitization index differ by three in these pages. The [Förstemann facsimile hosted by FAMSI](https://www.famsi.org/mayawriting/codices/pdf/5_dresden_fors_schele_pp46-59.pdf#page=6) gives a second way to inspect the same surviving object, with losses and marks that can differ from the modern scan. Neither reproduction adds an independent ancient witness.

| Page | Image | PDF page | Connecting months and nearby checks |
|---|---|---:|---|
| D51 | [54](https://digital.slub-dresden.de/id280742827/54) | 6 | Lower row, 200 and 206 inside the run |
| D52 | [55](https://digital.slub-dresden.de/id280742827/55) | 7 | No connector. Picture 5 and column 38, month 223 |
| D53 | [56](https://digital.slub-dresden.de/id280742827/56) | 8 | 17 and 23 straddle picture 1. In the lower row, 241 immediately precedes 246, which precedes picture 6 |
| D54 | [57](https://digital.slub-dresden.de/id280742827/57) | 9 | 65 and 71 above. 287 and 293 straddle picture 7 below |
| D55 | [58](https://digital.slub-dresden.de/id280742827/58) | 10 | Column 18, month 106, has an incomplete day. Below, 335 precedes 340 |
| D56 | [59](https://digital.slub-dresden.de/id280742827/59) | 11 | Column 19, month 111, at the left edge. Month 117 follows picture 3. Month 358 is in the lower row |
| D57 | [60](https://digital.slub-dresden.de/id280742827/60) | 12 | 152 above, 376 and 381 below. Note the lower step at 152 |
| D58 | [61](https://digital.slub-dresden.de/id280742827/61) | 13 | 158 after picture 4, with damaged upper digits. Final month 405 before picture 10 below |

[Fourteen numerical readings](data/roles/registers.csv) · [Picture boundaries](data/roles/pictures.csv) · [All 69 comparisons](results/roles/register.csv) · [Earlier targeted checks](data/evidence/register_checks.csv)

**Carl E. Guthe, 1921.** [Tables I and II and the discussion on pp. 7–9](https://www.gutenberg.org/files/42346/42346-h/42346-h.htm#table_2) distinguish reported and amended numbers. The [machine-readable transcription](data/evidence/guthe_1921.csv) preserves uncertain signs, uncertain coefficients and edits. The first day from his unedited column is the input to the main name-only audit. The two following dates in our register are inferences by succession. Guthe also describes exceptions on later lines. The project does not treat those lines as three separately verified readings.

- Column 4 reads 674, plausibly missing one bar. Column 12 reads 2,016, eighty days short of 2,096. Column 26 has a step of 177 where the adjacent totals imply 148. The top of column 27 remains uncertain. A damaged lower group in column 50 reads 157 in Guthe where differences indicate 177.
- At column 11 the first name 6 Cib is 130 days from the proposed 6 Cimi. Both 11 Muluc + 177 and 1 Akbal − 177 support the edit. The change extends to all three days. The literal middle day is 7 Caban, whereas 7 Manik requires the correction. Guthe also reports the anomalous 11 Kan in the last row at month 287. See [pp. 8–9](https://www.gutenberg.org/files/42346/42346-h/42346-h.htm#Page_8) and the [explicit three-day comparison](CAPACITY.md). This calendar repair and the eclipse match in 1048 must be assessed separately.
- At columns 18 and 19 only the sign and coefficient respectively are missing in the input. The two outside labels and three lower intervals give a local repair. The [short verifier](check_d53.py) works from the raw fields and does not import our station scoring code.
- Earlier evaluation of Schram’s eclipse periods in Guthe’s Table V already compares numerical progressions. A solar reading cannot be established just by fitting period lengths.

## Prior models and the closest overlap

| Source and access | What already exists | Boundary of this extension |
|---|---|---|
| [Lounsbury, 1978, Tables 2–3](https://www.encyclopedia.com/science/dictionaries-thesauruses-pictures-and-press-releases/maya-numeration-computation-and-calendrical-astronomy) | Experimental construction from conjunctions and nodal passages. | The unknown calendar phase here is free. There is no new claim about the idea of a nodal window. |
| [Bricker and Bricker, 1983](https://doi.org/10.1086/202931) and [Iwaniszewski’s account of later correction procedures](https://estudioslatinoamericanos.pl/index.php/estudios/article/download/373/288) | Solar warnings and procedures for reuse or correction precede the latest models. | Our fixed 405 comparison cannot reject every possible correction procedure. |
| [Thurston, 1996, pp. 34–35, sections C8–10](https://www.dioi.org/j602.pdf#page=3) | Three rows of 23, day-name clustering in the 260-day cycle and the 173.31-day approximation. | We use each first named day separately, scan every possible center and check the effect of rounding. The clustering argument has a clear precedent. |
| [Justeson, 2017](https://doi.org/10.1017/S0956536117000177) and [2018 corrigendum](https://doi.org/10.1017/S0956536118000081) | Cyclic organization, 88-month families and a proposed placement. The correction to Table 3 is distinct from the 2026 correction. | The 55/14 interpretation is a hypothesis under test. The six corrected entries were checked in the [earlier audit](RESEARCH.md). |
| [Iwaniszewski, 2023, Tables 2–3, pp. 116–118](https://camjol.info/index.php/CE/article/download/17083/20356#page=6) | Three 135-month periods and a lunar account of the picture groups. Two groups of 10–6–7 and one of 9–7–7 columns describe the layout. | Equal status within complete triples and the selected lengths of runs are additional assumptions. They are not written instructions. |
| [Iwaniszewski, 2024, Table 2, p. 248](https://revistas.unlp.edu.ar/cosmovisiones/article/download/14977/16746/77734#page=8) and [2025, Table 1, p. 86](https://revistas.unlp.edu.ar/cosmovisiones/article/download/16911/19149/90812#page=6) | The earlier table explicitly pairs 679 and 3,278 days. The later paper pairs columns and investigates eclipse intervals in a lunar model. It credits Justeson’s 2017 work. The earlier literature also cites R. K. Smither (1986), *Archaeoastronomy* 9, 99–113. That item was traced through citations only. | A separately proposed lunar application helps identify structure. Its premise and the underlying codex are shared with solar models. |
| [Marín and Lemus, 2017, USAC report](https://digi.usac.edu.gt/bvirtual/informes/cultura/INF-2017-32.pdf) and [2019 article](https://revistas.usac.edu.gt/index.php/cytes/article/view/616) | Catalog matches for different bases, solar and lunar events, local visibility and pictures. | The full comparison here counts unique warnings after overlap and quantifies which positions can never be separated by an eclipse in the test window. |
| [Justeson and Lowry, 2025](https://doi.org/10.1126/sciadv.adt9039), especially [Figures 1, 5, 7, 8 and 9](https://pmc.ncbi.nlm.nih.gov/articles/PMC13141895/) | Distinguishes 55 intended positions and 14 connectors. Specifies changed roles after repetition, 223 and 358 as restarts and the 1,655-month mixture. | The exact overlapping role pairs, competing 55-sets inferred from day labels and performance over all shared additions are separate tests. The two sets of proposed successor promotions are already described in the article. |

### Reconstructing the links

The 2025 Spanish table has date-like entries in its first column of pairs. For instance, the row printed as `19-abr` corresponds to 4–19. Read the paired days, the 1–16 and 2–17 pattern, and the explicit 679 → 3,278 in the earlier study together. The named days are the **middle** row, 2 Manik → 1 Cimi. This differs by one day from a transcription starting on the upper day. We preserve [the family inputs](data/roles/iw_linear.csv). The final 8,829 → 11,428 link is present in the 2025 column table. The corresponding visible sequence in the 2024 table ends at 8,829.

With month zero permitted, there are 45 forward links at exactly 88 months using 60 listed positions and the base. Seventeen span 2,598 days, 27 span 2,599 and one spans 2,600. The three connector pairs are 23–111, 158–246 and 293–381. Eight other connectors and the reference month 376 lack a linear partner. [Column crosswalk](results/roles/parallel_tables.csv)

On a repeating 405-month circle, the maximal 88-step chains have lengths 21, 18, 18, 2, 2 and eight singletons. The long one starts 376, 59 and ends 340, 23, 111. The three disjoint windows of sizes 19, 18 and 18 can be chosen in exactly three ways. The published prose lists 18, 17 and 17 values under larger counts. Requiring those 52 leaves two ways, the reference assignment or 23 in place of 376. A third option drops 376 and 59 for 23 and 111. The full membership comes directly from Figure 1. [Chains](results/roles/chains.csv) · [All solutions](results/roles/completions.csv) · [Perturbed columns](results/roles/family_summary.csv)

Each choice has the same internal 502-day count. Requiring uniform status for the 22 complete 135-month triples favors the reference **among these three**. Under regular group shape plus the exact 17-month pattern and intact triples, without fixing 88-step chains, four choices survive instead. [Constraints](results/roles/group_control.csv) · [Examples](results/roles/chain_tests.csv)

### A published statistical contrast

The 2025 article compares 13 internal 502-day pairs and zero 503-day pairs with nine and five elsewhere. It gives χ² = 12.9486 and probability 0.00017. Treating the four stated counts as an ordinary 2 × 2 table yields Pearson χ² = 5.69805 with one degree of freedom, tail 0.01698. The two-sided Fisher value is 0.04074. Even 12.9486 with one degree of freedom has a chi-square tail of about 0.000320. The reported test could involve another sampling model. The stated counts alone did not reproduce it.

Pairs share positions, the labels are model-dependent and the table is structured. None of these ordinary probabilities is a calibrated historical test. The [exact shape control](results/roles/group_distribution.csv) finds 784 of 6,960 layouts matching the internal 13 and zero, including all three 88-chain completions. It illustrates how much the choice of comparison set matters. [Diagnostic arithmetic](results/roles/pair_statistics.csv) · [Unedited register sensitivity](results/roles/pairs17_counts.csv)

## What changes on repetition?

The [2025 article](https://pmc.ncbi.nlm.nih.gov/articles/PMC13141895/) and the [16 October 2026 erratum](https://pmc.ncbi.nlm.nih.gov/articles/PMC13674494/) were read together. The erratum restores signed integer entries lost in production in the fourth columns of [Figure 7](https://cdn.ncbi.nlm.nih.gov/pmc/blobs/7df6/13141895/a920a999428d/sciadv.adt9039-f7.webp). The authors report that their conclusions stand. This correction is distinct from changes proposed by modern readers to damaged codex numerals. The numerical differences below are findings of this replication. They are outside the scope of the erratum.

For column `c` with calendar value `d`, repeated `b` times with block length `D`, compute the signed residual `d + bD − (c + 69b) × 173.30906`. The test includes a position when the absolute residual is at most 11.775 days. At 11,960 days, each repetition adds 1.67486 days to the residual. Month 23 goes from −14.23624 through −12.56138 to −10.88652. This is why it enters on the second repetition under that convention.

| Clock | Connecting positions inside after one repetition | After two |
|---|---|---|
| Corrected Figure 7, 11,960 days | 158, 293, 381 | 23, 111, 158, 246, 293, 381 |
| Single extra day at 7,797 | 158, 293, 381 | 23, 111, 158, 246, 293, 381 |
| Figure 1 repeated at 11,959 days | None | None |
| 29.53059 days per lunation | 293 | 23, 158, 246, 293, 381 |

Under Figure 7 the first shift loses 106, 241, 329 and 376. The six later promotions already appear in the article. Figure 7 and the simple one-day addition differ by two days at columns 60–64, with steps of 176 and 150 on either side. At column 64 the printed 11,102 also differs from the 11,103 used elsewhere. We kept each version. A forecast rule recomputing a whole nodal sequence can also introduce unlisted months. The [transcription](data/roles/figure7.csv), [row check](results/roles/figure7_check.csv), [all residuals](results/roles/nodes.csv), [summary](results/roles/node_summary.csv) and [missing positions](results/roles/outside.csv) let readers isolate the assumption that drives each result. The [earlier supplement audit](EVIDENCE_SOURCES.md) gives workbook provenance and the separate Figure 9 questions.

The [calendar capacity extension](CAPACITY.md) checks whether the edited day names alone imply incompatible groups. The distinction between positions earlier and later than nodes is present in the literature. The new calculation measures the minimum spread of each pair, including the literal 6 Cib reading. No claim of priority attaches to the existence of two sides of a nodal passage.

## Pictures, sky signs and dated witnesses

Nine of the fourteen months flank an image. Rotating the connector labels by every possible column displacement preserves their spacing. Twelve of the 69 displacements put at least nine connectors next to a picture. Six actual connectors have a linear 88-month partner, the minimum under this control. All nine short-step boundaries in the reference count align with pictures, and a tenth picture closes the sequence. Location and step length are therefore dependent. [Rotation counts](results/roles/layout_rotations.csv) · [Picture groups](data/roles/pictures.csv)

- [Martin Meinshausen, 1913, p. 225](https://archive.org/details/zeitschrift-fur-ethnologie-45/page/225/mode/2up) raised the possibility of solar and lunar events about fifteen days apart visible in the same place. His language is conjectural. This was checked in the German volume text. [Thompson, 1950, chapter 10, p. 233](https://www.mesoweb.com/publications/Thompson/Thompson1950-Chapter10.pdf#page=4) provides an older account of the signs and interpretation of the table.
- [Frederick Martin, 1993](https://doi.org/10.2307/972138) used a modern projection to argue for two eclipse series sharing day names. [Bruce Love, 2018](https://doi.org/10.1017/S0956536116000444) challenges a universal eclipse reading of darkened celestial signs and emphasizes rain contexts. These two comparisons rely on abstracts. The [Madrid Codex comparative entry](https://mayacodices.org/frameDetail.asp?almNum=15&frameNum=1) illustrates why a sign with a darkened sky in another almanac needs its own context. We did not infer a binary warning label from the glyph alone.
- [Stuart, 2024, on the inscription at Santa Elena Poco Uinic](https://mayadecipherment.com/2024/04/05/the-solar-eclipse-record-from-santa-elena-poco-uinic/) gives an independently dated eclipse account with 5 Cib in 790. Its role here is to test one day convention. It supplies no forecast at D53a. [Saturno and colleagues, 2012, on Xultún](https://www.latinamericanstudies.org/maya/maya-astronomical-tables.pdf#page=2) document lunar computation including six-month counts and a 4,784-day span. These provide independent evidence of computational practice. Neither source specifies the 14 roles or how long to retain a previous table.

Every one of the 127 northern solar events has a neighboring lunar eclipse somewhere on Earth when penumbral events count. Sixty-six have an umbral neighbor. The coarse common-site screen gives 31 umbral neighbors at lunar altitude at least 3° at greatest eclipse and 14 at exactly 15 days between dynamical date labels. The 1048 event has a partial lunar neighbor on 26 August, 1194 on 7 May and 1494 a total one on 22 March. All three pass this screen. This coincidence has many opportunities to arise. Under fixed 405 from 1116, the corresponding common-site umbral fractions are 4/22 before pictures, 6/22 after them and 15/53 elsewhere. These data do not separate the picture groups decisively. [Neighbors](results/roles/lunar_neighbors.csv) · [Denominators](results/roles/lunar_control.csv)

## Copán and independent calculations

The [2023 Spanish study](https://camjol.info/index.php/CE/article/download/17083/20356#page=11) uses a modern lunar catalog at Copán. Table 6 gives the first 27 sample events. Tables 7–8 group the sample by the number of five-month steps. They do not identify the May 301 eclipse as a Dresden table epoch. Our [line-by-line audit](COPAN.md) distinguishes the 23-month intervals from an active 23rd month. The article also explains why a 47-month interval can appear in the lunar data while being absent among the manuscript’s consecutive five-month boundaries.

We checked both pages of Table 7 visually and retained the dates, gaps and counts as [numeric fields](data/roles/copan/table7.csv). The string `2901.473` is read as 29 January 473 for the date test. The joined lunar catalog supports it. The two cumulative discrepancies survive visual inspection. Table 8 gives 22 occurrences of 53 months. The intervals in Table 7 give 21. The heading and sum of column counts are kept separate. The [2025 study, Table 2](https://revistas.unlp.edu.ar/cosmovisiones/article/download/16911/19149/90812#page=7) supplies an external aggregate check on 88-month families, with incomplete information about filtering and boundary conventions.

Astronomical sources include the [NASA lunar catalog](https://eclipse.gsfc.nasa.gov/LEcat5/LEcatalog.html), [field definitions](https://eclipse.gsfc.nasa.gov/LEcat5/LEcatkey.html), [501–600 records](https://eclipse.gsfc.nasa.gov/LEcat5/LE0501-0600.html), [NASA solar catalog](https://eclipse.gsfc.nasa.gov/SEcat5/SEcatalog.html), [JPL Horizons manual](https://ssd.jpl.nasa.gov/horizons/manual.html), [file service](https://ssd-api.jpl.nasa.gov/doc/horizons_file.html), [DE441](https://ssd.jpl.nasa.gov/doc/de440_de441.html), [UNESCO Copán reference point](https://whc.unesco.org/en/list/129/maps/) and [Morrison and colleagues, Table S5](https://s3-eu-west-1.amazonaws.com/pstorage-rs-4828782598/26513566/rspa20200776_si_001.pdf#page=35). The modern catalogs overlap with the source article’s inputs. Recomputing altitude with JPL tests the geometry independently of some published choices. It cannot supply an independent record of observation.

[Source checksums](data/roles/source_checks.csv) cover consulted files and page responses. A digest of a SLUB page identifies a web response, not the pixels of a definitive photographic edition. [NASA pages](data/roles/lunar_catalogs.csv) and JPL [first](data/roles/copan/requests.csv) and [later](data/roles/copan/late_requests.csv) requests have separate hashes. Reproducing the bundled results needs no network access.

### Search limits

The search included English, Spanish, German and French materials indexed under the table, the Dresden pagination, eclipse warning terminology, picture groups, successive intervals, and the named authors. Follow-ups tested 679 days, the 23/111 pair, 503 and 505 at Copán, and the 2026 correction. No source checked dated a warning to the reconstructed 503 example. Lack of a match in this search cannot establish priority. The examples reflect partial access to historic literature, modern editions and surviving inscriptions. The searchable OCR of early works has damaged numbers. A future collation of original images or additional editions could change individual labels.

# Results

*State: 26 November 2026 · dataset v1 · every number below comes from a table in this folder.*

**In short**

- Intact V2R repertoires range from 35 genes (*Furcifer pardalis*) to 827 (*Heloderma suspectum*).
- All 5,173 curated proteins are V2Rs, and every one maps back to its genome; about 5 % are removed
  in the final checks (frameshift, stop codon or counted twice).
- Repertoire size follows phylogeny. Active and sit-and-wait foragers do not differ once relatedness is
  taken into account; species that tongue-flick more do have more V2Rs (exploratory, 7–10 species).
- Large repertoires grew by separate expansions in snakes, *Heloderma*, lacertoids and geckos on top of
  old lineages that all species share. The small iguanian repertoires are small in different ways.

---

## 1. How many intact V2R genes?

![Intact V2R genes per species](07_figures/counts_by_species.png)

| Species | Group | Curated | Strict | Final |
|---|---|---:|---:|---:|
| *Heloderma suspectum* | Anguimorpha | 883 | 838 | 827 |
| *Liasis olivaceus* | snake | 615 | 569 | 563 |
| *Rhinotyphlops lalandei* | snake | 571 | 525 | 514 |
| *Podarcis muralis* | Lacertoidea | 465 | 443 | 433 |
| *Crotalus adamanteus* | snake | 468 | 426 | 416 |
| *Rhineura floridana* | Lacertoidea | 418 | 409 | 403 |
| *Thamnophis elegans* | snake | 432 | 396 | 391 |
| *Correlophus ciliatus* | gecko | 417 | 399 | 389 |
| *Eublepharis macularius* | gecko | 372 | 358 | 348 |
| *Naja naja* (minimum) | snake | 281 | 252 | 248 |
| *Pogona vitticeps* | Iguania | 165 | 151 | 151 |
| *Anolis carolinensis* | Iguania | 49 | 45 | 45 |
| *Furcifer pardalis* | Iguania | 37 | 35 | 35 |

- **Curated:** every protein that came out of curation.
- **Strict:** also starts with M, is 700–950 aa long, has all three V2R domains in the right order and sits
  inside the V2R family in the gene tree.
- **Final:** strict, and in addition no frameshift or stop codon at its locus and counted once per locus.

The order of the species is practically the same under all three definitions, so the pattern does not
depend on how strictly "intact" is defined. *Naja naja* is a minimum: its assembly breaks the V2R array.
*Salvator merianae* and *Varanus komodoensis* were not curated to a final set for the same reason.

Table: [`05_comparative/counts_final.tsv`](05_comparative/counts_final.tsv).

## 2. Can the counts be trusted?

- **They are V2Rs.** In a tree with the other class C receptors, 5,165 proteins form one clade (support
  0.99) together with two known mouse V2Rs. The remaining 8, one copy each in eight species, group with
  mouse Vmn2r1, a known divergent V2R. Where this Vmn2r1 group sits relative to CaSR, GPRC6A and the
  taste receptors is unresolved in the tree (support 0.00 at that node).
- **They are in the genome.** Every protein maps back to its own genome. 95 % do so cleanly. 45 show a
  frameshift or stop codon and 116 share their locus with another protein; both are removed from the
  final count.
- **The gene models look right.** Six coding exons is the normal structure (about 78 %), with the
  transmembrane domain in the last one. Almost no intron is short enough to hide a frameshift.
- **The length window fits the data.** Median length is 857 aa; 99.4 % of all proteins fall inside
  700–950 aa, which matches the 1st–99th percentile (745–921 aa) of proteins with a complete domain set.
- **Manual and pipeline species behave alike** in all of these checks.

Tables: [`02_qc/`](02_qc/), [`03_locus_check/`](03_locus_check/), [`04_gene_tree/classify_report.txt`](04_gene_tree/classify_report.txt).

## 3. What explains the differences between species?

![Repertoire size and tongue-flick rate](07_figures/tfr_vs_repertoire.png)

| Question | Answer | Test (dated species tree) |
|---|---|---|
| Do related species have similar repertoire sizes? | Yes | Blomberg's K = 1.27, p = 0.026 (12 species) |
| Do active foragers have more V2Rs than sit-and-wait foragers? | Not once relatedness is taken into account | 1.6-fold, p = 0.28 |
| Do species that tongue-flick more have more V2Rs? | Yes, in a small sample | 7 species: p = 0.047; 10 species: p = 0.014 |

The original hypothesis was that foraging ecology drives repertoire size. In its simple form (active versus
ambush) the data do not support it. A continuous measure of chemosensory behaviour, the baseline
tongue-flick rate from Baeckens et al. 2017, does go together with repertoire size.

How far this goes:
- Exploratory. Few species, and the traits were collected after the counts were known.
- With topology-only branch lengths the tongue-flick tests give p = 0.067 (7 species) and 0.026 (10).
  Leaving out any one of four of the 7 species pushes p above 0.05 (most strongly *Heloderma*,
  p = 0.19, or *Furcifer*, p = 0.16): the result rests on few points.
- Three of the ten rates come from a congener or the family (open circles in the figure).

All tests and sensitivity runs: [`05_comparative/pgls_results.tsv`](05_comparative/pgls_results.tsv).

## 4. Where did the genes come from?

![Gene tree with the 14 lineages](06_lineages/gene_tree_itol.png)

*All 5,173 proteins with the class C outgroups (black). Shaded sectors are the 14 deep lineages; the
ring gives the major clade of each protein.*

![Genes per species in each lineage](06_lineages/lineage_heatmap.png)

The gene tree splits into 14 well-supported deep lineages (support 0.96–1.00). How they are related to
each other is mostly not resolved, so their order says little.

- Six of them occur in all 13 species, a seventh in 12. They are older than the split between geckos
  and all other squamates.
- Snakes share one lineage of their own (B4) that holds a fifth to a third of each snake's repertoire,
  including the blind snake's.
- *Heloderma* is large because it has many genes in almost every lineage, plus one expansion of its own (B5).
- The three iguanians are missing from the snake and *Heloderma* expansions.

**How recent are the duplicates?** Identity of each protein to its closest copy in the same species:

| Species | Median identity | Share ≥ 95 % |
|---|---:|---:|
| *Crotalus adamanteus* | 0.92 | 0.42 |
| *Correlophus ciliatus* | 0.92 | 0.35 |
| *Liasis olivaceus* | 0.92 | 0.32 |
| *Rhinotyphlops lalandei* | 0.92 | 0.28 |
| *Heloderma suspectum* | 0.90 | 0.25 |
| *Thamnophis elegans* | 0.89 | 0.21 |
| *Rhineura floridana* | 0.82 | 0.21 |
| *Podarcis muralis* | 0.90 | 0.19 |
| *Furcifer pardalis* | 0.92 | 0.19 |
| *Pogona vitticeps* | 0.90 | 0.18 |
| *Eublepharis macularius* | 0.85 | 0.12 |
| *Naja naja* (minimum) | 0.79 | 0.04 |
| *Anolis carolinensis* | 0.66 | 0.00 |

*Anolis* keeps single genes from many old lineages and has no recent duplicates. *Furcifer* has few
lineages but recent duplicates within one. *Pogona* owes a third of its genes to a single lineage. So the
small iguanian repertoires are not one event with one cause. Caveat: larger repertoires get higher values
by chance alone (more genes, closer nearest copy), so compare species of similar size.

Tables: [`06_lineages/`](06_lineages/), [`04_gene_tree/paralog_identity_by_species.tsv`](04_gene_tree/paralog_identity_by_species.tsv).

---

## Open checks

1. 809 genes have five exons and lack the first one. Five-exon structures are biologically plausible and
   these genes pass all tests, but a sample needs a look in the genome browser.
2. 188 automatic seven-exon genes are about 40 aa shorter in the third exon. Same check.
3. Four trait entries rest on thin sources (*Liasis*, *Rhineura*, *Naja*, *Thamnophis*).
4. Comparison with published counts (literature).
5. The Vmn2r1-like gene was found in 8 of 13 species; the other five need a search.
6. The comparative statistics are self-written; two of them should be re-run with an R package
   (`phylolm` or `caper`, `phytools`) as a cross-check.

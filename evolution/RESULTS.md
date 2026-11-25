# Results so far

*State: 15 November 2026. Dataset v1. Numbers will move a little once the open checks at the bottom are done.*

## 1. How many intact V2R genes?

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

The order of the species is practically the same under all three definitions, so the pattern does
not depend on how strictly "intact" is defined. *Salvator merianae* and *Varanus komodoensis* were not
curated to a final set because their assemblies break the V2R array into small pieces.

## 2. Can the counts be trusted?

- **They are V2Rs.** In a tree with the other class C receptors, 5,165 of 5,173 proteins form one
  clade (support 0.99) that contains two known mouse V2Rs. The other 8 group with mouse Vmn2r1, a known
  divergent V2R; one copy each in eight species.
- **They are in the genome.** Every protein maps back to its genome. 95 % do so cleanly; 45 show a
  frameshift or stop codon and 116 share their locus with another protein. Both are removed from the
  final count.
- **The gene models look right.** Six coding exons is the normal structure (about 78 %), with the
  transmembrane domain in the last one. Almost no intron is short enough to hide a frameshift.
- **Manual and pipeline species behave alike** in all of these checks.

## 3. What explains the differences?

| Question | Answer | Numbers |
|---|---|---|
| Do related species have similar repertoire sizes? | Yes | Blomberg's K = 1.27, p = 0.026 (12 species) |
| Do active foragers have more V2Rs than sit-and-wait foragers? | Not once relatedness is taken into account | 1.6-fold, p = 0.28 |
| Do species that tongue-flick more have more V2Rs? | Yes, in a small sample | 7 species: p = 0.047; 10 species: p = 0.014 |

The original hypothesis was that foraging ecology drives repertoire size. In its simple form (active
versus ambush) the data do not support it. A continuous measure of chemosensory behaviour, the baseline
tongue-flick rate from Baeckens et al. 2017, does go together with repertoire size. This is exploratory:
few species, and the traits were collected after the counts were known.

## 4. Where did the genes come from?

![heatmap](06_lineages/lineage_heatmap.png)

The gene tree splits into 14 deep lineages.

- Six of them occur in all 13 species (a seventh in 12). They are older than the split between geckos and all
  other squamates.
- Snakes share one lineage of their own (B4) that holds a fifth to a third of each snake's repertoire,
  including the blind snake's.
- *Heloderma* is large because it has many genes in almost every lineage, plus one expansion of its own.
- The three iguanians are missing from the snake and *Heloderma* expansions. *Anolis* (45 genes) keeps
  single genes from many old lineages and has no recent duplicates. *Furcifer* (35) has few lineages
  but recent duplicates in one. *Pogona* (151) owes a third of its genes to a single lineage.

So small iguanian repertoires are not one event with one cause.

## Open checks

1. 809 genes with five exons lack the first exon (Although 5-exon structures are biologically plausible and pass all tests). A sample needs a look in the genome browser.
2. 188 automatic seven-exon genes are about 40 aa shorter in the third exon. Same.
3. Sources for four trait entries a bit of a reach(*Liasis*, *Rhineura*, *Naja*, *Thamnophis*).
4. Comparison with published counts. (Literature review)
5. The Vmn2r1-like gene was found in 8 of 13 species; the other five need a search.

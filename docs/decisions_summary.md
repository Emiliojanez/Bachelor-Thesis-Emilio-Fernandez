# Decisions, the short version

One line each: what was decided and why. The full reasoning, alternatives and dates are in
[`decisions_log.md`](decisions_log.md); search for the date.

## Scope

| Date | Decision | Why |
|---|---|---|
| May–Oct 2026 | Only V2R, only squamates | Getting reliable counts for one large family turned out to be the real work |
| 2026-10-09 | *Salvator* not curated | The V2R array is spread over 509 small scaffolds |
| 2026-11-14 | *Varanus* not curated, *Naja* kept as a minimum | One rule for all three: how well the assembly resolves the V2R array |

## Curation

| Date | Decision | Why |
|---|---|---|
| 2026-07-18 | Every locus is translated from the genome | Candidate tables and miniprot protein output could not be taken at face value |
| 2026-08-31 | Procedure frozen as scripts with fixed criteria | Interactive calls were not reproducible at 300–1,000 loci per genome |
| 2026-10-14 | *Eublepharis* run 2 is the official one | Run 1 was made before the fixed criteria existed |

## Dataset and quality

| Date | Decision | Why |
|---|---|---|
| 2026-11-14 | One frozen dataset (v1), 5,173 proteins | All analyses must read the same proteins |
| 2026-11-14 | Two definitions, inclusive and strict; NCD3G required for strict | Shows that the result does not depend on the definition |
| 2026-11-14 | Tree with class C outgroups and known V2Rs | Domains alone cannot tell a V2R from CaSR or a taste receptor |
| 2026-11-14 | Vmn2r1-like proteins count as V2Rs | They group with a known mouse V2R; the first rule had wrongly excluded them |
| 2026-11-15 | Final count = strict, locus-clean, once per locus | Removes frameshifted genes and double counts |

## Analysis

| Date | Decision | Why |
|---|---|---|
| 2026-11-14 | Recent duplication measured by identity to the closest copy in the same species | The share of species-specific clades depends on which relatives are sampled |
| 2026-11-15 | Foraging mode in two levels, tongue-flick rate as the quantitative trait, both from Baeckens et al. 2017 | Published, comparable across species; the four-part score was dropped |
| 2026-11-15 | TimeTree for the species tree | No need to infer a species tree |
| 2026-11-15 | 14 lineages (support ≥ 0.95, ≥ 100 proteins) | Enough detail for one readable figure |
| 2026-11-26 | Length window 700–950 aa justified by the data (1st–99th percentile of complete proteins: 745–921 aa) | The earlier justification ("as in finalize.py") was wrong |
| 2026-11-26 | Figures from scripts (`evo_07`), gene-tree figure exported from iTOL | Reproducible figures; the tree view needs iTOL |
| 2026-11-26 | Gene gains and losses per branch by reconciliation (Notung 2.9, rearranging branches with support < 0.9) | Places the expansions and losses on the species tree; keeps the existing gene tree, feasible on the laptop; checked at 0.8/0.95 and on a second species-tree arrangement |

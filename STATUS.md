# Status — 15 November 2026

## Done

- Curation of 13 species (9 with the pipeline, 4 fully by hand).
- One frozen dataset of 5,173 proteins (`evolution/01_frozen_set/`).
- Quality checks: sequence tests, tree with outgroups, mapping of every protein to its genome.
- Final counts under three definitions.
- Comparative tests: phylogenetic signal, foraging mode, tongue-flick rate.
- Gene tree cut into 14 lineages, heatmap.

Results: [`evolution/RESULTS.md`](evolution/RESULTS.md).

## Open

| What | Why it matters |
|---|---|
| Look at a sample of the five-exon genes (809) and the automatic seven-exon genes (188) in the genome browser | They may be incomplete or broken models; decides whether they stay in the final count |
| Dataset version 2 after that review, then re-run the analysis | So that all numbers come from one cleaned dataset |
| Check four trait sources (*Liasis*, *Rhineura*, *Naja*, *Thamnophis*) | The tests depend on these entries |
| Table of published V2R counts for the same species | External check of the counts |
| Search for the Vmn2r1-like gene in the five species where it was not found | A conserved single-copy gene should be in all 13 |
| Figure: repertoire size against tongue-flick rate | Needed for the results chapter |

## Not planned

- Gain and loss of genes along the species tree (reconciliation).
- Tests for selection (dN/dS).

Both would be the natural next step and are named as outlook in the thesis.

## Questions for review

1. Is the framing right: reliable counts first, ecology as an exploratory second part?
2. Is the tongue-flick result worth presenting given seven to ten species?
3. Should the five-exon genes count as intact if their first exon cannot be found?

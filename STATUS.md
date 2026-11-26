# Status — 26 November 2026

## Done

- Curation of 13 species (9 with the pipeline, 4 fully by hand).
- One frozen dataset of 5,173 proteins (`evolution/01_frozen_set/`).
- Quality checks: sequence tests, gene tree with outgroups and positive controls, mapping of every
  protein back to its genome.
- Final counts under three definitions.
- Comparative tests: phylogenetic signal, foraging mode, tongue-flick rate.
- Gene tree cut into 14 deep lineages; identity of every gene to its closest copy.
- Figures: counts per species, tongue-flick rate, lineage heatmap, gene tree.
- Reconciliation of the gene tree with the species tree (Notung 2.9): duplications and losses on every
  branch, copies in every ancestor; three support thresholds and two species-tree arrangements.

Results: [`evolution/RESULTS.md`](evolution/RESULTS.md).

## Open

| What | Why it matters |
|---|---|
| Look at a sample of the five-exon genes (809) and the automatic seven-exon genes (188) in the genome browser | Decides whether they stay in the final count |
| Dataset version 2 after that review, then re-run the analysis | All numbers then come from one cleaned dataset |
| Check four trait sources (*Liasis*, *Rhineura*, *Naja*, *Thamnophis*) | The tongue-flick and foraging tests depend on them |
| Re-run two statistics with an R package (`phylolm`/`caper`, `phytools`) | The comparative statistics are self-written |
| Table of published V2R counts for the same species | External check of the counts |
| Search for the Vmn2r1-like gene in the five species where it was not found | A conserved single-copy gene should be in all 13 |
| Lineage names on the gene-tree figure | So the figure can be read next to the heatmap |
| Reference for the alternative species-tree arrangement used in the reconciliation | The sensitivity run needs a citation |

## Not planned

- Tests for selection (dN/dS).
- Probabilistic reconciliation (GeneRax, ALE), which would also account for uncertainty in the gene tree.

Both are named as outlook in the thesis.

## Questions for review

1. Is the framing right: reliable counts first, ecology as an exploratory second part?
2. Is the tongue-flick result worth presenting, given seven to ten species and its sensitivity to single species?
3. Should the five-exon genes count as intact if their first exon cannot be found?
4. Is the reconciliation the right centre for the evolutionary part (loss at the base of Iguania,
   expansions after the families split), with the trait tests as context?

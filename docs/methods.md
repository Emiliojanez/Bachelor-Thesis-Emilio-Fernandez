! Claude generated markdown based on a vague first description of the project (will be updated as soon as there is something tangible)

# Methods (planned)

Living document. Update as decisions are made; log them in `decisions_log.md`.

## 1. Species selection

Target: ~20 reptiles, balanced across:
- **Phylogeny:** Squamata (snakes + lizards including Iguania, Gekkota, Lacertoidea, Anguimorpha), Testudines, Crocodylia, Rhynchocephalia. Aves optional as VNO-loss outgroup.
- **Ecology:** chemosensory reliance gradient — high (snakes, varanids, tegus) → moderate (geckos, lacertids, agamids) → low (chameleons, iguanids, crocodilians, turtles).
- **Genome quality:** chromosome-level or high-contiguity assemblies (N50 > 1 Mb), preferably with annotation.

Locked in `docs/species_table.md`.

## 2. Chemosensory reliance trait

A per-species score derived from published literature, capturing:
- **Foraging mode:** active (chemosensory-biased) vs. ambush vs. visual.
- **Tongue-flicking rate / VNO morphology** if available.
- **Prey discrimination experimental data** if available.

Discretize to 3 categories (high / mid / low) for cleaner downstream tests, with a continuous version for sensitivity analysis. Record source for every species.

## 3. Gene mining (priority pipeline)

Standard NCBI annotations under-call V1R/V2R. Default to HMM-based de novo identification.

1. **Reference set:** curated V1R, V2R, FPR, TRPC2 protein sequences from Anolis carolinensis, Python bivittatus, and Mus musculus (for ancestral reference).
2. **HMM build:** MAFFT-align references → HMMER `hmmbuild`.
3. **Search:** `tblastn` of references vs. each genome (sensitivity), then `hmmsearch` (specificity) on translated ORFs from candidate regions.
4. **Validation:** filter by canonical 7TM topology (TMHMM / DeepTMHMM), domain architecture (Pfam), and length distribution. Flag pseudogenes (premature stops, frameshifts) explicitly — for these gene families, pseudogene status is *signal*, not noise.
5. **Per-species output:** FASTA of intact predicted proteins + table of intact / pseudogene / fragment counts.

## 4. Orthology / repertoire analysis

For TRPC2 (single-copy): straightforward 1:1 ortholog from OrthoFinder including model organisms.

For V1R/V2R/FPR (multi-copy, rapidly evolving): repertoire-style comparison.
- **Counts** of intact + pseudogene per species.
- **Phylogenetic clustering** within each gene family across species; assign sequences to subfamily clusters.
- **Lineage-specific expansion/contraction** mapped onto species tree (CAFE5).

## 5. Alignment

- Per gene family, MAFFT L-INS-i for accuracy.
- Codon-aware alignment for selection tests: PRANK or MACSE v2.
- Filter columns: HmmCleaner or Gblocks (justify in decision log; aggressive filtering reduces false positive selection signals — Jeffares et al. 2015, Venkat et al. 2018).

## 6. Phylogeny

- Species tree: from a recent reptile phylogenomic backbone (e.g., Singhal et al. 2021 / Tonini et al. 2016 calibrated). Don't re-derive from scratch — not the point of the thesis.
- Gene trees: IQ-TREE 2 with ModelFinder, 1000 ultrafast bootstrap.

## 7. Selection tests

For TRPC2:
- Branch model (PAML codeml) testing for elevated dN/dS on low-reliance lineages.
- RELAX (HyPhy) testing for relaxed selection on the same partition.
- Pseudogene presence/absence + intact-ORF length as auxiliary evidence.

For V1R/V2R/FPR:
- aBSREL across the gene tree to flag episodic positive selection.
- Repertoire size as the primary trait (see §8).

## 8. Comparative tests against chemosensory reliance

- Phylogenetic Generalized Least Squares (PGLS) of repertoire size ~ reliance trait, using `caper` / `phylolm` in R.
- Phylogenetic ANOVA for categorical reliance.
- For TRPC2 selection signatures: test enrichment of relaxed-selection branches in low-reliance lineages (Fisher's exact + phylogenetic permutation).

## 9. Reporting

Every analysis directory contains:
- A short `README.md` stating purpose, inputs, outputs.
- A reproducible script or Snakemake rule.
- A small results table written to `results/tables/`.
- One figure if applicable, written to `results/figures/`.

## Open methodological questions

- [ ] Which alignment-filtering tool for selection tests? (HmmCleaner default; Gblocks as sensitivity check.)
- [ ] Concatenation vs. coalescent for any gene-family-internal species tree comparison? (Probably skip; use published species tree.)
- [ ] How to handle paralog vs. ortholog calls within rapidly evolving V1R/V2R subfamilies? (Subfamily-clustering approach; document arbitrary thresholds.)
- [ ] Calibration source for the reptile species tree?

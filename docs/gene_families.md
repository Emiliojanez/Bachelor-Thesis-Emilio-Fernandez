# Gene families: background and what to expect

Working notes. Use these to frame predictions before running anything. **Verify every claim against primary literature before citing in the thesis** — Claude can be wrong about specifics, and this file is a sketch from training data.

## V1R (vomeronasal receptor type 1)

- 7-transmembrane GPCRs, generally short, single-exon coding region.
- Classically detect small volatile/non-volatile molecules; in mammals, expressed in apical VNO neurons coupled to Gαi.
- Repertoire size varies *enormously* across vertebrates — from a handful in some species to hundreds (e.g., rodents).
- In reptiles: prior work (e.g., on snakes and lizards) suggests expansions in chemosensory specialists. Counts in chameleons/crocodilians/turtles expected to be small or zero.
- Annotation hazard: standard pipelines miss many V1Rs. HMM-based mining is the norm.

## V2R (vomeronasal receptor type 2)

- 7-TM GPCRs with large extracellular N-terminal ligand-binding domain. Detect peptides / proteins.
- Multi-exon, longer than V1Rs, harder to assemble across exons in fragmented genomes.
- Snake V2R expansions have been reported and are often cited as a hallmark of squamate chemosensory diversification.
- Annotation hazard: even worse than V1R. Expect to do significant manual curation. **This is the family most likely to blow your timeline.**

## FPR (formyl peptide receptors)

- 7-TM GPCRs originally characterized as immune chemoattractant receptors; subset (FPR-rs) co-opted as VNO receptors in mammals (Riviere et al. 2009, Liberles et al. 2009).
- Smaller family than V1R/V2R; presence and VNO-expression in non-mammalian tetrapods is less well characterized — **check the reptile literature carefully before claiming VNO-FPRs in your study species.**
- Useful as a counterpoint to V1R/V2R: if VNO-FPRs are not present in reptiles, that's a finding in itself.

## TRPC2 (transient receptor potential cation channel C2)

- Single gene, encodes the ion channel mediating signal transduction in VNO sensory neurons (downstream of Gα signaling from V1R/V2R).
- Pseudogenized in catarrhine primates (humans, OWMs), some cetaceans, and most birds — this is the textbook example of VNO-loss molecular signature.
- For reptiles: expectation is that crocodilians and (some) turtles show pseudogenization or relaxed selection; snakes and varanids show purifying selection.
- This is the **cleanest analysis in the project** — single gene, simple test, well-understood expectation. Lead with it.

## What to actually predict

If your hypotheses are well-formed, you should be able to fill this table *before* running any analyses. Every row is a separate testable claim:

| Lineage class | V1R count | V2R count | FPR (VNO-type) | TRPC2 status |
|---|---|---|---|---|
| Snakes | High | High | ? | Intact, purifying |
| Varanids/tegus | High | Mid–High | ? | Intact, purifying |
| Geckos/lacertids | Mid | Mid | ? | Intact, purifying |
| Anoles/agamids | Mid | Low–Mid | ? | Intact, purifying |
| Chameleons | Low | Low | ? | Intact-but-relaxed? |
| Tuatara | ? | ? | ? | ? |
| Turtles | Low | Low | Likely none | Possibly relaxed/pseudogenized |
| Crocodilians | None | None | None | Pseudogenized expected |

The "?"s are where your thesis adds value. If you can clearly state which "?" cells you're aiming to fill, that's a thesis abstract.

## Key references to read in week 1 (verify each one yourself)

A starter list — you should have ~10–15 references on the desk. Don't just trust this list; check Google Scholar.

- Brykczynska et al., on snake V2R expansions
- Vandewege et al., on squamate chemoreceptor evolution
- Yohe & Brand 2018 (vertebrate chemoreceptor reviews)
- Liberles & Buck 2006 / Riviere et al. 2009 on FPRs in VNO
- Grus & Zhang on TRPC2 evolution in mammals (transfer logic to reptiles)
- A review of reptilian VNO morphology (Halpern & Martínez-Marcos 2003 is foundational)
- Tonini et al. 2016 / Singhal et al. 2021 for the squamate phylogenetic backbone

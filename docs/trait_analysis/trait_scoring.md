! Claude generated markdown based on the idea of coming up with the system of quantifying the ecological trait of interest. Should be pretty much final besides major inconvenience while scoring. 

# Chemosensory reliance scoring

This file documents the procedure for scoring each species' chemosensory reliance — the **independent variable** for the entire thesis.

## Principles

1. **Score the trait before any genomic result is visible.** Avoids HARKing. Commit and tag the trait file in git before running gene mining.
2. **Cite every score.** A score without a primary-literature citation is useless.
3. **Operationalize, don't intuit.** "Snakes are chemosensory" is not a score. A score is a specific value on a specific component derived from a specific paper.
4. **Flag uncertainty.** Species without direct data are marked low-confidence, not assigned confident-looking guesses.
5. **Get a second opinion on hard cases.** Inter-rater reliability matters and examiners look for it.

## The rubric

Four components, each scored 0–3 from primary literature. Sum to 0–12. Discretize to High / Mid / Low.

### 1. Foraging mode (FM)

| Score | Description |
|---|---|
| 3 | Active, wide-foraging; relies on searching and tracking prey |
| 2 | Mixed forager but has a chemo component
| 1 | Ambush, sit-and-wait predator and mixed forager without chemo reliance
| 0 | Non-predatory or non-applicable (e.g., herbivore, scavenger) |

Reference frame: Schwenk 1993, 1995; Cooper 1994a,b and successive papers; reviews in *Lizards: Windows to the Evolution of Diversity* (Pianka & Vitt 2003).

### 2. VNO morphology and central projection (VNO)

| Score | Description |
|---|---|
| 3 | Well-developed VNO + accessory olfactory bulb; sustained over evolutionary time |
| 2 | Present and functional but reduced in size or projection |
| 1 | Vestigial or non-functional |
| 0 | Absent |

Reference frame: Halpern & Martínez-Marcos 2003 review; species-specific morphological literature. For species without direct data, may be inferred from close relatives — flag as confidence 2.

### 3. Behavioral chemosensation evidence (BEH)

Combines tongue-flicking rate (where reportable) and experimental prey/conspecific chemical-discrimination data.

| Score | Description |
|---|---|
| 3 | High TFR *and* robust experimental evidence of chemical discrimination |
| 2 | One of the two with strong support |
| 1 | Indirect or weak evidence only |
| 0 | None, or negative experimental results |

Reference frame: Cooper's experimental literature (1990s–2010s); TFR comparative data in Cooper 1994.

### 4. Visual specialization (VIS, inverse)

Scored inversely (high visual reliance lowers the score, because chemo and vision often trade off).

| Score | Description |
|---|---|
| 3 | Vision plays minor role in foraging |
| 2 | Vision moderate |
| 1 | Vision important |
| 0 | Vision dominant (e.g., chameleon stereoscopic prey capture; *Anolis* visual display + visual hunting) |

Reference frame: visual ecology literature per species.

## Aggregation

- **Total score:** sum of four components, 0–12.
- **Continuous version:** divide by 12 → 0–1 for PGLS sensitivity analysis.
- **Categorical version (primary):**

| Total | Category |
|---|---|
| 9–12 | High |
| 5–8 | Mid |
| 0–4 | Low |

Use categorical as primary, continuous as sensitivity analysis. Run both PGLS and phylogenetic ANOVA.

## Confidence coding

Independent of the trait score, each species gets a `confidence` rating:

| Confidence | Meaning |
|---|---|
| 3 | Direct primary-literature data on this species for ≥3 of 4 components |
| 2 | Some direct data; gaps filled from close congeners |
| 1 | Mostly inferred from family-level data; no species-specific work |

Use confidence to flag species for sensitivity analyses (run the test with/without confidence-1 species).

## Procedure

For each species, in order, recorded in `data/metadata/trait_data.tsv`:

1. **Google Scholar searches** — species name + each component term:
   - "*Species name* foraging mode"
   - "*Species name* vomeronasal" / "*Species name* Jacobson's organ"
   - "*Species name* tongue-flicking" / "*Species name* chemical discrimination"
   - "*Species name* visual ecology"
2. **Record per-component score and citation.** A short DOI or first-author-year reference is fine; full reference in `manuscript/refs/`.
3. **Flag uncertainty.** Set confidence appropriately.
4. **Sum and categorize.** Compute total, assign category.
5. **Don't peek at the genome.** 


## Pitfalls

- **Circularity.** Don't score on what you expect the gene-level finding to be.
- **Phylogenetic confound.** Active-forager non-snake lizards (*Varanus*, *Salvator*, *Heloderma*) should get high scores — if they don't, the study has a power problem.
- **Don't average conflicting studies.** Pick the most rigorous and cite it.
- **Don't fudge gaps.** Better to mark confidence 1 and exclude from sensitivity analysis than to guess.

## Expected outputs

| File | Purpose |
|---|---|
| `data/metadata/trait_data.tsv` | Per-species, per-component scores + citations |
| `data/metadata/trait_summary.tsv` | Summary: species, total, category, confidence |
| `manuscript/refs/trait_refs.bib` | BibTeX of all cited papers |
| `analyses/00_trait_scoring/README.md` | One-page summary of the process for the thesis |

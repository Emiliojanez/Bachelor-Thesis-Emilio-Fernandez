# V2R receptor repertoires across squamate reptiles

Bachelor's thesis in Bioinformatics (TUM) — Emilio Fernández.

Vomeronasal type-2 receptors (V2Rs) are the largest chemoreceptor gene family in lizards and snakes.
They sit in long tandem arrays of very similar copies, which automatic gene predictors merge, cut short
or miss. This project counts the intact V2R genes in 13 squamate genomes with a workflow in which every
gene can be traced back to its place in the genome, checks how far the counts can be trusted, and asks
what explains the differences between species.

**Where to start**

- [`evolution/RESULTS.md`](evolution/RESULTS.md) — the results, with figures.
- [`STATUS.md`](STATUS.md) — what is done and what is open.
- [`docs/decisions_summary.md`](docs/decisions_summary.md) — the main decisions and why they were taken.

## Main results

![V2R genes per species](evolution/07_figures/counts_by_species.png)

- Intact V2R repertoires range from 35 genes (*Furcifer pardalis*) to 827 (*Heloderma suspectum*).
- All 5,173 curated proteins are V2Rs in a tree with the other class C receptors, and all map back to
  their genome; about 5 % are removed in the final checks.
- Repertoire size follows phylogeny. Active and sit-and-wait foragers do not differ once relatedness is
  taken into account. Species with a higher tongue-flick rate have more V2Rs, in a small sample.
- Large repertoires come from separate expansions in snakes, *Heloderma*, lacertoids and geckos on top
  of a set of old lineages shared by all species.

![Gene tree with the 14 deep V2R lineages](evolution/06_lineages/gene_tree_itol.png)

*Gene tree of all 5,173 V2R proteins with other class C receptors as outgroups (black). Shaded sectors:
the 14 deep lineages. Outer ring: major clade of each protein.*

## How the counts are made

| Step | Script in `pipeline/` | What it does |
|---|---|---|
| 1. Candidates | `run_candidates.sh` | mmseqs2 search and miniprot gene models with a fixed query of 870 V2R proteins |
| 2. Render | `render_loci.py` | translates each candidate directly from the genome |
| 3. Triage | `triage_v2r.py` | fixed tests decide the clear cases (domains, start codon, no internal stop, length) |
| 4. 5′ repair | `fix_5prime.py`, `promote_5prime.py` | recovers start codons that the gene model missed |
| 5. Curation | `curation_status.py` | everything else is checked by hand in IGV/Geneious and logged once |
| 6. Finalize | `finalize.py` | one protein per gene, with coordinates and source in the header |

*Anolis*, *Furcifer*, *Thamnophis* and *Pogona* were curated fully by hand. An LLM-based annotation skill
was tried on the first species, *Eublepharis*, but two runs on the same genome with the same prompt gave
different results, so step 2 was replaced by the deterministic script `render_loci.py`. No final set
depends on the skill.

The labels from `render_loci.py` are only proposals. Taken at face value, its "intact" calls would
overcount the intact genes by 6–44 % per species; this is why every call goes through the fixed tests
and, where needed, manual curation ([`results/render_reliability.tsv`](results/render_reliability.tsv),
made by `tools/render_reliability.py`).

## From counts to results

The analysis steps (`evo_*` scripts) are described in [`evolution/README.md`](evolution/README.md): one
frozen dataset, sequence checks, a check of every gene against its genome, a gene tree with outgroups,
the comparative tests, the lineage table and the figures.

## Folders

| Path | Content |
|---|---|
| `evolution/` | dataset, quality checks, gene tree, tests, lineages, figures and results |
| `annotation/<Species>/` | final V2R set, candidate table, curation log and intermediate files per species |
| `pipeline/` | all scripts (curation, and the `evo_*` analysis scripts) |
| `docs/` | decisions (short and full), species and assemblies, literature notes |
| `data/` | the query proteins and Pfam models used; genomes are not included (accessions in `docs/species/species.tsv`) |
| `results/`, `analysis/` | tables and figures from the curation stage, and side analyses (see `results/README.md`) |
| `envs/` | conda environments |

## Limits

- 12 comparable species. *Naja naja* is a minimum count; *Salvator* and *Varanus* are left out because
  their assemblies break the V2R array.
- The ecological traits were collected after the counts were known; those tests are exploratory.
- About 16 % of the genes lack the first coding exon in their model; a sample is being checked.

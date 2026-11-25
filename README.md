# V2R receptor repertoires across squamate reptiles

Bachelor's thesis in Bioinformatics (TUM) — Emilio Fernández.

Vomeronasal type-2 receptors (V2Rs) are the largest chemoreceptor gene family in lizards and snakes.
They sit in long tandem arrays of very similar copies, which automatic gene predictors merge, cut short or miss. This project counts the intact V2R genes in 13 squamate genomes with a workflow in which every gene can be traced back to its place in the genome, checks how far the counts can be trusted, and asks what explains the differences between species.

**Where to start**

- [`STATUS.md`](STATUS.md) — what is done, what is open.
- [`evolution/RESULTS.md`](evolution/RESULTS.md) — the results in plain words.
- [`docs/decisions_summary.md`](docs/decisions_summary.md) — the main decisions and why they were taken.

## Main results

![V2R genes per species and lineage](evolution/06_lineages/lineage_heatmap.png)

- Final counts range from 35 (*Furcifer pardalis*) to 827 (*Heloderma suspectum*).
  Table: [`evolution/05_comparative/counts_final.tsv`](evolution/05_comparative/counts_final.tsv).
- All 5,173 curated proteins are V2Rs in a tree with the other class C receptors, and all map back to
  their genome.
- Repertoire size follows phylogeny. Active and sit-and-wait foragers do not differ once relatedness
  is taken into account. Species with a higher tongue-flick rate have more V2Rs, in a small sample.
- Large repertoires come from separate expansions in snakes, *Heloderma*, lacertoids and geckos on top
  of a set of old lineages shared by all species.

## How the counts are made

![Annotation workflow](docs/annotation_process.png)

| Step | Script in `pipeline/` | What it does |
|---|---|---|
| 1. Candidates | `run_candidates.sh` | mmseqs2 search and miniprot models with a fixed query of 870 V2R proteins |
| 2. Render | `render_loci.py` | translates each candidate directly from the genome |
| 3. Triage | `triage_v2r.py` | fixed tests decide the clear cases (domains, start codon, no internal stop, length) |
| 4. 5′ repair | `fix_5prime.py` | recovers start codons that the model missed |
| 5. Curation | `curation_status.py` | everything else is checked by hand in IGV/Geneious and logged once |
| 6. Finalize | `finalize.py` | one protein per gene, with coordinates and source in the header |

Three species (*Anolis*, *Furcifer*, *Thamnophis*) and *Pogona* were curated fully by hand. An early
version of step 2 used an LLM-based annotation skill provided by my advisor; its labels are treated as
proposals, and every final call comes from the fixed tests or from manual curation.

## From counts to results

The analysis steps are in [`evolution/`](evolution/) and described in
[`evolution/README.md`](evolution/README.md): one frozen dataset, sequence checks, a check of every gene
against its genome, a gene tree with outgroups, the comparative tests and the lineage table.

## Folders

| Path | Content |
|---|---|
| `annotation/<Species>/` | final V2R set, candidate table, curation log and intermediate files per species |
| `pipeline/` | all scripts (curation and `evo_*` analysis scripts) |
| `evolution/` | dataset, quality checks, gene tree, tests, lineages, results |
| `docs/` | decisions (short and full), species and assemblies, trait notes, literature notes |
| `data/` | the query proteins and Pfam models used; genomes are not included (accessions in `docs/species/species.tsv`) |
| `results/`, `analysis/` | earlier tables, figures and side analyses |
| `envs/` | conda environments |

## Limits

- 12 comparable species; *Naja naja* is a minimum count, *Salvator* and *Varanus* are left out.
- The ecological traits were collected after the counts were known; those tests are exploratory.
- About 16 % of the genes lack the first coding exon in their model; this is being checked.

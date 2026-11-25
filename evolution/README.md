# evolution/ — from curated genes to results

The curated V2R sets in `annotation/finals/` are the input. Nothing in this folder changes them.
Each step is one script, reads the step before it and writes into its own folder.

**Results in plain words: [`RESULTS.md`](RESULTS.md).**

## The steps

| Step | Script (`workflow/scripts/`, `pipeline/` on GitHub) | Output folder | What it does |
|---|---|---|---|
| 01 | `evo_01_freeze_set.py` | `01_frozen_set/` | Puts the 13 final sets into one file with unique names. Everything else uses this dataset. |
| 02 | `evo_02_qc_table.py` | `02_qc/` | Same sequence tests on every protein: start codon, length, the three Pfam domains and their order. |
| 03 | `evo_03_locus_check.py` | `03_locus_check/` | Maps each protein back to its genome: is it there, without frameshift, once, with a sensible exon structure? |
| 04 | `evo_04a_outgroups.py`, `evo_04b_gene_tree.sh`, `evo_04c_classify_tree.py`, `evo_04d_paralog_identity.py` | `04_gene_tree/` | One tree of all proteins with other class C receptors as outgroups. Shows that the proteins are V2Rs and how recent the duplicates are. |
| 05 | `evo_05_comparative.py` | `05_comparative/` | Final counts per species; tests against phylogeny, foraging mode and tongue-flick rate. |
| 06 | `evo_06_lineages.py`, `evo_06b_itol_files.py` | `06_lineages/` | Cuts the gene tree into 14 deep lineages, counts genes per species in each, makes the heatmap and the iTOL files. |
| 07 | `evo_07_figures.py` | `07_figures/` | Counts per species, and repertoire size against tongue-flick rate. |

Steps 03 and 04b need the genomes and take long; all others take seconds or minutes.

```bash
conda env create -f envs/evolution.yaml && conda activate v2r-evolution
python workflow/scripts/evo_01_freeze_set.py
python workflow/scripts/evo_02_qc_table.py
python workflow/scripts/evo_03_locus_check.py --threads 4
python workflow/scripts/evo_04a_outgroups.py
bash   workflow/scripts/evo_04b_gene_tree.sh v1 8
python workflow/scripts/evo_04c_classify_tree.py
python workflow/scripts/evo_04d_paralog_identity.py
python workflow/scripts/evo_05_comparative.py
python workflow/scripts/evo_06_lineages.py
python workflow/scripts/evo_06b_itol_files.py
python workflow/scripts/evo_07_figures.py
```

## config/ — the hand-made inputs

| File | Content |
|---|---|
| `species_sets.tsv` | the 13 species, their short code, tier, and which final file is used |
| `freeze_exclusions.tsv` | proteins left out of the dataset, with the reason |
| `genomes.tsv` | which genome file belongs to which species |
| `outgroups.tsv`, `outgroups_squamate.tsv`, `reference_v2r.tsv` | the extra sequences in the gene tree |
| `traits.tsv` | foraging mode, tongue-flick rate and prey discrimination per species, with sources |
| `species_timetree.nwk` | dated species tree from TimeTree |
| `published_counts.tsv` | empty so far: V2R counts from other papers, for comparison |

## The files you will open most

| File | Why |
|---|---|
| `05_comparative/counts_final.tsv` | the counts per species under the three definitions |
| `02_qc/qc_table.tsv` | one row per protein: which sequence tests it passes |
| `03_locus_check/locus_table.tsv` | one row per protein: where it sits in the genome and what is wrong, if anything |
| `04_gene_tree/classify_report.txt` | which proteins are V2Rs, and the positive control |
| `04_gene_tree/paralog_identity_by_species.tsv` | how similar each protein is to its closest copy in the same species |
| `05_comparative/pgls_results.tsv` | all statistical tests, including the sensitivity runs |
| `06_lineages/species_by_lineage.tsv` | genes per species in each lineage |
| `06_lineages/lineage_heatmap.png`, `06_lineages/gene_tree_itol.png`, `07_figures/*.png` | the figures |

## Viewing the tree in iTOL

`evo_06b_itol_files.py` writes everything into `06_lineages/itol/`.

- **Full tree** (all proteins): upload `full_tree.nwk`, then drag in `full_major_clade_strip.txt`,
  `full_lineage_ranges.txt` and `full_lineage_text.txt` (and optionally `full_collapse_lineages.txt`).
- **Lineage tree** (one leaf per lineage, for a compact figure): upload `lineage_tree.nwk`, then drag in
  `lineage_labels.txt`, `lineage_heatmap.txt` and `lineage_size_bars.txt`.

`06_lineages/gene_tree_itol.png` is an export of the full-tree view.

## Three terms used everywhere

- **Tier.** `comparable` = used in all tests (12 species). `lower_bound` = *Naja naja*: its assembly
  breaks the V2R array, so the count is a minimum and stays out of the tests.
- **Curated / strict.** Curated = every protein from curation. Strict = also starts with M, is 700–950 aa
  long, has all three domains in the right order and sits inside the V2R family.
- **Final count** (`strict_locus_clean`). Strict, plus no frameshift or stop codon at its locus, counted
  once per locus.

## If something changes upstream

A changed final set means a new dataset version: run step 01 with `--version v2` and repeat the steps on
it. Version 1 stays as it is.

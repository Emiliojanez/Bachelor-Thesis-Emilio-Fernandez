# evolution/ — from the curated V2R sets to the evolutionary analysis

Everything after per-genome curation lives here. The per-species finals in
`annotation/finals/` are the input and are never modified by anything in this folder.

Each step has one script in `workflow/scripts/` (prefix `evo_`), one output folder here,
and reads only the output of the step before it.

| Step | Script | Reads | Writes | Purpose | State |
|---|---|---|---|---|---|
| config | – | – | `config/` | which species, which tier, which records are left out | done |
| 01 | `evo_01_freeze_set.py` | `annotation/finals/*` | `01_frozen_set/` | one versioned dataset with unique IDs | done (v1) |
| 02 | `evo_02_qc_table.py` | `01_frozen_set/`, `data/external/hmm/` | `02_qc/` | same sequence tests on every protein; inclusive vs strict count | done (v1) |
| 03 | `evo_03_locus_check.py` | `01_frozen_set/by_species/`, `config/genomes.tsv`, `02_qc/domain_hits.tsv` | `03_locus_check/` | map each protein to its genome (miniprot): right place, no frameshift/stop, one protein per locus, exon structure | script ready, not run |
| 04a | `evo_04a_outgroups.py` | `config/outgroups*.tsv`, `config/reference_v2r.tsv`, UniProt, Thamnophis proteome | `04_gene_tree/outgroups.faa`, `references.faa` | collect class C outgroups (human + squamate) and known V2Rs (positive control) | script ready, not run |
| 04b | `evo_04b_gene_tree.sh` | `01_frozen_set/`, `04_gene_tree/outgroups.faa`, `references.faa` | `04_gene_tree/v2r_classC.nwk` | align (MAFFT), trim (trimAl), build the tree (FastTree) | script ready, not run |
| 04c | `evo_04c_classify_tree.py` | tree, manifest, `02_qc/qc_table.tsv` | `04_gene_tree/*.tsv` | per protein: inside the V2R clade? part of a species-specific clade? counts after the tree | script ready, tested on a toy tree only |
| 04d | `evo_04d_paralog_identity.py` | `04_gene_tree/tree_input.aln`, manifest | `04_gene_tree/paralog_identity*.tsv` | identity of every protein to its closest paralog in the same species: how recent the duplicates are | script ready, tested on a trial alignment |
| 05 | planned | counts, timetree, trait table | `05_comparative/` | phylogenetic signal and PGLS of repertoire size | not started |

## config/

- `species_sets.tsv` — the 13 species in the dataset. Columns: `species`, `code` (6-letter
  ID prefix), `method` (`pipeline` / `full_manual`), `tier`, `final_faa` (path of the
  curated final set that is frozen).
  - `tier = comparable` : used in every figure and every statistical test (12 species).
  - `tier = lower_bound`: *Naja naja*. Shown in figures with a distinct marker, kept in
    the gene tree, left out of statistical tests on counts.
  - *Salvator merianae* and *Varanus komodoensis* are not in the table: not curated to a
    final set (see `docs/decisions_log.md`, 2026-11-14).
- `outgroups.tsv` — human class C outgroup proteins for the gene tree (family, gene, UniProt
  accession of the reviewed protein). GABA-B is the family the tree is rooted on.
- `outgroups_squamate.tsv` — the same families from the *Thamnophis* RefSeq proteome
  (accession + exact product name), so the outgroups are not only human.
- `reference_v2r.tsv` — known mouse V2Rs, looked up by gene name. Positive control: they
  must fall inside the V2R clade. They do not define it.
- `genomes.tsv` — genome FASTA used for each species in the locus check.
- `published_counts.tsv` — EMPTY template: published V2R counts for the same species, to
  be filled from the papers (count, definition used, assembly, DOI) for a benchmark table.
- `freeze_exclusions.tsv` — records that are in a final FASTA but are left out of the
  frozen set, each with its reason and decisions-log reference. Currently the two records
  re-added by the logged `finalize.py` bug (Podarcis `cand_68`, Rhinotyphlops `cand_859`).

## 01_frozen_set/

| File | Content |
|---|---|
| `v2r_intact_v1.faa` | 5,173 proteins, header `>ID species=… loc=… src=…` |
| `v2r_intact_v1.manifest.tsv` | one row per protein: frozen ID, species, original ID, coordinates, source, source file |
| `by_species/<Species>.faa` | the same proteins, one file per species |
| `freeze_report.tsv` | per species: records read / excluded / frozen, md5 of the input file |

IDs: `<code>_<original id>`, e.g. `Helsus_cand_4` (pipeline) or `Anocar_NC_085842.1_p2`
(full manual, Geneious protein 2 on that scaffold). Sequences are copied unchanged.

Coordinates (`coord_type` in the manifest): `candidate_span` = the candidate window, not
exon coordinates (pipeline species); `scaffold_only` = full-manual species, no positions
yet. Step 03 replaces both with exon-level coordinates.

If a per-species final changes, re-run step 01 with a new `--version` (v2, …) instead of
overwriting v1, then re-run the later steps on that version.

## 02_qc/

| File | Content |
|---|---|
| `qc_table.tsv` | one row per protein: length, start codon, Pfam domains, 7tm_3 coverage, duplicates, overlap pointers, `strict_provisional`, `fail_reasons` |
| `qc_counts_by_species.tsv` | per species: inclusive count, strict count, number of proteins per fail reason |
| `domain_hits.tsv` | every Pfam hit behind the table (domain, score, coordinates) |

Two definitions of "intact", both reported:

- **inclusive** — every frozen protein (no internal stop; missing start codon and unusual
  length are flags). This is the definition used during curation.
- **strict** — additionally: starts with M, 700–950 aa (the window already in
  `finalize.py`), ANF + NCD3G present, exactly one 7tm_3 covering ≥ 80 % of the model,
  domains in the right order.

`strict` is still provisional: steps 03 and 04 add "one protein per locus" and "inside the
V2R clade", which sequence tests cannot show.

## 03_locus_check/

| File | Content |
|---|---|
| `miniprot/<Species>.gff` | raw miniprot alignments of the species' proteins to its genome |
| `locus_table.tsv` | per protein: chosen locus, identity, coverage, frameshifts, stop codons, number of coding exons, exons spanned by the 7tm_3 domain, proteins sharing the locus, `locus_ok`, `locus_fail_reasons` |
| `locus_exons.tsv` | exon-level coordinates of every chosen alignment |
| `locus_summary_by_species.tsv` | per species: mapped, clean, exon-number distribution, share with 7tm_3 in one exon, proteins sharing a locus |

How to read it: `locus_ok = 1` means the protein aligns to its expected place at ≥ 99 %
identity and coverage, without frameshift or stop codon, and no other frozen protein uses
the same coding exons. The exon columns are descriptive: a protein whose exon number
differs from the bulk of its species is worth a look, not automatically wrong.

## 04_gene_tree/

| File | Content |
|---|---|
| `outgroups.faa` | outgroup proteins, IDs `OUT_<family>_<gene>_<Hsap or Thaele>` |
| `references.faa` | known V2Rs, IDs `REF_V2R_<gene>_Mmus` |
| `tree_extra_sequences.tsv` | every outgroup and reference: role, family, accession, source, length |
| `paralog_identity.tsv` | per protein: closest paralog in the same species, identity, shared alignment columns |
| `paralog_identity_by_species.tsv` | per species: median identity and share of proteins with a paralog ≥ 80 / 90 / 95 / 99 % identical |
| `tree_input.faa` / `.aln` / `.trim.aln` | frozen proteins + outgroups: unaligned, aligned, trimmed |
| `v2r_classC.nwk` | FastTree tree as written by the program |
| `v2r_classC.rooted.nwk` | the same tree rooted on GABA-B; use this one for figures |
| `v2r_clade_membership.tsv` | per protein: `in_v2r_clade`, the outgroup families it groups with if outside, size of its species-specific clade |
| `species_specific_clades.tsv` | per species: share of the repertoire in species-specific clades, their number and largest size |
| `counts_after_tree.tsv` | per species: inclusive, strict, in V2R clade, strict AND in V2R clade |
| `classify_report.txt` | rooting used, size and support of the V2R clade, list of proteins outside it, warnings |
| `versions.txt`, `*.log` | tool versions, exact commands, tool logs |

How to read it: the V2R clade is the largest clade without any outgroup protein. A frozen
protein outside it is another class C receptor, not a V2R. 

Two measures of "recent expansion", and which to trust: the species-specific clade share
depends on which relatives are in the dataset (a species without a close relative gets a
high share by construction), so compare it only between species with similarly distant
relatives. The paralog identity does not depend on sampling and is the primary measure.

## Running

```bash
conda env create -f envs/evolution.yaml && conda activate v2r-evolution
python workflow/scripts/evo_01_freeze_set.py     # -> evolution/01_frozen_set/
python workflow/scripts/evo_02_qc_table.py       # -> evolution/02_qc/
python workflow/scripts/evo_04a_outgroups.py     # -> evolution/04_gene_tree/outgroups.faa  (needs internet)
bash   workflow/scripts/evo_04b_gene_tree.sh v1 8   # version, threads -> v2r_classC.nwk  (long step)
python workflow/scripts/evo_04c_classify_tree.py # -> membership and count tables
python workflow/scripts/evo_04d_paralog_identity.py  # -> paralog identity tables
python workflow/scripts/evo_03_locus_check.py --threads 8   # independent of step 04; long (13 genomes)
```
All scripts find the project root from their own location; no paths to edit.
`*.faa` files are git-ignored in this repository; the manifest, reports and QC tables are not.

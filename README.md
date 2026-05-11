!Asked claude to make a first README based on the topic's description, will be updated and tailored to the actual work when possible (basically ignore for now although it contains the premise)

# Comparative Genomics of the Reptilian Vomeronasal Organ

Bachelor's thesis project. Comparative analysis of the genetic repertoire driving chemosensory ecology across reptiles, focused on the vomeronasal organ (VNO) and its core gene families.

## Question

Do differences in VNO-associated gene repertoires (V1R, V2R, FPR) and the canonical signaling gene TRPC2 explain ecological differences in chemosensory reliance across reptiles?

## Hypotheses (operationalized — fill in once chemosensory reliance trait is defined)

- **H1.** Species with high chemosensory reliance show expanded V1R repertoires relative to low-reliance species, after controlling for phylogeny (PGLS).
- **H2.** TRPC2 shows signatures of relaxed purifying selection (or pseudogenization) in low-reliance lineages (RELAX, branch-model dN/dS).
- **H3.** V2R / FPR repertoires (stretch analyses) follow the same pattern as V1R.

## Species

~20 reptiles spanning Squamata (snakes + lizards), Testudines, Crocodylia, and Rhynchocephalia. Snakes and varanid lizards anchor the high-reliance end; chameleons, crocodilians, and turtles anchor the low-reliance / VNO-reduced end. See `docs/species_table.md`.

## Project structure

```
.
├── README.md                  # this file
├── CLAUDE.md                  # project conventions for Claude Code
├── .gitignore
├── environment.yml            # base conda env
├── docs/
│   ├── methods.md             # planned methodology
│   ├── species_table.md       # species list with genome/annotation status
│   ├── gene_families.md       # background on V1R, V2R, FPR, TRPC2
│   └── decisions_log.md       # log of methodological decisions (ADR-lite)
├── data/
│   ├── README.md
│   ├── raw/                   # gitignored — genomes, annotations
│   ├── external/              # gitignored — reference HMMs, prior gene sets
│   └── metadata/
│       └── species.tsv        # canonical species metadata table
├── envs/                      # one conda env yaml per analysis stage
├── workflow/                  # Snakemake pipeline
│   ├── Snakefile
│   ├── config.yaml
│   ├── rules/
│   └── scripts/
├── analyses/                  # numbered, self-contained analysis dirs
│   ├── 01_genome_qc/
│   ├── 02_gene_mining/        # HMM-based identification
│   ├── 03_orthology/
│   ├── 04_alignment/
│   ├── 05_phylogeny/
│   ├── 06_selection/          # PAML, HyPhy, RELAX
│   └── 07_repertoire_evolution/
├── results/
│   ├── figures/
│   └── tables/
├── notebooks/                 # exploratory R / Jupyter
├── manuscript/
│   ├── chapters/
│   └── refs/
└── weekly_updates/
    └── template.md
```

## How to run

```bash
# in WSL Ubuntu
mamba env create -f environment.yml
mamba activate vno-reptiles
cd workflow
snakemake -n   # dry run
snakemake --cores 4 --use-conda
```

## Reproducibility rules

1. No data in git. Everything under `data/` is gitignored except `metadata/`.
2. Every analysis has its own conda env yaml under `envs/`.
3. Every methodological decision goes in `docs/decisions_log.md`.
4. Commit before and after every Claude Code session, with the prompt in the commit body.
5. Tool versions are pinned in env yamls. No `latest`.

## Status

See `weekly_updates/` for the running log.

# V2R search query

`v2r_query_balanced.faa` — the frozen query used for candidate discovery in every genome
(`pipeline/run_candidates.sh`, mmseqs2 search + miniprot models). 870 protein sequences:
526 RefSeq V2R models (`XM_` / `XP_`), 277 UniProt/TrEMBL entries and 67 sequences taken from genomic
loci, redundancy-reduced by clustering. The same file is used unchanged for every species.

[TODO Emilio: source species, clustering tool and identity threshold, date assembled]

# Pfam HMMs (`../hmm/`)

Used by `run_candidates.sh` and `triage_v2r.py` with `hmmsearch --cut_ga`:

| File | Domain | Version |
|---|---|---|
| `PF01094.hmm` | ANF_receptor (extracellular ligand-binding) | PF01094.35 |
| `PF00003.hmm` | 7tm_3 (class C GPCR transmembrane) | PF00003.29 |
| `PF07562.hmm` | NCD3G (cysteine-rich linker) | PF07562.21 |

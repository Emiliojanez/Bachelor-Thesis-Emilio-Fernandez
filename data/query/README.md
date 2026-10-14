# Seed sequences

Seeds must be curated manually before running the pipeline.

**Sources:**
- Python bivittatus RefSeq annotation (GCF_000186305.1) — primary snake reference
- Brykczynska et al. 2013 supplementary sequences — experimentally validated V2R/V1R loci
- Anolis carolinensis V2R sequences — lizard outgroup anchor

**Before building HMM profiles:**
Align each seed file with MAFFT `--localpair` (L-INS-i), then pass the alignment
to `hmmbuild`. Do not run the pipeline until both `v2r_seeds.faa` and `v1r_seeds.faa`
contain at least 5 sequences each and have been visually inspected in a alignment viewer.

# seeding
## V2R seeding
Uniprot sequences filtered for length 700-1000 aa
cd-hit -c 0.7 to remove redundancy

# hmmer build
hmmbuild with the alignment from the resulting protein sequences
visual check on the alignment beforehand

# hmmsearch
Test against the python genome:
How many hits out of the originals that were in the seed are found by the hmmer 170-175 would be a good result
hmmsearch \
    --cpu 8 \
    -E 1e-3 \
    --tblout results/hmmsearch_seeds_selftest.tbl \
    -o logs/hmmsearch_seeds_selftest.log \
    data/external/profiles/v2r.hmm \
    v2r_seeds_final.faa

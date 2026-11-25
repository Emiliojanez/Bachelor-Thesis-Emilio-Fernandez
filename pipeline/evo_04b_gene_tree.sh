#!/usr/bin/env bash
# evo_04b_gene_tree.sh — align the frozen V2R set with the class C outgroups and build the gene tree.
#
# Why:    one tree of all frozen proteins + outgroups shows 
#         (1) which proteins are V2Rs and
#         (2) which V2R clades are shared between species and which are species-specific.
# Reads:  evolution/01_frozen_set/v2r_intact_<version>.faa
#         evolution/04_gene_tree/outgroups.faa              (from evo_04a_outgroups.py)
#         evolution/04_gene_tree/references.faa             (from evo_04a_outgroups.py; known V2Rs)
# Writes: evolution/04_gene_tree/
#           tree_input.faa        frozen proteins + outgroups + reference V2Rs (IDs only in the headers)
#           tree_input.aln        MAFFT alignment
#           tree_input.trim.aln   alignment after trimAl
#           v2r_classC.nwk        FastTree tree (SH-like local supports on the branches)
#           versions.txt          tool versions and the exact commands
#           *.log                 tool logs
# Method: MAFFT --auto (picks FFT-NS-2 at this size; Katoh & Standley 2013, doi:10.1093/molbev/mst010)
#         trimAl -gappyout       (Capella-Gutierrez et al. 2009, doi:10.1093/bioinformatics/btp348)
#         FastTree -lg -gamma    (Price et al. 2010, doi:10.1371/journal.pone.0009490)
# Cost:   about 5,200 sequences; laptop-sized (a few GB of RAM). Expect well under two hours.
#
# Usage:  bash workflow/scripts/evo_04b_gene_tree.sh [version] [threads]
#         bash workflow/scripts/evo_04b_gene_tree.sh v1 8
set -euo pipefail

VERSION="${1:-v1}"
THREADS="${2:-4}"
BASE="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
FROZEN="$BASE/evolution/01_frozen_set/v2r_intact_${VERSION}.faa"
OUT="$BASE/evolution/04_gene_tree"
OUTGROUPS="$OUT/outgroups.faa"
REFERENCES="$OUT/references.faa"

for tool in mafft trimal FastTree; do
    command -v "$tool" >/dev/null || { echo "!! $tool not found: conda activate v2r-evolution"; exit 1; }
done
[[ -s "$FROZEN" ]]    || { echo "!! missing $FROZEN (run evo_01_freeze_set.py)"; exit 1; }
[[ -s "$OUTGROUPS" ]] || { echo "!! missing $OUTGROUPS (run evo_04a_outgroups.py)"; exit 1; }

# 1. input: keep only the ID in each header so every tool sees the same names
[[ -s "$REFERENCES" ]] || { echo "WARNING: no reference V2Rs ($REFERENCES empty): tree has no positive control"; touch "$REFERENCES"; }
cat "$FROZEN" "$OUTGROUPS" "$REFERENCES" | awk '/^>/{print $1; next} {print}' > "$OUT/tree_input.faa"
echo "sequences in tree input: $(grep -c '>' "$OUT/tree_input.faa")"

# 2. alignment
mafft --auto --thread "$THREADS" "$OUT/tree_input.faa" > "$OUT/tree_input.aln" 2> "$OUT/mafft.log"

# 3. trimming
trimal -in "$OUT/tree_input.aln" -out "$OUT/tree_input.trim.aln" -gappyout > "$OUT/trimal.log" 2>&1

# 4. tree
OMP_NUM_THREADS="$THREADS" FastTree -lg -gamma -log "$OUT/fasttree.log" \
    "$OUT/tree_input.trim.aln" > "$OUT/v2r_classC.nwk"

# 5. provenance
{
    echo "date: $(date -Iseconds)"
    echo "dataset: v2r_intact_${VERSION}.faa  md5 $(md5sum "$FROZEN" | cut -d' ' -f1)"
    echo "outgroups: md5 $(md5sum "$OUTGROUPS" | cut -d' ' -f1)"
    echo "mafft: $(mafft --version 2>&1 | head -1)   | mafft --auto"
    echo "trimal: $(trimal --version 2>&1 | grep -m1 -i trimal)   | trimal -gappyout"
    echo "FastTree: $(FastTree -expert 2>&1 | head -1)   | FastTree -lg -gamma"
} > "$OUT/versions.txt"

echo "done -> $OUT/v2r_classC.nwk"
echo "next: python workflow/scripts/evo_04c_classify_tree.py"
echo "      python workflow/scripts/evo_04d_paralog_identity.py"

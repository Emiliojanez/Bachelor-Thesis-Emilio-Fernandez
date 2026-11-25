#!/bin/bash
# run_candidates.sh <Genus_species>
# Generating candidate loci per organism with frozen parameters
# Based on mmseqs search and miniprot models
# Produces: loci.keep.bed, genes.bed (candidates), models, domain tables, <Species>_candidates.tsv
#

set -euo pipefail
SP="${1:?usage: run_candidates.sh <Genus_species>}"

# ---- paths (EDIT THESE ONCE) ----
ROOT="${ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)}"   # default: project root
GENOMES="$ROOT/data/raw"
QUERY="$ROOT/data/external/seeds/v2r_query_balanced.faa"
HMMDIR="${HMMDIR:-$ROOT/data/external/hmm}"
SCRIPTS="$ROOT/workflow/scripts"
OUTROOT="$ROOT/annotation/candidates"
export TMPDIR="$ROOT/tmp"; mkdir -p "$TMPDIR"

# Frozen parameters
SENS=7.5; EVAL=1e-5; MINID=0.3; SPLIT=6G       # mmseqs
OUTN=1000; OUTS=0.5                            # miniprot
MAXLEN=35000; FRAC=0.5                         # collapse

# Locating the input
d="$GENOMES/$SP"
GENOME="$d/genome.fa"; [ -f "$GENOME" ] || GENOME="$d/genome.fna"
[ -f "$GENOME" ] || { echo "!! no genome (genome.fa or genome.fna) in $d"; exit 1; }
OUT="$OUTROOT/$SP"; mkdir -p "$OUT"
echo "== $SP == genome: $GENOME"

# mmseqs search based on 870 sequence query -> Candidate loci
mmseqs createdb "$GENOME" "$OUT/genomeDB" >/dev/null
mmseqs createdb "$QUERY"  "$OUT/queryDB"  >/dev/null
mmseqs search  "$OUT/queryDB" "$OUT/genomeDB" "$OUT/resDB" "$TMPDIR/mm_$SP" \
   --search-type 2 -s $SENS -e $EVAL --min-seq-id $MINID --split-memory-limit $SPLIT >/dev/null
mmseqs convertalis "$OUT/queryDB" "$OUT/genomeDB" "$OUT/resDB" "$OUT/hits.m8" \
   --format-output "query,target,pident,alnlen,qstart,qend,tstart,tend,evalue,bits" >/dev/null
awk 'BEGIN{OFS="\t"} {s=($7<$8?$7:$8); e=($7>$8?$7:$8); print $2,s,e,$10}' "$OUT/hits.m8" \
   | sort -k1,1 -k2,2n > "$OUT/hits.bed"
bedtools merge -d 20000 -c 4 -o count,max -i "$OUT/hits.bed" | awk '$4>=3' > "$OUT/loci.keep.bed"

# Miniprot model generation
miniprot -t4 --gff --outn=$OUTN --outs=$OUTS "$GENOME" "$QUERY" > "$OUT/models.gff"
grep -v '^#' "$OUT/models.gff" > "$OUT/models_clean.gff"
awk -F'\t' '$3=="mRNA"{print $1"\t"$4-1"\t"$5"\t"$6"\t"$9"\t"$7}' "$OUT/models_clean.gff" \
   | sort -k1,1 -k2,2n > "$OUT/mrna.bed"

# Collapsing the models to reasonable candidates only based on length
python "$SCRIPTS/collapse_models.py" "$OUT/mrna.bed" --maxlen $MAXLEN --frac $FRAC > "$OUT/genes.bed"

# Translating the models and getting a preliminary sequence per loci
gffread "$OUT/models_clean.gff" -g "$GENOME" -y "$OUT/models_prot.faa" 2>/dev/null
samtools faidx "$GENOME"
hmmsearch --cut_ga --domtblout "$OUT/dom_7tm.tbl"   "$HMMDIR/PF00003.hmm" "$OUT/models_prot.faa" >/dev/null
hmmsearch --cut_ga --domtblout "$OUT/dom_anf.tbl"   "$HMMDIR/PF01094.hmm" "$OUT/models_prot.faa" >/dev/null
hmmsearch --cut_ga --domtblout "$OUT/dom_ncd3g.tbl" "$HMMDIR/PF07562.hmm" "$OUT/models_prot.faa" >/dev/null

# Domain aware candidates, generates a tsv
python "$SCRIPTS/build_candidates_tsv.py" "$SP" \
   "$OUT/genes.bed" "$OUT/models_clean.gff" "$OUT/models_prot.faa" \
   "$OUT/loci.keep.bed" "$GENOME.fai" \
   "$OUT/dom_7tm.tbl" "$OUT/dom_anf.tbl" "$OUT/dom_ncd3g.tbl" > "$OUT/${SP}_candidates.tsv"

rm -f "$OUT"/genomeDB* "$OUT"/queryDB* "$OUT"/resDB*
rm -rf "$TMPDIR/mm_$SP"
 

# Files meant for IGV visualization, generates readable input from messy inputs
{ echo "##gff-version 3"
  awk 'BEGIN{OFS="\t"} {s=($7<$8?$7:$8); e=($7>$8?$7:$8); print $2,s,e,$10}' "$OUT/hits.m8" \
   | sort -k1,1 -k2,2n | bedtools merge -d 0 -c 4 -o count,max -i - \
   | awk 'BEGIN{OFS="\t"}{print $1,"mmseqs","hit_region",$2+1,$3,$5,".",".","Name=n"$4";maxbits="$5}'
} > "$OUT/mmseqs_merged.gff3"
{ echo "##gff-version 3"
  awk -F'\t' '$3=="CDS"{print $1"\t"($4-1)"\t"$5"\t.\t.\t"$7}' "$OUT/models_clean.gff" \
   | sort -k1,1 -k2,2n | bedtools merge -s -c 6,6 -o distinct,count -i - \
   | awk 'BEGIN{OFS="\t"}{print $1,"models","exon",$2+1,$3,".",$4,".","Name=n"$5}'
} > "$OUT/exons_merged.gff3"
 

# Cleanup of messy mmseq intermediates.
rm -f "$OUT"/genomeDB* "$OUT"/queryDB* "$OUT"/resDB*
rm -rf "$TMPDIR/mm_$SP"
 
echo "[$SP] candidates: $(( $(wc -l < "$OUT/${SP}_candidates.tsv") - 1 ))  -> $OUT/${SP}_candidates.tsv"
echo "[$SP] candidates: $(( $(wc -l < "$OUT/${SP}_candidates.tsv") - 1 ))  -> $OUT/${SP}_candidates.tsv"


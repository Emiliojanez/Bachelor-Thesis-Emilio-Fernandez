#!/usr/bin/env python3
"""
collapse_models.py — resolve redundant miniprot models into one model per gene.

With --outn high, each gene is hit by many query proteins -> many overlapping
models. Two artifacts to handle:
  (a) redundancy: many models per gene  -> greedy score-ranked selection.
  (b) chimeras: miniprot chains across adjacent tandem paralogs into one long,
      high-scoring model that swallows several genes -> drop with --maxlen.

Rule (explainable for your methods section):
  1. Drop models longer than --maxlen (chimeric multi-gene alignments).
  2. Sort remaining models by score, highest first.
  3. Keep a model only if it does NOT reciprocally overlap an already-kept,
     higher-scoring model on the same strand by more than --frac of the shorter
     model. Each kept model = one gene; tandem neighbours survive.

Input : mrna.bed  (chrom  start  end  score  attr  strand)
Usage : python collapse_models.py mrna.bed --maxlen 35000 --frac 0.5 > genes.bed
"""
import sys, argparse

ap = argparse.ArgumentParser()
ap.add_argument("bed")
ap.add_argument("--frac", type=float, default=0.5,
                help="max reciprocal overlap (fraction of shorter model) before a model "
                     "is treated as redundant with a kept one (default 0.5)")
ap.add_argument("--maxlen", type=int, default=0,
                help="drop models longer than this many bp before selection "
                     "(0 = off; set to ~1.5x your longest real V2R gene)")
args = ap.parse_args()

rows, dropped_len = [], 0
for line in open(args.bed):
    if not line.strip():
        continue
    f = line.rstrip("\n").split("\t")
    chrom, start, end, score, attr, strand = f[0], int(f[1]), int(f[2]), float(f[3]), f[4], f[5]
    if args.maxlen and (end - start) > args.maxlen:
        dropped_len += 1
        continue
    rows.append([chrom, start, end, score, strand, attr])

rows.sort(key=lambda r: -r[3])

def recip_overlap(a, b):
    s, e = max(a[1], b[1]), min(a[2], b[2])
    inter = max(0, e - s)
    return 0.0 if inter == 0 else inter / min(a[2] - a[1], b[2] - b[1])

kept = []
for r in rows:
    if all(not (r[0] == k[0] and r[4] == k[4] and recip_overlap(r, k) > args.frac) for k in kept):
        kept.append(r)

kept.sort(key=lambda r: (r[0], r[1]))
# proper BED6: chrom  start  end  UNIQUE_name  score  strand
# (unique name in col4 stops Geneious from merging same-named features into one long bar)
for i, r in enumerate(kept, 1):
    print(f"{r[0]}\t{r[1]}\t{r[2]}\tcand_{i:05d}\t{r[3]:.0f}\t{r[4]}")

sys.stderr.write(f"[INFO] dropped {dropped_len} models > {args.maxlen}bp; "
                 f"{len(rows)} models -> {len(kept)} gene candidates\n")
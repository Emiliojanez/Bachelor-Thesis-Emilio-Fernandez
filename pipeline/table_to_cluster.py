#!/usr/bin/env python3
"""
table_to_cluster.py — convert a Geneious annotation-table export
(columns: Name, Minimum, Maximum, Length, Direction) for ONE species into
cluster_features.tsv rows for plot_cluster_synteny.py.

KEEPS EVERY feature in the table (no filtering, no candidates-TSV join):
  - cand_*  -> type "V2R", status "intact"
  - any other feature -> a gene arrow whose 'type' is its own name
    (in the plot: recognised flanks are coloured, all other neighbourhood
     genes are drawn grey with their name, for genomic context).

Usage:
    printf 'species\tstart\tend\tstrand\ttype\tstatus\n' > cluster_features.tsv
    python table_to_cluster.py Anolis_carolinensis Anolis_annotation_table.tsv >> cluster_features.tsv
    python table_to_cluster.py Thamnophis_elegans   Thamnophis_table.tsv        >> cluster_features.tsv
    # ...Furcifer, Pogona
    python plot_cluster_synteny.py cluster_features.tsv
"""
import sys, csv

sp    = sys.argv[1]
table = sys.argv[2]

def strand(d):
    return "+" if str(d).lower().startswith("f") else "-"

rows = []
with open(table, newline="") as fh:
    rd = csv.DictReader(fh, delimiter="\t")
    for r in rd:
        nm = r["Name"].strip()
        s, e, st = int(r["Minimum"]), int(r["Maximum"]), strand(r["Direction"])
        if nm.lower().startswith("cand_"):
            rows.append((sp, s, e, st, "V2R", "intact"))
        else:
            rows.append((sp, s, e, st, nm, "."))       # keep the gene; type = its name

rows.sort(key=lambda x: x[1])
for x in rows:
    print("\t".join(map(str, x)))

n_v2r = sum(1 for x in rows if x[4] == "V2R")
sys.stderr.write("[%s] %d features kept: %d V2R + %d other genes\n" % (
    sp, len(rows), n_v2r, len(rows) - n_v2r))
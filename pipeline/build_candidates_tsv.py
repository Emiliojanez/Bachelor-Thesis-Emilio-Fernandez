#!/usr/bin/env python3
"""
build_candidate_tsv.py  -  assemble the domain-aware, coordinate-keyed candidate TSV.

For each collapsed candidate locus (genes.bed) it picks the longest overlapping
miniprot model as representative and reports: coordinates (the stable key),
scaffold type (placed/unplaced by length), mmseqs hit stats, and domain content
(n_7tm = gene counter, ANF, NCD3G) + ORF flags. Empty curation columns are left
for you to fill by hand.

Usage:
  build_candidate_tsv.py SPECIES genes.bed models_clean.gff models_prot.faa \
      loci.keep.bed genome.fa.fai dom_7tm.tbl dom_anf.tbl dom_ncd3g.tbl  > SPECIES_candidates.tsv
"""
import sys, re
from collections import defaultdict, Counter

SP, GENES, GFF, PROT, LOCI, FAI, D7, DANF, DNCD = sys.argv[1:10]
PLACED_MIN = 10_000_000   # scaffolds >= 10 Mb counted as chromosome-scale ("placed")

def read_fasta(p):
    n=None; s=[]
    for ln in open(p):
        if ln.startswith(">"):
            if n is not None: yield n,"".join(s)
            n=ln[1:].split()[0]; s=[]
        else: s.append(ln.strip())
    if n is not None: yield n,"".join(s)

def dom_counts(p):
    c=Counter()
    try:
        for ln in open(p):
            if not ln.startswith("#") and ln.strip(): c[ln.split()[0]]+=1
    except FileNotFoundError: pass
    return c

# scaffold lengths -> placed/unplaced
scaf_len={}
for ln in open(FAI):
    f=ln.split("\t"); scaf_len[f[0]]=int(f[1])

# model coords from GFF mRNA lines
mcoord={}
for ln in open(GFF):
    if ln.startswith("#"): continue
    f=ln.rstrip("\n").split("\t")
    if len(f)<9 or f[2]!="mRNA": continue
    m=re.search(r'ID=([^;]+)',f[8])
    if m: mcoord[m.group(1)]=(f[0],int(f[3]),int(f[4]))

seq=dict(read_fasta(PROT))
n7=dom_counts(D7); anf=dom_counts(DANF); ncd=dom_counts(DNCD)

# models grouped by chrom for overlap
bychrom=defaultdict(list)
for mid,(c,s,e) in mcoord.items():
    if mid in seq: bychrom[c].append((s,e,mid))

# loci (n_hits,max_bits) grouped by chrom
loci=defaultdict(list)
for ln in open(LOCI):
    f=ln.rstrip("\n").split("\t")
    if len(f)>=5: loci[f[0]].append((int(f[1]),int(f[2]),f[3],f[4]))

def orf_flag(sq):
    m = sq[:1]=="M"
    body = sq[:-1] if sq[-1:] in "*." else sq
    return ("stop" if ("*" in body or "." in body) else ("M.." if m else ".."))

cands=[]
for ln in open(GENES):
    f=ln.rstrip("\n").split("\t")
    if len(f)<3: continue
    c,s,e = f[0],int(f[1]),int(f[2])
    strand = f[5] if len(f)>5 else "."
    # representative model = longest overlapping
    rep=None
    for (ms,me,mid) in bychrom.get(c,[]):
        if me>s and ms<e:
            L=len(seq[mid])
            if rep is None or L>rep[1]: rep=(mid,L)
    # mmseqs stats from overlapping locus
    nh=mb=0
    for (ls,le,h,b) in loci.get(c,[]):
        if le>s and ls<e:
            nh=max(nh,int(h)); mb=max(mb,int(float(b)))
    cands.append([c,s,e,strand,rep,nh,mb])

cands.sort(key=lambda x:(x[0],x[1]))
cols=["candidate_id","scaffold","start","end","strand","scaffold_type",
      "n_hits","max_bits","rep_model","length","n_7tm","ANF","NCD3G","orf",
      "category","source","checked","notes"]
print("\t".join(cols))
for i,(c,s,e,strand,rep,nh,mb) in enumerate(cands,1):
    cid=f"{SP}_cand_{i:04d}"
    stype = "placed" if scaf_len.get(c,0)>=PLACED_MIN else "unplaced"
    if rep:
        mid,L=rep; row=[str(L),str(n7.get(mid,0)),
                        "Y" if mid in anf else "N","Y" if mid in ncd else "N",
                        orf_flag(seq[mid])]
    else:
        mid="-"; row=["0","0","N","N","-"]
    print("\t".join([cid,c,str(s),str(e),strand,stype,str(nh),str(mb),
                     mid]+row+["","","",""]))
sys.stderr.write(f"[{SP}] {len(cands)} candidates written\n")
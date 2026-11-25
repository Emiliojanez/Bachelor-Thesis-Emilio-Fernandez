#!/usr/bin/env python3
"""
finalize.py — build the final intact V2R set of one species.

One protein per intact gene. Genes are identified by candidate number, so a gene
found both automatically and by hand is counted once.

Which genes:
  - every locus you called "intact" in the review sheet (curation_log.tsv)
  - plus every automatic intact protein (v2r_intact_trusted.faa = triage PASS +
    5'-fixed), unless you reviewed that locus and called it something else.
    Your call always wins.

Which protein for each gene (first available):
  your IGV/Geneious extraction > 5'-fixed > triage PASS > Stage-1 output
  In the header every non-manual protein is labelled src=skill/trusted. The name is
  historical: it means "automatic" (triage PASS or 5'-fixed), no skill is involved.

QC: excluded only if there is no protein or it has an internal stop.
No M and length outside 400-1100 aa are recorded as flags, not excluded.

Outputs -> triage/
  <Species>_v2r_final.faa   >cand_N scaffold:start-end(strand) src=IGV|skill/trusted
                            (coordinates = candidate span from genes.bed, not exons)
  finalize_report.tsv       one row per gene: source, QC result

Usage:
  python finalize.py <Species> --sheet .../triage/curation_log.tsv --igv <extractions.faa>
"""
import argparse, csv, glob, os, re
from pathlib import Path
from collections import Counter

ap = argparse.ArgumentParser()
ap.add_argument("species")
ap.add_argument("--base", default=str(Path(__file__).resolve().parents[2]))   # project root
ap.add_argument("--sheet", default=None)
ap.add_argument("--igv", default=None, help="FASTA of your IGV-extracted proteins; headers carry cand number or locus_id")
a = ap.parse_args()

SP = a.species
FIN, CAND = f"{a.base}/annotation/finals/{SP}", f"{a.base}/annotation/candidates/{SP}"
TDIR = f"{FIN}/triage"
sheet = a.sheet or f"{TDIR}/todo_done.tsv"

def read_fasta(p):
    d = {}; h = None; s = []
    for ln in open(p):
        if ln.startswith(">"):
            if h: d[h] = "".join(s)
            h = ln[1:].split()[0]; s = []
        else: s.append(ln.strip())
    if h: d[h] = "".join(s)
    return d

def ncand(c):
    """Reduce every way a candidate is written to one form: cand_N (+ _2 for the
    second gene of a split chimera).
       cand_00208, Heloderma_suspectum_cand_0208, protein208 -> cand_208
    The Geneious form works only because proteins were named proteinN with
    N = candidate number.
    """
    c = c or ""
    m = re.search(r"cand_0*(\d+)(_\d+)?", c)            # cand_00208 -> cand_208 ; cand_00207_2 -> cand_207_2 (chimera split)
    if m: return f"cand_{int(m.group(1))}{m.group(2) or ''}"
    m = re.search(r"protein_?0*(\d+)(_\d+)?", c)        # Geneious proteinXX (XX = candidate no.) ; protein207_2 -> cand_207_2
    if m: return f"cand_{int(m.group(1))}{m.group(2) or ''}"
    return None

# model sequences by locus_id
seq = {}
for p in ([f"{TDIR}/v2r_intact_trusted.faa"] + sorted(glob.glob(f"{FIN}/*intact*batch*.faa"))
          + [f"{FIN}/v2r_fragments.faa", f"{FIN}/v2r_pseudogenes_final.faa", f"{TDIR}/_all_proteins.faa"]):
    if os.path.exists(p):
        for k, v in read_fasta(p).items(): seq.setdefault(k, v)
if os.path.exists(f"{TDIR}/v2r_5prime_fixed.faa"):
    seq.update(read_fasta(f"{TDIR}/v2r_5prime_fixed.faa"))

# IGV extractions, indexed by candidate and locus_id
igv = {}
if a.igv and os.path.exists(a.igv):
    for k, v in read_fasta(a.igv).items():
        igv[k] = v
        nc = ncand(k)
        if nc: igv[nc] = v

# candidate <-> coords (genes.bed) and locus -> candidate (triage.tsv) 
coord = {}
for ln in open(f"{CAND}/genes.bed"):
    f = ln.rstrip("\n").split("\t")
    if len(f) >= 4 and ncand(f[3]): coord[ncand(f[3])] = (f[0], f[1], f[2], f[5] if len(f) > 5 else ".")
loc2cand = {}
tri = f"{TDIR}/triage.tsv"
if os.path.exists(tri):
    for r in csv.DictReader(open(tri), delimiter="\t"):
        loc2cand[r["locus_id"]] = ncand(r.get("cands", "").split(";")[0])

# intact genes keyed by candidate, parsing the sheet
lines = open(sheet, encoding="utf-8").read().replace("\r", "").split("\n")
hdr = lines[0].split("\t"); ix = lambda n: hdr.index(n) if n in hdr else -1
iL, iC, iF = ix("locus_id"), ix("cands"), ix("final_call")
genes = {}    # key(cand or locus) -> dict(locus, cand, in_sheet)
demoted = set()   # keys the human explicitly reviewed as NOT intact -> override auto-PASS
def put(key, locus, cand, in_sheet):
    if key not in genes:
        genes[key] = {"locus": locus, "cand": cand, "in_sheet": in_sheet}

for ln in lines[1:]:
    if not ln.strip(): continue
    f = ln.split("\t")
    if len(f) <= iF or not f[iL].strip(): continue
    call = f[iF].strip().lower()
    locus = f[iL].strip(); cand = ncand(f[iC]) if iC >= 0 else None
    if call == "intact":
        put(cand or locus, locus, cand, True)
    elif call in ("fragment", "pseudogene", "artifact"):
        demoted.add(cand or locus); demoted.add(locus)

# add trusted PASS/5'-fix loci not already present | Human always demotes auto-PASS
for k in read_fasta(f"{TDIR}/v2r_intact_trusted.faa"):
    cand = loc2cand.get(k)
    if (cand or k) in genes or (cand or k) in demoted or k in demoted:
        continue
    put(cand or k, k, cand, False)

# source + QC every gene
def qc(p):
    # hard exclude only real defects; length/no-M are non-fatal flags (InterPro-confirmed genes kept)
    if not p: return "no-seq"
    c = p.rstrip("*")
    if "*" in c: return "internal-stop"
    flags = []
    if c[:1] != "M": flags.append("no-Mstart")
    if not (400 <= len(c) <= 1100): flags.append(f"len={len(c)}")
    return "ok" if not flags else "flag:" + ";".join(flags)

final, report = [], []
for key, g in genes.items():
    cand, locus = g["cand"], g["locus"]
    prot = igv.get(cand) or igv.get(locus)
    src = "IGV" if prot else None
    if not prot:
        prot = seq.get(locus); src = "skill/trusted"
    st = qc(prot)
    report.append((key, locus, "yes" if g["in_sheet"] else "no", src or "-", st))
    if st == "ok" or st.startswith("flag:"):          # include ok + flagged (outliers/no-M)
        final.append((key, locus, cand, prot, src))

with open(f"{TDIR}/{SP}_v2r_final.faa", "w") as fh:
    for key, locus, cand, prot, src in final:
        co = coord.get(cand or "") or coord.get(re.sub(r"_\d+$", "", cand or ""))  # chimera _N inherits parent-locus coords
        loc = f"{co[0]}:{co[1]}-{co[2]}({co[3]})" if co else locus
        fh.write(f">{key} {loc} src={src}\n{prot.rstrip('*')}\n")
with open(f"{TDIR}/finalize_report.tsv", "w") as fh:
    fh.write("gene\tlocus_id\tin_sheet\tsource\tqc\n")
    for r in report: fh.write("\t".join(map(str, r)) + "\n")

excluded = [(k, l, st) for (k, l, ins, src, st) in report if st in ("no-seq", "internal-stop")]
flagged  = [(k, st) for (k, l, ins, src, st) in report if st.startswith("flag:")]
srcs = Counter(src for (_, _, _, src, st) in report if st == "ok" or st.startswith("flag:"))
print(f"=== {SP} finalize ===")
print(f"unique intact genes (deduped by candidate): {len(genes)}")
print(f"proteins written to final set: {len(final)}  -> {TDIR}/{SP}_v2r_final.faa")
print(f"  provenance: {dict(srcs)}   (IGV = your manual, skill/trusted = auto)")
print(f"  of which flagged (kept, trim later if needed): {len(flagged)}  "
      f"[{Counter(s.replace('flag:','').split(';')[0].split('=')[0] for _, s in flagged)}]")
print(f"excluded (no usable protein): {len(excluded)}  {[(k,st) for k,l,st in excluded]}")
print(f"audit table -> {TDIR}/finalize_report.tsv")

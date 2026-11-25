#!/usr/bin/env python3
"""
fix_5prime.py — recover missing start codons.

Many miniprot models begin a few codons after the real start, so the protein has
no M. For INSPECT loci that have both domains but no M, this script reads up to
--window nt (180 = 60 aa) upstream of the model's first codon, in the same frame.
It takes the most upstream ATG with no stop codon between it and the model and
prepends that stretch to the stored protein. Accepted only if the result is
750-950 aa.

It never reads downstream and never crosses an intron: a stop before any ATG
leaves the locus in INSPECT for manual curation.

Run --validate N first: it rebuilds N PASS proteins from genome + GFF and checks
that they match the stored ones, i.e. that the frame handling is right.

Outputs -> triage/v2r_5prime_fixed.faa, triage/fix5_report.tsv
Next:   promote_5prime.py adds the fixed proteins to the trusted set.
"""
import argparse, csv, os, re, sys
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("species")
ap.add_argument("--base", default=str(Path(__file__).resolve().parents[2]))   # project root
ap.add_argument("--window", type=int, default=180, help="max upstream nt to search (multiple of 3)")
ap.add_argument("--minlen", type=int, default=750)
ap.add_argument("--maxlen", type=int, default=950)
ap.add_argument("--validate", type=int, default=0, help="reconstruct N PASS proteins and compare, then exit")
a = ap.parse_args()

SP = a.species
CAND = f"{a.base}/annotation/candidates/{SP}"
TDIR = f"{a.base}/annotation/finals/{SP}/triage"
GFF  = f"{CAND}/models_clean.gff"
GENDIR = f"{a.base}/data/raw/{SP}"
gfa = next((f"{GENDIR}/{x}" for x in os.listdir(GENDIR) if x.endswith((".fna", ".fa")) and not x.endswith(".fai")), None)
if not gfa or not os.path.exists(gfa + ".fai"):
    sys.exit(f"!! need genome .fna + .fai in {GENDIR}")

# Genome access
def load_fai(p):
    fai = {}
    for ln in open(p):
        n, length, off, lb, lw = ln.split()[:5]
        fai[n] = (int(length), int(off), int(lb), int(lw))
    return fai

class Genome:
    def __init__(self, fa):
        self.fh = open(fa, "rb")
        self.fai = load_fai(fa + ".fai")
    def fetch(self, name, s, e):                      # 1-based inclusive
        length, off, lb, lw = self.fai[name]
        s = max(1, s); e = min(length, e)
        if e < s: return ""
        sb = off + (s - 1) // lb * lw + (s - 1) % lb
        eb = off + (e - 1) // lb * lw + (e - 1) % lb + 1
        self.fh.seek(sb)
        return self.fh.read(eb - sb).decode().replace("\n", "").replace("\r", "").upper()

COMP = str.maketrans("ACGTNacgtn", "TGCANtgcan")
def rc(s): return s.translate(COMP)[::-1]
_bases = "TCAG"
_aa = "FFLLSSSSYY**CC*WLLLLPPPPHHQQRRRRIIIMTTTTNNKKSSRRVVVVAAAADDEEGGGG"
CODON = {a1 + b + c: _aa[i * 16 + j * 4 + k]
         for i, a1 in enumerate(_bases) for j, b in enumerate(_bases) for k, c in enumerate(_bases)}
def translate(nt):
    return "".join(CODON.get(nt[i:i+3], "X") for i in range(0, len(nt) - 2, 3))

# parsing the wanted models (gff)
def parse_models(gff, wanted):
    m = {}
    for ln in open(gff):
        if "\tCDS\t" not in ln and "\tmRNA\t" not in ln: continue
        f = ln.rstrip("\n").split("\t")
        if f[2] == "mRNA":
            mid = re.search(r"ID=([^;]+)", f[8])
            if mid and mid.group(1) in wanted:
                m.setdefault(mid.group(1), {"scaf": f[0], "strand": f[6], "cds": []})
        elif f[2] == "CDS":
            pid = re.search(r"Parent=([^;]+)", f[8])
            if pid and pid.group(1) in wanted:
                d = m.setdefault(pid.group(1), {"scaf": f[0], "strand": f[6], "cds": []})
                d["cds"].append((int(f[3]), int(f[4]), int(f[7]) if f[7] in ("0","1","2") else 0))
    return m

def cds_in_coding_order(model):
    cds = sorted(model["cds"])
    return cds if model["strand"] == "+" else list(reversed(cds))

def coding_seq(g, model):
    cds = cds_in_coding_order(model)
    if model["strand"] == "+":
        seq = "".join(g.fetch(model["scaf"], s, e) for s, e, _ in cds)
    else:
        seq = "".join(rc(g.fetch(model["scaf"], s, e)) for s, e, _ in cds)
    phase = cds[0][2]
    return seq[phase:]

def upstream_seq(g, model, window):
    """Up to `window` nt just before the model's first codon, in gene orientation.

    First codon = first exon start + phase ('+' strand), or first exon end - phase
    ('-' strand). Returns (sequence, genomic position of that first codon).
    """
    cds = cds_in_coding_order(model)
    if model["strand"] == "+":
        start = cds[0][0] + cds[0][2]                 # genomic 1-based translation start
        return g.fetch(model["scaf"], start - window, start - 1), start
    else:
        start = cds[0][1] - cds[0][2]
        return rc(g.fetch(model["scaf"], start + 1, start + window)), start

# Loading triage and stored proteins

tri = list(csv.DictReader(open(f"{TDIR}/triage.tsv"), delimiter="\t"))
prot = {}
apath = f"{TDIR}/_all_proteins.faa"
if os.path.exists(apath):
    h = None; s = []
    for ln in open(apath):
        if ln.startswith(">"):
            if h: prot[h] = "".join(s)
            h = ln[1:].split()[0]; s = []
        else: s.append(ln.strip())
    if h: prot[h] = "".join(s)

g = Genome(gfa)

# Validating mode
if a.validate:
    pass_rows = [r for r in tri if r["bucket"] == "PASS" and r["model_id"]][:a.validate]
    models = parse_models(GFF, {r["model_id"] for r in pass_rows})
    ok = bad = 0
    for r in pass_rows:
        m = models.get(r["model_id"])
        if not m or not m["cds"]: continue
        recon = translate(coding_seq(g, m)).rstrip("*")
        stored = prot.get(r["locus_id"], "").rstrip("*")
        if recon == stored: ok += 1
        elif bad < 5:
            bad += 1
            print(f"  MISMATCH {r['locus_id']} recon_len={len(recon)} stored_len={len(stored)}")
            print(f"    recon : {recon[:40]}")
            print(f"    stored: {stored[:40]}")
    print(f"\nvalidate: {ok} exact matches of {len(pass_rows)} PASS models "
          f"({'FRAME OK' if ok==len(pass_rows) else 'CHECK MISMATCHES'})")
    sys.exit(0)

# Targets: INSPECT loci whose reason contains "no M-start" (text written by triage_v2r.py)
# with one 7tm_3 and an ANF. Values are strings because they come from a TSV.
targets = [r for r in tri if r["bucket"] == "INSPECT" and "no M-start" in r["reason"]
           and r["n_7TM"] == "1" and (r["n_ANF"].isdigit() and int(r["n_ANF"]) >= 1)]
models = parse_models(GFF, {r["model_id"] for r in targets if r["model_id"]})

fixed, report = [], []

# Scan from the far end towards the model. The first ATG whose stretch up to
# the model has no stop is the most upstream possible start. If it makes the
# protein too long, try the next ATG closer in.
for r in targets:
    m = models.get(r["model_id"])
    if not m or not m["cds"]:
        report.append((r["locus_id"], r["cands"], "residual", "no model/CDS", "", "")); continue
    stored = prot.get(r["locus_id"], "").rstrip("*")
    if not stored:
        report.append((r["locus_id"], r["cands"], "residual", "no stored protein", "", "")); continue
    if "*" in stored:
        report.append((r["locus_id"], r["cands"], "residual", "internal stop in stored protein", "", "")); continue
    up, tstart = upstream_seq(g, m, a.window - (a.window % 3))
    up = up[len(up) % 3:]                               # keep reading frame (trim from 5' end)
    best = None
    for i in range(0, len(up), 3):
        if up[i:i+3] != "ATG": continue
        ext = translate(up[i:])
        if "*" in ext: continue                        # stop in the recovered N-term -> reject (would cross an intron)
        newp = ext + stored                            # prepend recovered N-term to the EXACT stored protein
        if a.minlen <= len(newp) <= a.maxlen:
            best = (i, ext, newp); break               # most-upstream clean, full-length start
    if not best:
        report.append((r["locus_id"], r["cands"], "residual", "no clean upstream ATG in window", "", ""))
        continue
    i, ext, p = best
    added_nt = len(up) - i
    new_start = tstart - added_nt if m["strand"] == "+" else tstart + added_nt
    hdr = f"{r['locus_id']} {m['scaf']}:{new_start}({m['strand']}) model={r['model_id']} len={len(p)}aa 5pfix=+{added_nt//3}aa"
    fixed.append((hdr, p))
    report.append((r["locus_id"], r["cands"], "FIXED", f"+{added_nt//3}aa -> {len(p)}aa", str(new_start), r["model_id"]))

with open(f"{TDIR}/v2r_5prime_fixed.faa", "w") as fh:
    for h, p in fixed:
        fh.write(f">{h}\n{p}\n")
with open(f"{TDIR}/fix5_report.tsv", "w") as fh:
    fh.write("locus_id\tcands\tresult\tdetail\tnew_start\tmodel_id\n")
    for row in report:
        fh.write("\t".join(row) + "\n")

nfix = sum(1 for _, _, r_, *_ in report if r_ == "FIXED")
print(f"targets (arch-ok no-M): {len(targets)}")
print(f"  FIXED (clean upstream ATG, full-length M-ORF): {nfix}")
print(f"  residual (stay INSPECT): {len(targets) - nfix}")
print(f"  -> {TDIR}/v2r_5prime_fixed.faa  +  fix5_report.tsv")

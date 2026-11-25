#!/usr/bin/env python3
"""
Reconciling the output that render_loci.py generated, OVERRIDE the buckets predicted with
a data-driven verdict.

For every locus (intact + fragments + pseudogenes) it runs:
  * domain architecture  — ANF/VFT (PF01094) + exactly one 7tm_3 (PF00003) via
    hmmsearch on the ACTUAL output protein (re-run, not the stale dom_*.tbl);
    >=2 7TM = chimera, missing either = not a real V2R
  * ORF integrity        — M-start, no internal stop
  * length window        — default 750-950 aa
and assigns:
  PASS     clean two-domain single-7TM ORF -> reliable intact, no eyes needed
  INSPECT  the only manual worklist: suspect "intact" (short/long/missing domain/
           chimera) OR rescueable "pseudogene" (full arch + few stops)
  FAIL     no architecture / many stops -> pseudogene/fragment/artifact

It also reconciles against the ORIGINAL candidates TSV, and prints an automatized-label
vs verdict discrepancy table so you know how far you'd be trusting the automatic counts.

Inputs (per species):
  annotation/finals/<Species>/     *intact*batch*.tsv/.faa, *fragment*.tsv/.faa,
                                    *pseudogene*.tsv/.faa
  annotation/candidates/<Species>/  models_clean.gff, <Species>_candidates.tsv
  <hmmdir>/PF00003.hmm PF01094.hmm PF07562.hmm

Outputs -> annotation/finals/<Species>/triage/:
  triage.tsv  v2r_intact_clean.faa  inspect.tsv  inspect.gff  summary.txt

Usage:
  python triage_v2r.py Eublepharis_macularius \
    --base /mnt/c/Users/emili/Desktop/prakt_arbeit \
    --hmmdir /home/fernandezschmutz/prakt_arbeit/hmm
"""
import argparse, glob, os, re, subprocess, sys
from collections import defaultdict, Counter

ap = argparse.ArgumentParser()
ap.add_argument("species")
ap.add_argument("--base", default="/mnt/c/Users/emili/Desktop/prakt_arbeit")
ap.add_argument("--hmmdir", default=os.path.expanduser("~/prakt_arbeit/hmm"))
ap.add_argument("--minlen", type=int, default=750)
ap.add_argument("--maxlen", type=int, default=950)
ap.add_argument("--rescue_max_stops", type=int, default=2)
ap.add_argument("--skip_hmm", action="store_true",
                help="reuse existing triage/dom_*.domtbl instead of re-running hmmsearch")
args = ap.parse_args()

sp   = args.species
FIN  = f"{args.base}/annotation/finals/{sp}"
CAND = f"{args.base}/annotation/candidates/{sp}"
OUT  = f"{FIN}/triage"
os.makedirs(OUT, exist_ok=True)
HMMS = {"7TM": "PF00003.hmm", "ANF": "PF01094.hmm", "NCD3G": "PF07562.hmm"}
CAND_RE = re.compile(r"cand_\d+")

def read_fasta(path):
    recs, h, s = {}, None, []
    for ln in open(path):
        if ln.startswith(">"):
            if h: recs[h] = "".join(s)
            h = ln[1:].split()[0]; s = []
        else:
            s.append(ln.strip())
    if h: recs[h] = "".join(s)
    return recs

def read_tsv(path):
    with open(path) as fh:
        hdr = fh.readline().rstrip("\n").split("\t")
        return [dict(zip(hdr, ln.rstrip("\n").split("\t"))) for ln in fh if ln.strip()]


def merge_count(intervals):
    """Count separate regions of one domain on a protein.

    Overlapping hits are merged first, so one 7tm_3 split into two hits still
    counts as one. Two separate 7tm_3 regions = two genes fused into one model.
    """
    if not intervals: return 0
    iv = sorted(intervals); out = [list(iv[0])]
    for a, b in iv[1:]:
        if a <= out[-1][1]: out[-1][1] = max(out[-1][1], b)
        else: out.append([a, b])
    return len(out)

# Ingesting the render_loci.py buckets
loci, seqs = {}, {}
def ingest(pattern, label):
    for tsv in sorted(glob.glob(f"{FIN}/{pattern}.tsv")):
        for r in read_tsv(tsv):
            r["automatic_label"] = label
            loci[r["locus_id"]] = r
    for fa in sorted(glob.glob(f"{FIN}/{pattern}.faa")):
        seqs.update(read_fasta(fa))
ingest("*intact*batch*", "intact")
ingest("*fragment*",     "fragment")
ingest("*pseudogene*",   "pseudogene")
if not loci:
    sys.exit(f"!! no automatic TSVs found under {FIN} (looked for *intact*batch*/*fragment*/*pseudogene*)")

# Domain architechture check on the protein sequence
combined = f"{OUT}/_all_proteins.faa"
with open(combined, "w") as fh:
    for lid in loci:
        if lid in seqs:
            fh.write(f">{lid}\n{seqs[lid]}\n")

domcount = defaultdict(lambda: {"7TM": 0, "ANF": 0, "NCD3G": 0})
for dom, hmm in HMMS.items():
    tbl = f"{OUT}/dom_{dom}.domtbl"
    if not args.skip_hmm:
        hmm_path = f"{args.hmmdir}/{hmm}"
        if not os.path.exists(hmm_path):
            sys.exit(f"!! HMM not found: {hmm_path} (set --hmmdir)")
        subprocess.run(["hmmsearch", "--cut_ga", "--domtblout", tbl, hmm_path, combined],
                       stdout=subprocess.DEVNULL, check=True)
    hits = defaultdict(list)
    if os.path.exists(tbl):
        for ln in open(tbl):
            if ln.startswith("#"): continue
            f = ln.split()
            if len(f) < 21: continue
            hits[f[0]].append((int(f[19]), int(f[20])))     # env coords
    for tgt, iv in hits.items():
        domcount[tgt][dom] = merge_count(iv)

# Verdicts.
#   1  full arch, length ok, no stop, M          -> intact             PASS
#   2  same, but no M                            -> 5prime_incomplete  INSPECT
#   3  two or more 7tm_3                         -> chimera            INSPECT
#   4  neither ANF nor 7tm_3                     -> artifact           FAIL
#   5  Stage-1 pseudogene, full arch, <= 2 stops -> rescue?            INSPECT
#      Stage-1 pseudogene otherwise              -> pseudogene         FAIL
#   6  anything else (length, one domain missing, ...) -> suspect      INSPECT
# fix_5prime.py selects its targets by the words "no M-start" in `reason`
# (written by rules 2 and 6). Keep that wording.

def orf_flags(seq):
    core = seq[:-1] if seq.endswith("*") else seq
    return ("*" not in core), (seq[:1] == "M")

rows = []
for lid, r in loci.items():
    seq = seqs.get(lid, "")
    L = len(seq.rstrip("*"))
    n7, nA, nC = domcount[lid]["7TM"], domcount[lid]["ANF"], domcount[lid]["NCD3G"]
    no_internal, mstart = orf_flags(seq)
    try: n_stops = int(r.get("n_stops", 0) or 0)
    except ValueError: n_stops = 0
    arch_full = (n7 == 1 and nA >= 1)
    length_ok = args.minlen <= L <= args.maxlen
    label = r["automatic_label"]

    if arch_full and length_ok and no_internal and mstart:
        verdict, bucket, reason = "intact", "PASS", "clean two-domain single-7TM ORF, M-start"
    elif arch_full and length_ok and no_internal and not mstart:
        verdict, bucket, reason = "5prime_incomplete", "INSPECT", "no M-start (5'-truncated model?) -> extend to upstream ATG"
    elif n7 >= 2:
        verdict, bucket, reason = "chimera", "INSPECT", f"fused/chimeric ({n7}x 7TM)"
    elif n7 == 0 and nA == 0:
        verdict, bucket, reason = "artifact", "FAIL", "no ANF and no 7TM domain"
    elif label == "pseudogene":
        if arch_full and n_stops <= args.rescue_max_stops:
            verdict, bucket, reason = "rescue?", "INSPECT", f"full arch, only {n_stops} stop(s)"
        else:
            verdict, bucket, reason = "pseudogene", "FAIL", f"{n_stops} stop(s)/incomplete arch"
    else:  # intact/fragment that didn't pass clean
        why = []
        if n7 == 0 or nA == 0: why.append("missing domain (7TM=%d ANF=%d)" % (n7, nA))
        if not length_ok:      why.append(f"len {L}")
        if not no_internal:    why.append("internal stop")
        if not mstart:         why.append("no M-start")
        verdict, bucket, reason = "suspect", "INSPECT", "; ".join(why) or "borderline"

    cands = CAND_RE.findall(r.get("members_collapsed", ""))
    rows.append({
        "locus_id": lid, "scaffold": r.get("scaffold", ""),
        "start": r.get("start", ""), "end": r.get("end", ""), "strand": r.get("strand", ""),
        "model_id": r.get("model_id", ""), "automatic_label": label,
        "len": L, "n_exons": r.get("n_exons", ""), "n_7TM": n7, "n_ANF": nA, "n_NCD3G": nC,
        "internal_stop": "no" if no_internal else "yes", "m_start": "yes" if mstart else "no",
        "n_stops": n_stops, "lesion": r.get("lesion_evidence", ""),
        "cands": ";".join(cands), "verdict": verdict, "bucket": bucket, "reason": reason,
    })

# Reconciling against the original candidates
placed = set()
for r in rows:
    placed.update(r["cands"].split(";")) if r["cands"] else None
placed = {c for c in placed if c}
missed = []
cand_tsv = glob.glob(f"{CAND}/{sp}_candidates.tsv") + glob.glob(f"{CAND}/*_candidates.tsv")
if cand_tsv:
    for r in read_tsv(cand_tsv[0]):
        cid = r.get("candidate_id", "")
        tok = CAND_RE.search(cid)
        if tok and tok.group(0) not in placed:
            missed.append({"locus_id": cid, "scaffold": r.get("scaffold", ""),
                           "start": r.get("start", ""), "end": r.get("end", ""),
                           "strand": r.get("strand", ""), "model_id": "", "automatic_label": "MISSED",
                           "len": "", "n_exons": "", "n_7TM": "", "n_ANF": "", "n_NCD3G": "",
                           "internal_stop": "", "m_start": "", "n_stops": "", "lesion": "",
                           "cands": tok.group(0), "verdict": "missed", "bucket": "INSPECT",
                           "reason": "candidate not placed by automatic"})
rows += missed

# Outputs
cols = ["locus_id", "scaffold", "start", "end", "strand", "model_id", "automatic_label",
        "len", "n_exons", "n_7TM", "n_ANF", "n_NCD3G", "internal_stop", "m_start",
        "n_stops", "cands", "verdict", "bucket", "reason", "lesion"]
with open(f"{OUT}/triage.tsv", "w") as fh:
    fh.write("\t".join(cols) + "\n")
    for r in rows:
        fh.write("\t".join(str(r.get(c, "")) for c in cols) + "\n")

with open(f"{OUT}/v2r_intact_clean.faa", "w") as fh:
    for r in rows:
        if r["bucket"] == "PASS" and r["locus_id"] in seqs:
            fh.write(f">{r['locus_id']}\n{seqs[r['locus_id']]}\n")

insp = [r for r in rows if r["bucket"] == "INSPECT"]
with open(f"{OUT}/inspect.tsv", "w") as fh:
    fh.write("\t".join(cols) + "\n")
    for r in insp:
        fh.write("\t".join(str(r.get(c, "")) for c in cols) + "\n")

# GFF subset of the inspect models for IGV
insp_models = {r["model_id"] for r in insp if r["model_id"]}
gff = f"{CAND}/models_clean.gff"
if insp_models and os.path.exists(gff):
    with open(f"{OUT}/inspect.gff", "w") as out:
        out.write("##gff-version 3\n")
        for ln in open(gff):
            if ln.startswith("#"): continue
            if any(m in ln for m in insp_models):
                out.write(ln)

# Summary and discrepancies
bucket_n = Counter(r["bucket"] for r in rows)
by = Counter((r["automatic_label"], r["bucket"]) for r in rows)
automatic_intact = sum(1 for r in rows if r["automatic_label"] == "intact")
pass_from_intact = by[("intact", "PASS")]
pseudo_rescued = by[("pseudogene", "INSPECT")]
automatic_pseudo = sum(1 for r in rows if r["automatic_label"] == "pseudogene")

lines = []
lines.append(f"== {sp} ==  {len(rows)} loci ({len(missed)} automatic-missed candidates added)")
lines.append(f"verdict buckets: " + ", ".join(f"{k}={v}" for k, v in sorted(bucket_n.items())))
lines.append(f"RELIABLE intact (PASS): {bucket_n['PASS']}   |   INSPECT worklist: {bucket_n['INSPECT']}   |   FAIL: {bucket_n['FAIL']}")
lines.append("")
lines.append("automatic label  ->  verdict bucket:")
for lab in ["intact", "fragment", "pseudogene", "MISSED"]:
    row = {b: by[(lab, b)] for b in ["PASS", "INSPECT", "FAIL"]}
    tot = sum(row.values())
    if tot: lines.append(f"  {lab:11s} n={tot:4d}  PASS={row['PASS']:4d}  INSPECT={row['INSPECT']:4d}  FAIL={row['FAIL']:4d}")
lines.append("")
lines.append("-- how much you'd be trusting the raw automatic --")
if automatic_intact:
    lines.append(f"  automatic 'intact' = {automatic_intact}; tests auto-confirm {pass_from_intact} "
                 f"({100*pass_from_intact/automatic_intact:.0f}%); {automatic_intact-pass_from_intact} need eyes/demoted")
if automatic_pseudo:
    lines.append(f"  automatic 'pseudogene' = {automatic_pseudo}; {pseudo_rescued} rescueable (full arch, <= "
                 f"{args.rescue_max_stops} stops) -> potential missed intacts")
nostart = sum(1 for r in rows if r["automatic_label"] == "intact" and r["m_start"] == "no")
if nostart:
    lines.append(f"  {nostart} automatic-'intact' proteins lack M-start (5'-truncated models) -> now INSPECT, not PASS")
lines.append(f"  => reliable count is {bucket_n['PASS']} confirmed + up to {bucket_n['INSPECT']} pending manual review")
summary = "\n".join(lines)
open(f"{OUT}/summary.txt", "w").write(summary + "\n")
print(summary)
print(f"\nwrote -> {OUT}/  (triage.tsv, v2r_intact_clean.faa, inspect.tsv, inspect.gff, summary.txt)")

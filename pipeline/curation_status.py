#!/usr/bin/env python3
"""
curation_status.py — track the manual review of one species.

How to use it:
  1. run it -> todo.tsv (+ todo.gff for IGV) lists every locus not yet reviewed
  2. fill in todo.tsv: reviewed=Y, final_call, notes (cands for chimera splits)
  3. run it again -> your calls are copied into curation_log.tsv; todo.tsv shrinks
curation_log.tsv is the permanent record. todo.tsv is rewritten on every run.
triage.tsv (machine output) is never edited.

Who is reviewed: all INSPECT loci, plus a random sample of 20 PASS and 15 FAIL
loci (seed 1, so always the same sample) to check the automatic buckets.
final_call: intact | pseudogene | fragment | artifact | chimera

Loci repaired by fix_5prime.py are marked reviewed=Y, intact, note "fix5_auto"
by promote_5prime.py: automatic, not human.
"""

import argparse, csv, os, random, sys
from pathlib import Path
from collections import Counter

ap = argparse.ArgumentParser()
ap.add_argument("species")
ap.add_argument("--base", default=str(Path(__file__).resolve().parents[2]))   # project root
ap.add_argument("--pass_sample", type=int, default=20)
ap.add_argument("--fail_sample", type=int, default=15)
ap.add_argument("--seed", type=int, default=1)
args = ap.parse_args()

OUT  = f"{args.base}/annotation/finals/{args.species}/triage"
CAND = f"{args.base}/annotation/candidates/{args.species}"
TRI  = f"{OUT}/triage.tsv"
LOG  = f"{OUT}/curation_log.tsv"
if not os.path.exists(TRI):
    sys.exit(f"!! {TRI} not found — run triage_v2r.py first")

def read_tsv(p):
    with open(p) as fh:
        return list(csv.DictReader(fh, delimiter="\t"))

def write_tsv(p, rows, cols):
    with open(p, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, delimiter="\t")
        w.writeheader()
        for r in rows:
            w.writerow({c: r.get(c, "") for c in cols})

tri = {r["locus_id"]: r for r in read_tsv(TRI)}

LOG_COLS = ["locus_id", "scaffold", "start", "end", "strand", "model_id", "cands",
            "tier", "render_label", "reason", "lesion", "reviewed", "final_call", "notes"]

def log_row(r, tier):
    return {"locus_id": r["locus_id"], "scaffold": r.get("scaffold", ""),
            "start": r.get("start", ""), "end": r.get("end", ""), "strand": r.get("strand", ""),
            "model_id": r.get("model_id", ""), "cands": r.get("cands", ""),
            "tier": tier, "render_label": r.get("render_label") or r.get("skill_label", ""),   # older triage tables: skill_label
            "reason": r.get("reason", ""), "lesion": r.get("lesion", ""),
            "reviewed": "N", "final_call": "", "notes": ""}

# ---- seed or merge the persistent log ----
random.seed(args.seed)
if os.path.exists(LOG):
    log = {r["locus_id"]: r for r in read_tsv(LOG)}
    for r in log.values():                           # logs written before 26 Nov 2026 call the column skill_label
        if "skill_label" in r and not r.get("render_label"):
            r["render_label"] = r.pop("skill_label")
    for lid, r in log.items():                       # backfill cands for logs seeded before this column existed
        if not r.get("cands") and lid in tri:
            r["cands"] = tri[lid].get("cands", "")
else:
    log = {}
    for lid, r in tri.items():
        if r["bucket"] == "INSPECT":
            log[lid] = log_row(r, "INSPECT")
    passes = [lid for lid, r in tri.items() if r["bucket"] == "PASS"]
    fails  = [lid for lid, r in tri.items() if r["bucket"] == "FAIL"]
    for lid in random.sample(passes, min(args.pass_sample, len(passes))):
        log[lid] = log_row(tri[lid], "PASS_spotcheck")
    for lid in random.sample(fails, min(args.fail_sample, len(fails))):
        log[lid] = log_row(tri[lid], "FAIL_spotcheck")

# add any new INSPECT loci not yet tracked; keep reviewed rows intact
for lid, r in tri.items():
    if r["bucket"] == "INSPECT" and lid not in log:
        log[lid] = log_row(r, "INSPECT")

# ingest reviews filled in todo.tsv
todo_prev = f"{OUT}/todo.tsv"
if os.path.exists(todo_prev):
    with open(todo_prev) as fh:
        has_hdr = fh.readline().startswith("locus_id\t")
        fh.seek(0)
        if has_hdr:
            recs = [(r.get("locus_id", "").strip(), r.get("reviewed", "").strip(),
                     r.get("final_call", "").strip(), r.get("notes", "").strip(), r.get("cands", "").strip())
                    for r in csv.DictReader(fh, delimiter="\t")]
        else:          
            # header lost in a spreadsheet: read by position.
            # Positions follow LOG_COLS: cands=6, reviewed=11, final_call=12, notes=13.
            # Change LOG_COLS -> change these.
            recs = [(f[0].strip(), f[11].strip(), f[12].strip(),
                     f[13].strip() if len(f) > 13 else "", f[6].strip() if len(f) > 6 else "")
                    for f in csv.reader(fh, delimiter="\t") if len(f) >= 13 and f[0].strip()]
    ing = 0
    for lid, rv, fc, nt, cd in recs:
        # a row counts as reviewed if reviewed=Y OR a final_call is filled in
        if lid in log and (rv.upper() == "Y" or fc):
            log[lid]["reviewed"] = "Y"
            if fc: log[lid]["final_call"] = fc
            if nt: log[lid]["notes"] = nt
            if cd: log[lid]["cands"] = cd                
            ing += 1
    if ing:
        print(f"[ingested {ing} review(s) you filled in todo.tsv]")

write_tsv(LOG, list(log.values()), LOG_COLS)

# todo: anything in the log not yet reviewed
todo = [r for r in log.values() if str(r.get("reviewed", "N")).strip().upper() != "Y"]
write_tsv(f"{OUT}/todo.tsv", todo, LOG_COLS)
todo_models = {r["model_id"] for r in todo if r.get("model_id")}
gff = f"{CAND}/models_clean.gff"
if todo_models and os.path.exists(gff):
    with open(f"{OUT}/todo.gff", "w") as out:
        out.write("##gff-version 3\n")
        for ln in open(gff):
            if not ln.startswith("#") and any(m in ln for m in todo_models):
                out.write(ln)

# Running count of intact genes:
#     all PASS loci
#   - PASS spot-checks you called something else
#   + INSPECT loci you called intact (includes fix5_auto)
#   + FAIL spot-checks you called intact
# Unsampled PASS and FAIL loci are taken as triage says. The spot-checks
# estimate how often that is wrong; they are not used to correct the count.

def norm(c): return (c or "").strip().lower()
tiers = Counter(r["tier"] for r in log.values())
def progress(tier):
    rs = [r for r in log.values() if r["tier"] == tier]
    done = [r for r in rs if norm(r["reviewed"]) == "y"]
    calls = Counter(norm(r["final_call"]) for r in done if norm(r["final_call"]))
    return len(rs), len(done), calls

pass_total = sum(1 for r in tri.values() if r["bucket"] == "PASS")
inspect_calls = progress("INSPECT")[2]
pass_calls    = progress("PASS_spotcheck")[2]
fail_calls    = progress("FAIL_spotcheck")[2]

pass_demoted = sum(v for k, v in pass_calls.items() if k and k != "intact")
inspect_intact = inspect_calls.get("intact", 0)
fail_rescued = fail_calls.get("intact", 0)
current_intact = pass_total - pass_demoted + inspect_intact + fail_rescued

print(f"== {args.species} curation status ==")
for tier in ["INSPECT", "PASS_spotcheck", "FAIL_spotcheck"]:
    tot, done, calls = progress(tier)
    if tot:
        cs = "  ".join(f"{k}={v}" for k, v in calls.items()) or "-"
        print(f"  {tier:15s} reviewed {done}/{tot}   calls: {cs}")
print(f"\n  PASS tier (auto-intact): {pass_total}  (spot-check demoted so far: {pass_demoted})")
print(f"  INSPECT resolved intact: {inspect_intact}   |  FAIL rescued: {fail_rescued}")
print(f"  --> current reliable intact tally: {current_intact}")
remaining = len(todo)
print(f"\n  {remaining} loci still to review -> todo.tsv / todo.gff")
print(f"  edit {LOG} (set reviewed=Y, final_call), then rerun this to refresh.")

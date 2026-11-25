#!/usr/bin/env python3
"""
promote_5prime.py — make the post-fix5 step explicit (it used to be done by hand in each run).

Run after fix_5prime.py and before manual curation. It does exactly what the
decisions log records for every pipeline species from Rhinotyphlops to Liasis:

  1. writes triage/v2r_intact_trusted.faa = v2r_intact_clean.faa (triage PASS)
                                          + v2r_5prime_fixed.faa (5'-recovered),
     PASS first, in file order (finalize.py reads this file as the auto-intact set);
  2. marks every 5'-recovered locus in triage/curation_log.tsv as
     reviewed=Y, final_call=intact, notes="fix5_auto" (+ any existing note),
     so it leaves the manual worklist. Loci you already reviewed are never touched.

The note "fix5_auto" is the marker that these calls are automatic, not human
(tools/render_reliability.py relies on it).

Usage: python promote_5prime.py <Species> [--base PRAKT_ARBEIT]
Then:  python curation_status.py <Species>   (refreshes todo.tsv / todo.gff)
"""
from __future__ import annotations

import argparse
import csv
import os
import sys
from pathlib import Path


def read_fasta(path: str) -> list[tuple[str, str]]:
    recs, h, s = [], None, []
    for ln in open(path):
        if ln.startswith(">"):
            if h is not None:
                recs.append((h, "".join(s)))
            h, s = ln[1:].split()[0], []
        else:
            s.append(ln.strip())
    if h is not None:
        recs.append((h, "".join(s)))
    return recs


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("species")
    ap.add_argument("--base", default=str(Path(__file__).resolve().parents[2]))   # project root
    a = ap.parse_args()
    tdir = f"{a.base}/annotation/finals/{a.species}/triage"
    clean, fixed, log = f"{tdir}/v2r_intact_clean.faa", f"{tdir}/v2r_5prime_fixed.faa", f"{tdir}/curation_log.tsv"
    for p in (clean, fixed, log):
        if not os.path.exists(p):
            sys.exit(f"!! missing {p} (run triage_v2r.py, fix_5prime.py and curation_status.py first)")

    pass_recs, fix_recs = read_fasta(clean), read_fasta(fixed)
    seen, trusted = set(), []
    for h, s in pass_recs + fix_recs:
        if h not in seen:
            seen.add(h)
            trusted.append((h, s))
    with open(f"{tdir}/v2r_intact_trusted.faa", "w") as fh:
        for h, s in trusted:
            fh.write(f">{h}\n{s}\n")

    fixed_ids = {h for h, _ in fix_recs}
    with open(log, newline="") as fh:
        rd = csv.DictReader(fh, delimiter="\t")
        cols, rows = rd.fieldnames, list(rd)
    marked = skipped = 0
    for r in rows:
        if r["locus_id"] not in fixed_ids:
            continue
        if (r.get("reviewed") or "").strip().upper() == "Y":
            skipped += 1                      # never overwrite a call already made
            continue
        r["reviewed"], r["final_call"] = "Y", "intact"
        note = (r.get("notes") or "").strip()
        r["notes"] = "fix5_auto" + (f"; {note}" if note and note != "-" else "")
        marked += 1
    with open(log, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, delimiter="\t", lineterminator="\n")
        w.writeheader()
        w.writerows(rows)

    print(f"== {a.species}: trusted = {len(pass_recs)} PASS + {len(fix_recs)} 5'-fixed = {len(trusted)}")
    print(f"   curation_log: {marked} 5'-fixed loci marked fix5_auto; {skipped} already reviewed (left as is)")
    print(f"   next: python curation_status.py {a.species}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

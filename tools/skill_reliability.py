#!/usr/bin/env python3
"""
skill_reliability.py — how reliable is the annotation skill's first-pass label?

For every pipeline species (annotation/finals/<Species>/triage/ with triage.tsv and
curation_log.tsv) each locus is counted once and its ORIGINAL skill label is compared
with its FINAL outcome:
    final = curation_log final_call               if present (human, unless its note marks a fix5 auto call)
          = intact                                if triage bucket == PASS
          = not intact                            if triage bucket == FAIL
          = unresolved                            otherwise (still in the worklist)

Reported per species (skill label "intact" vs final "intact"):
    precision   share of skill-"intact" loci that are truly intact
    recall      share of truly intact loci the skill labelled "intact"
    overcount   skill-"intact" / truly intact - 1  (error if the skill were trusted alone)
plus the same precision/recall restricted to HUMAN-curated loci only, which removes the
circularity of auto-PASS loci counting as correct by construction.

Caveats (state them with the numbers): auto-FAIL loci were never reviewed by hand;
curation was not blind to the skill label (precision is an upper estimate); the unit is
the locus, not the gene (chimera splits make final gene counts differ slightly).

Usage:  python tools/skill_reliability.py [--base PRAKT_ARBEIT] [--out results/skill_reliability.tsv]
"""
from __future__ import annotations

import argparse
import csv
import re
from collections import Counter
from pathlib import Path

RENAME = {"Eublepharis_RUN2": "Eublepharis_macularius"}
# curation_log rows written automatically for 5'-recovered loci (fix_5prime.py), not by a person.
# Older runs used several wordings; promote_5prime.py now always writes "fix5_auto".
AUTO_NOTE = re.compile(r"fix5|5prime|fix_5prime|5' recovered", re.I)


def read_tsv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def ratio(a: int, b: int) -> float | None:
    return a / b if b else None


def species_stats(tri_path: Path, log_path: Path) -> dict[str, object]:
    tri = read_tsv(tri_path)
    log = {r["locus_id"]: r for r in read_tsv(log_path)} if log_path.exists() else {}
    m_all: Counter = Counter()   # (skill_label, final)
    m_hum: Counter = Counter()   # same, human-curated loci only
    src: Counter = Counter()
    for t in tri:
        skill = t.get("skill_label", "")
        if skill == "MISSED":    # candidate the skill never placed: no skill label to judge
            continue
        call = (log.get(t["locus_id"], {}).get("final_call") or "").strip().lower()
        note = log.get(t["locus_id"], {}).get("notes") or ""
        if call and AUTO_NOTE.search(note):
            final, how = ("intact" if call == "intact" else "not"), "auto_fix5"
        elif call:
            final, how = ("intact" if call == "intact" else "not"), "human"
        elif t.get("bucket") == "PASS":
            final, how = "intact", "auto_pass"
        elif t.get("bucket") == "FAIL":
            final, how = "not", "auto_fail"
        else:
            final, how = "unresolved", "unresolved"
        src[how] += 1
        m_all[(skill, final)] += 1
        if how == "human":
            m_hum[(skill, final)] += 1

    def metrics(m: Counter) -> tuple[int, int, int, int]:
        tp = m[("intact", "intact")]
        fp = m[("intact", "not")]
        unres = m[("intact", "unresolved")]
        true_intact = sum(v for (s, f), v in m.items() if f == "intact")
        return tp, fp, unres, true_intact

    tp, fp, unres, ti = metrics(m_all)
    htp, hfp, _, hti = metrics(m_hum)
    return {
        "skill_intact": tp + fp + unres, "true_intact": ti, "tp": tp, "fp": fp,
        "unresolved": unres, "missed_by_skill": ti - tp,
        "precision": ratio(tp, tp + fp), "recall": ratio(tp, ti),
        "overcount": (ratio(tp + fp + unres, ti) - 1) if ti else None,
        "precision_human": ratio(htp, htp + hfp), "recall_human": ratio(htp, hti),
        "n_human": src["human"], "n_auto_pass": src["auto_pass"], "n_auto_fix5": src["auto_fix5"],
        "n_auto_fail": src["auto_fail"], "n_unresolved": src["unresolved"],
    }


def fmt(x: object) -> str:
    if x is None:
        return "-"
    if isinstance(x, float):
        return f"{x:.2f}"
    return str(x)


def main() -> int:
    here = Path(__file__).resolve().parent.parent
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--base", type=Path, default=here, help="working folder (default: parent of tools/)")
    ap.add_argument("--out", type=Path, default=None, help="TSV output (default: <base>/results/skill_reliability.tsv)")
    a = ap.parse_args()
    out = a.out or a.base / "results" / "skill_reliability.tsv"

    rows = []
    for d in sorted((a.base / "annotation" / "finals").iterdir()):
        tri, log = d / "triage" / "triage.tsv", d / "triage" / "curation_log.tsv"
        if not (tri.exists() and log.exists()):
            continue          # full-manual / legacy species have no skill labels to evaluate
        sp = RENAME.get(d.name, d.name)
        if any(r["species"] == sp for r in rows):
            continue
        st = species_stats(tri, log)
        st["status"] = "provisional" if st["n_unresolved"] else "final"   # worklist not finished
        rows.append({"species": sp, **st})

    cols = ["species", "status", "skill_intact", "true_intact", "tp", "fp", "unresolved", "missed_by_skill",
            "precision", "recall", "overcount", "precision_human", "recall_human",
            "n_human", "n_auto_pass", "n_auto_fix5", "n_auto_fail", "n_unresolved"]
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n")
        w.writerow(cols)
        for r in rows:
            w.writerow([fmt(r[c]) for c in cols])

    print(f"{'species':24} {'skill_int':>9} {'true_int':>8} {'prec':>5} {'rec':>5} {'over':>6} "
          f"{'prec_hum':>8} {'rec_hum':>7}  status")
    for r in rows:
        over = f"{r['overcount']:+.0%}" if r["overcount"] is not None else "-"
        print(f"{r['species']:24} {r['skill_intact']:>9} {r['true_intact']:>8} {fmt(r['precision']):>5} "
              f"{fmt(r['recall']):>5} {over:>6} {fmt(r['precision_human']):>8} {fmt(r['recall_human']):>7}  "
              f"{r['status']}" + (f" ({r['n_unresolved']} unresolved)" if r["n_unresolved"] else ""))
    print(f"\nwrote {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

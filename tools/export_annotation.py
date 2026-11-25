#!/usr/bin/env python3
"""Export curated per-species V2R annotation from the working folder into a
clean, uniform layout for the repository.

Read-only on the source: nothing in annotation/ is moved or modified.
Re-run after any species is finalized; the output is rebuilt from scratch.

Layout produced for every species:
    <Species>/
      <Species>_v2r_intact.faa   final intact set (only if the species is final)
      <Species>_candidates.tsv   stage-1 candidate table (mmseqs2 + miniprot)
      NOTE.md                    only where something needs explaining
      qc/         triage.tsv, finalize_report.tsv, curation_log.tsv, fix5_report.tsv, summary.txt
      cds/        manually extracted coding sequences (+ their translations)
      nonintact/  pseudogene / fragment calls (NOT used for comparisons)
      work/       everything else: render_loci.py output batches, worklists, domain tables, redo runs

usage: export_annotation.py <bench_root> <out_dir> [--force]
"""
from __future__ import annotations

import argparse
import csv
import os
import re
import shutil
import sys
from collections import Counter, defaultdict
from pathlib import Path

# finals folder name -> species name used in the export (legacy folder names)
RENAME = {"Eublepharis_RUN2": "Eublepharis_macularius"}
# superseded runs kept under annotation/archive/<key>/{finals,candidates};
# exported as-is into <Species>/<subfolder>/ for comparison, not as results
ARCHIVE = {"Eublepharis_macularius_run1_pre_contract": ("Eublepharis_macularius", "run1_pre_contract"),
           "Varanus_komodoensis_early_method_2026-08": ("Varanus_komodoensis", "early_method_2026-08")}
# species processed with the early, unfinished method: everything goes to work/
LEGACY_UNFINISHED: set[str] = set()

NOTES = {
    "Eublepharis_macularius": (
        "# Eublepharis macularius\n\n"
        "- The top-level folder is **run 2**: the standard pipeline on the *E. macularius* genome "
        "(NC_0728xx), finalized 2026-10-14: **372 intact**.\n"
        "- Run 2 was originally launched under the wrong species label; its IDs were renamed "
        "(`Liasis_olivaceus_cand_` -> `Eublepharis_macularius_cand_`, `Liaoli_V2R` -> `Eubmac_V2R`) "
        "on 2026-10-14. Sequences and calls are unchanged.\n"
        "- `run1_pre_contract/` is the first run (320 intact), made with the annotation skill before "
        "the output contract and deterministic triage existed. Superseded; kept to compare with run 2 "
        "(296/320 run-1 loci are recovered in run 2).\n"
    ),
    "Varanus_komodoensis": (
        "# Varanus komodoensis\n\n"
        "- The top-level folder is the standard pipeline run (render -> triage -> fix5 -> curation), "
        "started 2026-11-02.\n"
        "- `early_method_2026-08/` holds the first attempt with the early HMM-search method (August 2026). "
        "Superseded, not curated; kept for the record only.\n"
        "- Most fragmented assembly in the panel (scaffold N50 23.8 Mb, 1,411 sequences): check how many "
        "candidates sit on small scaffolds before interpreting the count.\n"
    ),
}

QC_FILES = {"triage.tsv", "finalize_report.tsv", "curation_log.tsv", "fix5_report.tsv", "summary.txt"}
SKIP_NAMES = {"_all_proteins.faa", "all_proteins.faa"}  # large and regenerable from the models


def is_nucleotide(path: Path) -> bool:
    seq: list[str] = []
    with path.open() as fh:
        for line in fh:
            if line.startswith(">"):
                continue
            seq.append(line.strip().upper())
            if sum(map(len, seq)) > 3000:
                break
    s = "".join(seq).replace("N", "").replace("-", "")
    return bool(s) and set(s) <= set("ACGT")


def skipped(rel: Path) -> bool:
    name = rel.name
    return (
        ".bak" in name
        or name in SKIP_NAMES
        or any(p.startswith("_superseded") for p in rel.parts)
    )


def route(rel: Path, src: Path, sp: str) -> str:
    name, top = rel.name, rel.parts[0]
    if sp in LEGACY_UNFINISHED:
        return f"work/{rel}"
    if top == "render":
        return f"work/{name}"
    if top.startswith("independent_redo"):
        return f"work/{rel}"
    if name.endswith("_v2r_final.faa") or "_v2r_intact_final" in name:
        return f"{sp}_v2r_intact.faa"
    if name in QC_FILES:
        return f"qc/{name}"
    if name.lower().startswith("manual") and name.lower().endswith((".fasta", ".fa", ".fna", ".faa")) \
            and "pseudo" not in name.lower() and "intact" not in name.lower():
        # a *.normalized.* copy (headers fixed for finalize.py) supersedes its original:
        # the normalized file goes to cds/, the untouched original to work/
        stem, ext = os.path.splitext(name)
        if ".normalized" not in name and (src.parent / f"{stem}.normalized{ext}").exists():
            return f"work/{rel}"
        if is_nucleotide(src):
            return f"cds/{sp}_manual_cds.fna"
        return f"cds/{sp}_manual_cds_translation.faa"
    if re.fullmatch(r"v2r_(pseudogenes_final|fragments)\.(faa|tsv)", name):
        return f"nonintact/{name.replace('_final', '')}"
    if "batch" in name:
        return f"work/render_output/{name}"
    return f"work/{rel}"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("bench_root", type=Path)
    ap.add_argument("out_dir", type=Path)
    ap.add_argument("--force", action="store_true", help="delete out_dir first if it exists")
    a = ap.parse_args()

    finals = a.bench_root / "annotation" / "finals"
    cands = a.bench_root / "annotation" / "candidates"
    out: Path = a.out_dir
    if out.exists() and any(out.iterdir()):
        if not a.force:
            sys.exit(f"{out} is not empty; use --force to rebuild it")
        shutil.rmtree(out)
    out.mkdir(parents=True, exist_ok=True)

    manifest: list[tuple[str, str, str]] = []
    dests: dict[Path, Path] = {}

    def put(src: Path, dest: Path, sp: str) -> None:
        if dest in dests:
            sys.exit(f"COLLISION: {src} and {dests[dest]} both map to {dest}")
        dests[dest] = src
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dest)
        manifest.append((sp, str(src.relative_to(a.bench_root)), str(dest.relative_to(out))))

    # 1. finals
    for d in sorted(p for p in finals.iterdir() if p.is_dir()):
        sp = RENAME.get(d.name, d.name)
        for f in sorted(d.rglob("*")):
            rel = f.relative_to(d)
            if f.is_file() and not skipped(rel):
                put(f, out / sp / route(rel, f, sp), sp)

    # 2. candidate tables
    for d in sorted(p for p in cands.iterdir() if p.is_dir()):
        tsvs = sorted(d.glob("*_candidates.tsv"))
        if not tsvs:
            continue
        sp = RENAME.get(d.name, d.name)
        put(tsvs[0], out / sp / f"{sp}_candidates.tsv", sp)

    # 2b. archived (superseded) runs, copied as-is
    for key, (sp, sub) in ARCHIVE.items():
        base = a.bench_root / "annotation" / "archive" / key
        fin = base / "finals"
        if fin.is_dir():
            for f in sorted(fin.rglob("*")):
                rel = f.relative_to(fin)
                if f.is_file() and not skipped(rel):
                    put(f, out / sp / sub / rel, sp)
        for t in sorted((base / "candidates").glob("*_candidates.tsv")):
            put(t, out / sp / sub / t.name, sp)

    # 3. notes
    for sp, text in NOTES.items():
        if (out / sp).exists():
            (out / sp / "NOTE.md").write_text(text)

    # 4. manifest (source -> export) for traceability
    with (out / "MANIFEST.tsv").open("w", newline="") as fh:
        w = csv.writer(fh, delimiter="\t")
        w.writerow(["species", "source", "export"])
        w.writerows(manifest)

    # 4b. sanity: every species marked final in the counts table must have an intact file
    counts = a.bench_root / "results" / "v2r_final_counts.tsv"
    if counts.exists():
        with counts.open() as fh:
            for row in csv.DictReader(fh, delimiter="\t"):
                if row.get("status", "").lower().startswith("final"):
                    sp = row["species"]
                    if not (out / sp / f"{sp}_v2r_intact.faa").exists():
                        print(f"!! WARNING: {sp} is 'final' in v2r_final_counts.tsv but no intact file was "
                              f"exported. Name its final set *_v2r_final.faa or *_v2r_intact_final*.faa")

    # 5. summary
    per = defaultdict(Counter)
    for sp, _, dest in manifest:
        per[sp][dest.split("/")[1] if dest.count("/") > 1 else "top"] += 1
    print(f"{'species':28} {'intact':>6}  files: top/qc/cds/nonintact/work")
    for sp in sorted(per):
        fa = out / sp / f"{sp}_v2r_intact.faa"
        n = fa.read_text().count(">") if fa.exists() else "-"
        c = per[sp]
        print(f"{sp:28} {n!s:>6}  {c['top']}/{c['qc']}/{c['cds']}/{c['nonintact']}/{c['work']}")
    print(f"\n{len(manifest)} files exported -> {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""
evo_01_freeze_set.py — freeze the per species final V2R sets into ONE versioned dataset.

Why this exists
    Every downstream analysis (QC, gene tree, comparative tests) must read the same
    proteins. 
    The per-species finals live in different folders, use two header styles
    (pipeline: "cand_4 scaffold:start-end(strand) src=..."; full-manual: Geneious
    "NC_x_-_proteinN_translation ...") and reuse the same IDs across species
    (every species has a "cand_1"). 
    This script copies them, unchanged, into one FASTA with unique IDs and writes a manifest 
    that maps every frozen protein back to its original record.

What it does NOT do
    It never edits a sequence (only a trailing '*' is stripped) and never touches the
    files under annotation/finals/. The only records left out are the ones listed, with
    their reason, in evolution/config/freeze_exclusions.tsv.

Inputs
    evolution/config/species_sets.tsv       which species, their code, tier and final FASTA
    evolution/config/freeze_exclusions.tsv  records to leave out (logged pipeline bugs only)

Outputs (evolution/01_frozen_set/)
    v2r_intact_<version>.faa           all species, header: >ID species=.. loc=.. src=..
    v2r_intact_<version>.manifest.tsv  one row per protein (ID, species, original ID, coords, ...)
    by_species/<Species>.faa           the same proteins split per species
    freeze_report.tsv                  per species: records read / excluded / frozen, input md5

Usage
    python workflow/scripts/evo_01_freeze_set.py            
    python workflow/scripts/evo_01_freeze_set.py --version v1
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import re
import sys
from pathlib import Path

LOC_RE = re.compile(r"(\S+):(\d+)-(\d+)\(([+-])\)")
SRC_RE = re.compile(r"src=(\S+)")
MANUAL_RE = re.compile(r"^(?P<scaffold>.+?)_-_protein_?(?P<num>\d+(?:_\d+)?)_translation$")

# Geneious names look like "<scaffold>_-_protein<N>_translation". 28 manual records
# do not (e.g. "protein34'_translation", or no scaffold at all). They keep their
# original ID, no scaffold and an empty source; cleaned in v2.

def read_fasta(path: Path) -> list[tuple[str, str]]:
    """Return [(full header line without '>', sequence)] in file order."""
    records: list[tuple[str, str]] = []
    header: str | None = None
    chunks: list[str] = []
    with path.open() as handle:
        for line in handle:
            line = line.rstrip("\n")
            if line.startswith(">"):
                if header is not None:
                    records.append((header, "".join(chunks)))
                header, chunks = line[1:], []
            elif header is not None:
                chunks.append(line.strip())
    if header is not None:
        records.append((header, "".join(chunks)))
    return records


def read_tsv(path: Path) -> list[dict[str, str]]:
    with path.open() as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def md5(path: Path) -> str:
    return hashlib.md5(path.read_bytes()).hexdigest()


def parse_header(header: str) -> dict[str, str]:
    """Extract original ID, coordinates and source from either header style."""
    orig_id = header.split()[0]
    info = {"orig_id": orig_id, "scaffold": "", "start": "", "end": "", "strand": "",
            "source": "", "coord_type": "none", "short": orig_id}
    loc = LOC_RE.search(header)
    if loc:  # pipeline header: coordinates are the candidate window, not exons
        info.update(scaffold=loc.group(1), start=loc.group(2), end=loc.group(3),
                    strand=loc.group(4), coord_type="candidate_span")
    src = SRC_RE.search(header)
    if src:
        info["source"] = src.group(1)
    manual = MANUAL_RE.match(orig_id)
    if manual:  # Geneious export from a fully manually curated species
        info.update(scaffold=manual.group("scaffold"), source="manual_geneious",
                    coord_type="scaffold_only",
                    short=f"{manual.group('scaffold')}_p{manual.group('num')}")
    return info


def main() -> None:
    root = Path(__file__).resolve().parents[2]
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--base", type=Path, default=root, help="project root (default: this repo)")
    parser.add_argument("--version", default="v1", help="dataset version tag (default: v1)")
    args = parser.parse_args()

    cfg = args.base / "evolution" / "config"
    out = args.base / "evolution" / "01_frozen_set"
    (out / "by_species").mkdir(parents=True, exist_ok=True)

    species_rows = read_tsv(cfg / "species_sets.tsv")
    excluded = {(r["species"], r["record"]): r["reason"] for r in read_tsv(cfg / "freeze_exclusions.tsv")}

    manifest: list[dict[str, str]] = []
    report: list[dict[str, str]] = []
    seen_ids: set[str] = set()
    used_exclusions: set[tuple[str, str]] = set()

    for row in species_rows:
        species, code = row["species"], row["code"]
        src_path = args.base / row["final_faa"]
        if not src_path.exists():
            sys.exit(f"!! final set not found for {species}: {src_path}")
        records = read_fasta(src_path)
        kept = 0
        for header, seq in records:
            info = parse_header(header)
            if (species, info["orig_id"]) in excluded:
                used_exclusions.add((species, info["orig_id"]))
                continue
            new_id = f"{code}_{info['short']}"
            if new_id in seen_ids: # two records would collapse into one ID: stop instea
                sys.exit(f"!! duplicate frozen ID {new_id} ({species}); fix the source file first")
            seen_ids.add(new_id)
            manifest.append({
                "id": new_id, "species": species, "code": code, "method": row["method"],
                "tier": row["tier"], "orig_id": info["orig_id"], "scaffold": info["scaffold"],
                "start": info["start"], "end": info["end"], "strand": info["strand"],
                "coord_type": info["coord_type"], "source": info["source"],
                "source_file": row["final_faa"], "seq": seq.rstrip("*"),
            })
            kept += 1
        report.append({"species": species, "tier": row["tier"], "method": row["method"],
                       "records_read": str(len(records)), "excluded": str(len(records) - kept),
                       "frozen": str(kept), "input_md5": md5(src_path), "input_file": row["final_faa"]})

    
    # every exclusion must match a record; a typo in the config stops the run
    unused = set(excluded) - used_exclusions
    if unused:
        sys.exit(f"!! exclusion(s) not found in the source files: {sorted(unused)}")

    def fasta_line(m: dict[str, str]) -> str:
        loc = f"{m['scaffold']}:{m['start']}-{m['end']}({m['strand']})" if m["start"] else (m["scaffold"] or "NA")
        return f">{m['id']} species={m['species']} loc={loc} src={m['source'] or 'NA'}\n{m['seq']}\n"

    stem = f"v2r_intact_{args.version}"
    with (out / f"{stem}.faa").open("w") as handle:
        handle.writelines(fasta_line(m) for m in manifest)
    for row in species_rows:
        with (out / "by_species" / f"{row['species']}.faa").open("w") as handle:
            handle.writelines(fasta_line(m) for m in manifest if m["species"] == row["species"])

    cols = ["id", "species", "code", "method", "tier", "orig_id", "scaffold", "start", "end",
            "strand", "coord_type", "source", "source_file"]
    with (out / f"{stem}.manifest.tsv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=cols, delimiter="\t", extrasaction="ignore")
        writer.writeheader()
        writer.writerows(manifest)
    with (out / "freeze_report.tsv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(report[0]), delimiter="\t")
        writer.writeheader()
        writer.writerows(report)

    print(f"frozen set {stem}: {len(manifest)} proteins from {len(species_rows)} species -> {out}")
    for r in report:
        print(f"  {r['species']:<26}{r['frozen']:>5}  (read {r['records_read']}, excluded {r['excluded']})  {r['tier']}")


if __name__ == "__main__":
    main()

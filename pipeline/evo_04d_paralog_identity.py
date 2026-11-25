#!/usr/bin/env python3
"""
evo_04d_paralog_identity.py 
How recent are the duplicates in each repertoire?

Why this exists
    "Share of the repertoire in species-specific clades" (evo_04c) depends on which
    relatives happen to be in the dataset: a species without a close relative gets a high
    share by construction. This script gives a measure that does not depend on sampling.
    For every protein it finds the most similar OTHER protein of the same species (its
    nearest paralog) and reports their sequence identity. A repertoire built by recent
    duplication has many proteins with a nearest paralog above 90-95 % identity; an old,
    diverged repertoire does not.

How identity is computed
    From the multiple alignment already made for the tree (tree_input.aln, untrimmed).
    identity = identical residues / alignment columns where BOTH proteins have a residue.
    Pairs sharing fewer than --min-shared columns are ignored.

Caveats to state in the thesis
    High identity can also come from gene conversion between neighbouring copies, and
    collapsed or duplicated regions in an assembly change the top of the distribution.
    Identity from a large progressive alignment is slightly lower than from pairwise
    alignment.

Inputs
    evolution/04_gene_tree/tree_input.aln                       (from evo_04b_gene_tree.sh)
    evolution/01_frozen_set/v2r_intact_<version>.manifest.tsv
    evolution/02_qc/qc_table.tsv                                 (strict flag)

Outputs (evolution/04_gene_tree/)
    paralog_identity.tsv              per protein: nearest paralog, identity, shared columns
    paralog_identity_by_species.tsv   per species: median identity and the share of proteins
                                      whose nearest paralog is >= 80 / 90 / 95 / 99 % identical

Requires: numpy.

Usage
    python workflow/scripts/evo_04d_paralog_identity.py
"""
from __future__ import annotations

import argparse
import csv
from pathlib import Path

import numpy as np

THRESHOLDS = (0.80, 0.90, 0.95, 0.99)


def read_alignment(path: Path) -> dict[str, str]:
    seqs: dict[str, list[str]] = {}
    name: str | None = None
    with path.open() as handle:
        for line in handle:
            if line.startswith(">"):
                name = line[1:].split()[0]
                seqs[name] = []
            elif name is not None:
                seqs[name].append(line.strip())
    return {key: "".join(parts).upper() for key, parts in seqs.items()}


def nearest_paralogs(ids: list[str], aligned: dict[str, str], min_shared: int) -> list[tuple[str, str, float, int]]:
    """For each protein: (id, nearest paralog id, identity, shared columns)."""
    # one row per protein, one column per alignment position (characters as bytes)
    
    matrix = np.frombuffer("".join(aligned[i] for i in ids).encode(), dtype=np.uint8).reshape(len(ids), -1)
    residue = (matrix != ord("-")) & (matrix != ord("X")) # True where the protein has an amino acid (not a gap or X)
    keep = residue.any(axis=0)                       # drop columns empty in this species
    matrix, residue = matrix[:, keep], residue[:, keep]
    out: list[tuple[str, str, float, int]] = []
    for i, pid in enumerate(ids):
        shared = (residue & residue[i]).sum(axis=1) # columns where both proteins have a residue
        same = ((matrix == matrix[i]) & residue & residue[i]).sum(axis=1) # ...and the residue is the same
        identity = np.where(shared >= min_shared, same / np.maximum(shared, 1), -1.0) # pairs sharing fewer than min_shared columns are ignored (-1)
        identity[i] = -1.0
        best = int(identity.argmax())
        if identity[best] < 0:
            out.append((pid, "", float("nan"), 0))
        else:
            out.append((pid, ids[best], round(float(identity[best]), 4), int(shared[best])))
    return out


def main() -> None:
    root = Path(__file__).resolve().parents[2]
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--base", type=Path, default=root)
    parser.add_argument("--version", default="v1")
    parser.add_argument("--alignment", type=Path, default=None, help="default: 04_gene_tree/tree_input.aln")
    parser.add_argument("--min-shared", type=int, default=400,
                        help="minimum alignment columns shared by a pair (default 400)")
    args = parser.parse_args()

    evo = args.base / "evolution"
    out = evo / "04_gene_tree"
    aligned = read_alignment(args.alignment or out / "tree_input.aln")
    with (evo / "01_frozen_set" / f"v2r_intact_{args.version}.manifest.tsv").open() as handle:
        manifest = list(csv.DictReader(handle, delimiter="\t"))
    with (evo / "02_qc" / "qc_table.tsv").open() as handle:
        strict = {r["id"]: r["strict_provisional"] for r in csv.DictReader(handle, delimiter="\t")}
    missing = [m["id"] for m in manifest if m["id"] not in aligned]
    if missing:
        raise SystemExit(f"!! {len(missing)} frozen proteins are not in the alignment (e.g. {missing[:3]})")

    rows: list[dict[str, object]] = []
    summary: list[dict[str, object]] = []
    for species in dict.fromkeys(m["species"] for m in manifest):
        ids = [m["id"] for m in manifest if m["species"] == species]
        tier = next(m["tier"] for m in manifest if m["species"] == species)
        result = nearest_paralogs(ids, aligned, args.min_shared)
        for pid, partner, identity, shared in result:
            rows.append({"id": pid, "species": species, "tier": tier, "strict_provisional": strict[pid],
                         "nearest_paralog": partner, "identity": "" if identity != identity else identity,
                         "shared_columns": shared})
        values = np.array([r[2] for r in result if r[2] == r[2]])
        summary.append({
            "species": species, "tier": tier, "n_proteins": len(ids), "n_with_paralog": len(values),
            "median_identity": round(float(np.median(values)), 3) if len(values) else "",
            **{f"share_ge_{int(t * 100)}": round(float((values >= t).mean()), 3) if len(values) else ""
               for t in THRESHOLDS},
        })

    for name, table in (("paralog_identity.tsv", rows), ("paralog_identity_by_species.tsv", summary)):
        with (out / name).open("w", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(table[0]), delimiter="\t")
            writer.writeheader()
            writer.writerows(table)
    print(f"{'species':<26}{'n':>5}{'median':>8}" + "".join(f"{'>=' + str(int(t * 100)) + '%':>8}" for t in THRESHOLDS))
    for s in summary:
        print(f"{s['species']:<26}{s['n_proteins']:>5}{s['median_identity']:>8}"
              + "".join(f"{s[f'share_ge_{int(t * 100)}']:>8}" for t in THRESHOLDS))
    print(f"tables -> {out}")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
evo_06_lineages.py — cut the V2R gene tree into deep lineages and count genes per species.

The question
    Which old V2R lineages does each species carry, and in which of them did its repertoire
    grow or shrink? A 5,000-tip tree cannot be read by eye; a species x lineage table can.

How a lineage is defined (top-down, from the root of the main V2R clade)
    A "well-supported clade" has branch support >= --min-support and >= --min-size proteins.
    At each clade, take the largest well-supported clades inside it:
      - two or more that together hold >= --min-coverage of its proteins  -> split into them;
        proteins of the clade that fall into none of them are "unassigned";
      - exactly one that holds >= 95 %                                     -> step into it;
      - otherwise                                                           -> the clade is a lineage.
    So a lineage is a well-supported clade whose internal structure is not resolved into
    further well-supported large clades. Lineages are named by the two top clades (A, B) and
    numbered in tree order. Two more groups are reported: "Vmn2r1-like" (the divergent V2R
    lineage, evo_04c) and "basal" (main-clade proteins outside A and B).
    The thresholds are choices; the lineage table lists support and size of every lineage.

Counts use the final set (strict_locus_clean, from evo_05_comparative.py).

Inputs   04_gene_tree/v2r_classC.rooted.nwk, 04_gene_tree/v2r_clade_membership.tsv,
         01_frozen_set manifest, 05_comparative/final_set.tsv, config/species_timetree.nwk
Outputs  evolution/06_lineages/
           lineage_membership.tsv    per protein: lineage, in final count
           lineages.tsv              per lineage: size, support, species and major clades present
           species_by_lineage.tsv    genes per species per lineage (final set)
           lineage_heatmap.png/.pdf  share of each species' repertoire per lineage, counts in cells
Requires numpy, matplotlib.

Usage    python workflow/scripts/evo_06_lineages.py
"""
from __future__ import annotations

import argparse
import csv
import importlib.util
from collections import Counter, defaultdict
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LinearSegmentedColormap

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("tree_tools", HERE / "evo_04c_classify_tree.py")
tt = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(tt)

MAJOR = {"Eublepharis_macularius": "Gekkota", "Correlophus_ciliatus": "Gekkota",
         "Podarcis_muralis": "Lacertoidea", "Rhineura_floridana": "Lacertoidea",
         "Anolis_carolinensis": "Iguania", "Pogona_vitticeps": "Iguania", "Furcifer_pardalis": "Iguania",
         "Heloderma_suspectum": "Anguimorpha", "Rhinotyphlops_lalandei": "Serpentes",
         "Liasis_olivaceus": "Serpentes", "Crotalus_adamanteus": "Serpentes", "Naja_naja": "Serpentes",
         "Thamnophis_elegans": "Serpentes"}
BLUES = ["#ffffff", "#cde2fb", "#9ec5f4", "#6da7ec", "#3987e5", "#256abf", "#184f95", "#0d366b"]
INK, MUTED = "#1f1f1e", "#6b6b68"


def read_tsv(path: Path) -> list[dict[str, str]]:
    with path.open() as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def write_tsv(path: Path, rows: list[dict[str, object]]) -> None:
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), delimiter="\t")
        writer.writeheader()
        writer.writerows(rows)


def support(node: object) -> float:
    try:
        return float(node.support)
    except ValueError:
        return 0.0


def frozen_tips(node: object, species_of: dict[str, str]) -> list[str]:
    return [n.name for n in tt.postorder(node) if not n.children and n.name in species_of]


def main() -> None:
    root_dir = HERE.parents[1]
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--base", type=Path, default=root_dir)
    parser.add_argument("--version", default="v1")
    parser.add_argument("--min-support", type=float, default=0.95)
    parser.add_argument("--min-size", type=int, default=100)
    parser.add_argument("--min-coverage", type=float, default=0.8)
    args = parser.parse_args()
    evo = args.base / "evolution"
    out = evo / "06_lineages"
    out.mkdir(parents=True, exist_ok=True)

    species_of = {r["id"]: r["species"] for r in read_tsv(evo / "01_frozen_set" / f"v2r_intact_{args.version}.manifest.tsv")}
    final = {r["id"]: r["in_final_count"] == "1" for r in read_tsv(evo / "05_comparative" / "final_set.tsv")}
    group = {r["id"]: r["v2r_group"] for r in read_tsv(evo / "04_gene_tree" / "v2r_clade_membership.tsv")}
    tree = tt.parse_newick((evo / "04_gene_tree" / "v2r_classC.rooted.nwk").read_text())
    tt.annotate(tree, species_of)
    main_clade = max((n for n in tt.postorder(tree) if n.n_out == 0), key=lambda n: n.n_frozen)

    def qualifies(node: object) -> bool:
        return support(node) >= args.min_support and node.n_frozen >= args.min_size

    def largest_supported(node: object) -> list[object]:
        """The highest supported clades below `node`: descend only until a
        qualifying clade is found, so nested ones are not returned."""
        found, stack = [], list(node.children)
        while stack:
            current = stack.pop()
            if qualifies(current):
                found.append(current)
            else:
                stack.extend(current.children)
        return found

    lineage_nodes: list[tuple[object, int]] = []           # (node, index of top clade)

    def split(node: object, top: int) -> None:
        """Split into the supported clades inside if >= 2 of them cover >= 80 % of
        the proteins; step into a single clade holding >= 95 %; otherwise `node`
        is a lineage."""
        inside = largest_supported(node)
        covered = sum(c.n_frozen for c in inside) / max(node.n_frozen, 1)
        if len(inside) >= 2 and covered >= args.min_coverage:
            for child in sorted(inside, key=lambda c: -c.n_frozen):
                split(child, top)
        elif len(inside) == 1 and inside[0].n_frozen / node.n_frozen >= 0.95:
            split(inside[0], top)
        else:
            lineage_nodes.append((node, top))

    start = main_clade              # step through single wrappers to the first real split
    while True:
        inside = largest_supported(start)
        if len(inside) == 1 and inside[0].n_frozen / start.n_frozen >= 0.95:
            start = inside[0]
        else:
            break
    tops = sorted(inside, key=lambda c: -c.n_frozen)
    for index, top in enumerate(tops):
        split(top, index)

    # lineages are numbered in tree order inside each top clade (A, B); names
    # change if the tree changes
    order = {id(n): i for i, n in enumerate(tt.postorder(tree))}
    lineage_of: dict[str, str] = {}
    info: dict[str, dict[str, object]] = {}
    for index in range(len(tops)):
        letter = chr(ord("A") + index)
        nodes = sorted((n for n, t in lineage_nodes if t == index), key=lambda n: order[id(n)])
        for number, node in enumerate(nodes, start=1):
            name = f"{letter}{number}"
            members = frozen_tips(node, species_of)
            for pid in members:
                lineage_of[pid] = name
            info[name] = {"support": node.support, "n_frozen": len(members)}
        for pid in frozen_tips(tops[index], species_of):
            lineage_of.setdefault(pid, f"{letter}-unassigned")
    for pid in species_of:
        if pid not in lineage_of:
            lineage_of[pid] = "Vmn2r1-like" if group.get(pid, "").endswith("_like") else "basal"

    # tables
    write_tsv(out / "lineage_membership.tsv",
              [{"id": p, "species": species_of[p], "lineage": lineage_of[p], "in_final_count": int(final[p])}
               for p in species_of])
    names = list(info) + sorted({v for v in lineage_of.values() if v not in info})
    tip_order = [n.name for n in tt.postorder(tt.parse_newick((evo / "config" / "species_timetree.nwk").read_text()))
                 if not n.children]
    species = [s for s in tip_order if s in MAJOR]
    counts = {s: Counter() for s in species}
    for pid, lin in lineage_of.items():
        if final[pid]: # counts use the final set (strict, locus-clean)
            counts[species_of[pid]][lin] += 1
    lineage_rows = []
    for name in names:
        per_major = Counter()
        for s in species:
            per_major[MAJOR[s]] += counts[s][name]
        lineage_rows.append({
            "lineage": name, "branch_support": info.get(name, {}).get("support", ""),
            "n_frozen": sum(1 for v in lineage_of.values() if v == name),
            "n_final": sum(counts[s][name] for s in species),
            "species_present": sum(counts[s][name] > 0 for s in species),
            **{m: per_major[m] for m in ("Gekkota", "Lacertoidea", "Iguania", "Anguimorpha", "Serpentes")},
        })
    write_tsv(out / "lineages.tsv", lineage_rows)
    write_tsv(out / "species_by_lineage.tsv",
              [{"species": s, "major_clade": MAJOR[s], **{n: counts[s][n] for n in names},
                "total": sum(counts[s].values())} for s in species])

    # Heatmap
    matrix = np.array([[counts[s][n] for n in names] for s in species], dtype=float)
    share = matrix / matrix.sum(axis=1, keepdims=True) * 100
    cmap = LinearSegmentedColormap.from_list("blue", BLUES)
    fig, ax = plt.subplots(figsize=(1.0 + 0.62 * len(names) + 2.6, 0.9 + 0.42 * len(species) + 1.2))
    vmax = float(np.ceil(share.max() / 10) * 10)
    image = ax.imshow(share, cmap=cmap, vmin=0, vmax=vmax, aspect="auto")
    for i in range(len(species)):
        for j in range(len(names)):
            if matrix[i, j] > 0:
                ax.text(j, i, f"{int(matrix[i, j])}", ha="center", va="center", fontsize=7.5,
                        color="white" if share[i, j] > 0.55 * vmax else INK)
    ax.set_xticks(range(len(names)))
    short = {"A-unassigned": "A\nother", "B-unassigned": "B\nother", "Vmn2r1-like": "Vmn2r1\n-like"}
    ax.set_xticklabels([f"{short.get(n, n)}\n({int(matrix[:, j].sum())})" for j, n in enumerate(names)],
                       fontsize=8, color=INK)
    ax.xaxis.tick_top()
    ax.set_yticks(range(len(species)))
    ax.set_yticklabels([f"{s.replace('_', ' ')}  ({int(matrix[i].sum())})" for i, s in enumerate(species)],
                       fontsize=8.5, color=INK, fontstyle="italic")
    ax.set_xticks(np.arange(-0.5, len(names)), minor=True)
    ax.set_yticks(np.arange(-0.5, len(species)), minor=True)
    ax.grid(which="minor", color="white", linewidth=2)
    ax.tick_params(which="both", length=0)
    for spine in ax.spines.values():
        spine.set_visible(False)
    previous = None                                     # major-clade labels on the right
    for i, s in enumerate(species):
        if MAJOR[s] != previous:
            block = [k for k, t in enumerate(species) if MAJOR[t] == MAJOR[s] and abs(k - i) < 6]
            ax.text(len(names) - 0.3, (block[0] + block[-1]) / 2 if MAJOR[s] != "Lacertoidea" else i + 0.5,
                    MAJOR[s], va="center", ha="left", fontsize=8, color=MUTED)
            previous = MAJOR[s]
    bar = fig.colorbar(image, ax=ax, fraction=0.025, pad=0.16)
    bar.set_label("share of the species' V2R repertoire (%)", fontsize=8, color=INK)
    bar.outline.set_visible(False)
    bar.ax.tick_params(labelsize=7.5, length=0)
    ax.set_title("V2R genes per species in each deep lineage of the gene tree\n"
                 "cell number = genes (final count); colour = share of the species' repertoire",
                 fontsize=9.5, color=INK, loc="left", pad=46)
    fig.savefig(out / "lineage_heatmap.png", dpi=300, bbox_inches="tight", facecolor="white")
    fig.savefig(out / "lineage_heatmap.pdf", bbox_inches="tight", facecolor="white")
    print(f"{len(info)} lineages; tables and figure -> {out}")


if __name__ == "__main__":
    main()

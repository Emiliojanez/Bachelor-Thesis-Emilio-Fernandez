#!/usr/bin/env python3
"""
evo_06b_itol_files.py — files for showing the V2R gene tree in iTOL.

A tree with 5,200 tips cannot be read tip by tip, so this script prepares two views.

View 1, the full tree (for exploring; every protein is a tip)
    upload   itol/full_tree.nwk
    drag in  itol/full_major_clade_strip.txt   colour ring: major clade of each tip
             itol/full_lineage_ranges.txt      shaded sector behind each of the 14 lineages
             itol/full_lineage_text.txt        lineage name written at its node
             itol/full_collapse_lineages.txt   optional: each lineage becomes a triangle

View 2, the lineage tree (for the thesis figure)
    The same tree reduced to one leaf per lineage, plus the Vmn2r1-like group, the
    outgroups and the mouse reference V2Rs. Branch lengths and supports of the
    backbone are kept. Proteins between lineages ("A/B other", about 10 %) are left
    out of this view; say so in the caption.
    upload   itol/lineage_tree.nwk
    drag in  itol/lineage_labels.txt        readable leaf names
             itol/lineage_heatmap.txt       share of each species' repertoire in each lineage
             itol/lineage_size_bars.txt     genes per lineage (final count)
             itol/lineage_major_clade_pies.txt  major-clade composition of each lineage

How iTOL names an inner node: by two leaves whose last common ancestor it is,
written "leafA|leafB". This script picks one leaf from the first and one from the
last child of the node.

Apostrophes: 28 manual protein IDs contain ' (e.g. protein34'). In Newick a ' starts
a quoted name, so iTOL can misread them. In the iTOL files every ' is written as "p".

Inputs   04_gene_tree/v2r_classC.rooted.nwk, 06_lineages/lineage_membership.tsv,
         01_frozen_set manifest, config/species_timetree.nwk
Outputs  evolution/06_lineages/itol/

Usage    python workflow/scripts/evo_06b_itol_files.py
"""
from __future__ import annotations

import argparse
import csv
import importlib.util
from collections import Counter, defaultdict
from pathlib import Path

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
CLADE_COLOUR = {"Gekkota": "#E69F00", "Lacertoidea": "#009E73", "Iguania": "#CC79A7",
                "Anguimorpha": "#D55E00", "Serpentes": "#0072B2"}
OUTGROUP_COLOUR, REFERENCE_COLOUR = "#000000", "#999999"
RANGE_TINTS = ((0xE9, 0xEE, 0xF5), (0xF6, 0xF3, 0xEA))   # two light tints, alternating between neighbours


def range_fill(i: int) -> str:
    """Light fill for the i-th lineage. Neighbours alternate between two tints; every
    lineage still gets its own hex code, because iTOL merges ranges of identical colour
    into one legend entry (showing only the first label)."""
    r, g, b = RANGE_TINTS[i % 2]
    step = i // 2
    return f"#{r - step:02x}{g - step:02x}{b - step:02x}"
NOT_LINEAGES = ("A-unassigned", "B-unassigned", "basal")


def read_tsv(path: Path) -> list[dict[str, str]]:
    with path.open() as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def clean(name: str) -> str:
    """Leaf name as written for iTOL (no apostrophes)."""
    return name.replace("'", "p")


def leaves(node: object) -> list[object]:
    return [n for n in tt.postorder(node) if not n.children]


def mrca(nodes: list[object]) -> object:
    """Last common ancestor of the given nodes."""
    def path_up(node: object) -> list[object]:
        chain = []
        while node is not None:
            chain.append(node)
            node = node.parent
        return chain
    shared = {id(n) for n in path_up(nodes[0])}
    for node in nodes[1:]:
        shared &= {id(n) for n in path_up(node)}
    return next(n for n in path_up(nodes[0]) if id(n) in shared)


def itol_id(node: object) -> str:
    """'leafA|leafB' for an inner node, the leaf name for a leaf."""
    if not node.children:
        return clean(node.name)
    first, last = leaves(node.children[0])[0], leaves(node.children[-1])[0]
    return f"{clean(first.name)}|{clean(last.name)}"


def nice_outgroup(name: str) -> str:
    """OUT_mGluR_GRM7_Thaele -> 'GRM7 (Thamnophis)'; REF_V2R_Vmn2r26_Mmus -> 'Vmn2r26 (mouse)'."""
    parts = name.split("_")
    where = {"Hsap": "human", "Thaele": "Thamnophis", "Mmus": "mouse"}.get(parts[-1], parts[-1])
    return f"{parts[2]} ({where})"


def write(path: Path, header: list[str], rows: list[list[object]]) -> None:
    with path.open("w") as handle:
        handle.write("\n".join(header) + "\n")
        for row in rows:
            handle.write("\t".join(str(x) for x in row) + "\n")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--base", type=Path, default=HERE.parents[1])
    parser.add_argument("--version", default="v1")
    args = parser.parse_args()
    evo = args.base / "evolution"
    out = evo / "06_lineages" / "itol"
    out.mkdir(parents=True, exist_ok=True)

    species_of = {r["id"]: r["species"] for r in read_tsv(evo / "01_frozen_set" / f"v2r_intact_{args.version}.manifest.tsv")}
    membership = read_tsv(evo / "06_lineages" / "lineage_membership.tsv")
    lineage_of = {r["id"]: r["lineage"] for r in membership}
    in_final = {r["id"]: r["in_final_count"] == "1" for r in membership}
    tree_text = (evo / "04_gene_tree" / "v2r_classC.rooted.nwk").read_text()

    # ---- find the node of every lineage -----------------------------------------
    tree = tt.parse_newick(tree_text)
    tips = {n.name: n for n in leaves(tree)}
    members: dict[str, list[str]] = defaultdict(list)
    for pid, lineage in lineage_of.items():
        if lineage not in NOT_LINEAGES:
            members[lineage].append(pid)
    order = {n.name: i for i, n in enumerate(leaves(tree))}
    lineages = sorted(members, key=lambda lin: min(order[p] for p in members[lin]))   # tree order
    node_of = {}
    for lineage in lineages:
        node = mrca([tips[p] for p in members[lineage]])
        inside = [n.name for n in leaves(node) if n.name in species_of]
        assert sorted(inside) == sorted(members[lineage]), f"{lineage} is not one clade in the tree"
        node_of[lineage] = node
    final_counts = {lin: Counter(species_of[p] for p in members[lin] if in_final[p]) for lin in lineages}
    n_final = {lin: sum(final_counts[lin].values()) for lin in lineages}

    # ---- view 1: full tree ----------------------------------------------------------
    (out / "full_tree.nwk").write_text(clean(tree_text))
    strip = []
    for name in tips:
        if name in species_of:
            clade = MAJOR[species_of[name]]
            strip.append([clean(name), CLADE_COLOUR[clade], clade])
        elif name.startswith("OUT_"):
            strip.append([clean(name), OUTGROUP_COLOUR, "outgroup"])
        else:
            strip.append([clean(name), REFERENCE_COLOUR, "reference V2R"])
    legend = list(CLADE_COLOUR.items()) + [("outgroup", OUTGROUP_COLOUR), ("reference V2R", REFERENCE_COLOUR)]
    write(out / "full_major_clade_strip.txt",
          ["DATASET_COLORSTRIP", "SEPARATOR TAB", "DATASET_LABEL\tmajor clade", "COLOR\t#000000",
           "STRIP_WIDTH\t40", "MARGIN\t5", "BORDER_WIDTH\t0", "LEGEND_TITLE\tmajor clade",
           "LEGEND_SHAPES\t" + "\t".join("1" for _ in legend),
           "LEGEND_COLORS\t" + "\t".join(c for _, c in legend),
           "LEGEND_LABELS\t" + "\t".join(l for l, _ in legend), "DATA"], strip)
    write(out / "full_lineage_ranges.txt", ["TREE_COLORS", "SEPARATOR TAB", "DATA"],
          [[itol_id(node_of[lin]), "range", range_fill(i), lin] for i, lin in enumerate(lineages)])
    write(out / "full_lineage_text.txt",
          ["DATASET_TEXT", "SEPARATOR TAB", "DATASET_LABEL\tlineage names", "COLOR\t#000000", "DATA"],
          [[itol_id(node_of[lin]), lin, 1, "#1f1f1e", "bold", 2, 0] for lin in lineages])
    write(out / "full_collapse_lineages.txt", ["COLLAPSE", "DATA"], [[itol_id(node_of[lin])] for lin in lineages])

    # ---- view 2: lineage tree ---------------------------------------------------------
    tree = tt.parse_newick(tree_text)                 # fresh copy; this one gets cut down
    tips = {n.name: n for n in leaves(tree)}
    keep = set()
    for lineage in lineages:
        node = mrca([tips[p] for p in members[lineage]])
        node.children, node.name = [], lineage.replace("-", "_")
        keep.add(node.name)
    keep |= {name for name in tips if name.startswith(("OUT_", "REF_"))}

    result: dict[int, object] = {}                    # node -> its pruned version (or None)
    for node in tt.postorder(tree):
        if not node.children:
            result[id(node)] = node if node.name in keep else None
            continue
        kids = [result[id(c)] for c in node.children if result[id(c)] is not None]
        if not kids:
            result[id(node)] = None
        elif len(kids) == 1:                          # one branch left: merge it with the branch above
            kids[0].length += node.length
            result[id(node)] = kids[0]
        else:
            node.children = kids
            for kid in kids:
                kid.parent = node
            result[id(node)] = node
    reduced = result[id(tree)]
    reduced.parent, reduced.length = None, 0.0
    (out / "lineage_tree.nwk").write_text(tt.to_newick(reduced) + "\n")
    reduced_leaves = [n.name for n in leaves(reduced)]

    labels, pies, bars, heat = [], [], [], []
    for name in reduced_leaves:
        if name.startswith(("OUT_", "REF_")):
            labels.append([name, nice_outgroup(name)])
            continue
        lineage = next(lin for lin in lineages if lin.replace("-", "_") == name)
        counts = final_counts[lineage]
        n_species = sum(1 for s in MAJOR if counts[s])
        labels.append([name, f"{lineage}  ({n_final[lineage]} genes, {n_species} species, "
                             f"support {node_of[lineage].support or 'NA'})"])
        bars.append([name, n_final[lineage]])
        per_clade = Counter()
        for sp, n in counts.items():
            per_clade[MAJOR[sp]] += n
        pies.append([name, -1, 25] + [per_clade[c] for c in CLADE_COLOUR])
    species_order = [n.name for n in leaves(tt.parse_newick((evo / "config" / "species_timetree.nwk").read_text()))
                     if n.name in MAJOR]
    totals = Counter(species_of[p] for p in species_of if in_final[p])
    for name in reduced_leaves:
        if name.startswith(("OUT_", "REF_")):
            continue
        lineage = next(lin for lin in lineages if lin.replace("-", "_") == name)
        heat.append([name] + [round(100 * final_counts[lineage][s] / totals[s], 1) for s in species_order])
    short = [f"{s.split('_')[0][0]}. {s.split('_')[1]}" for s in species_order]

    write(out / "lineage_labels.txt", ["LABELS", "SEPARATOR TAB", "DATA"], labels)
    write(out / "lineage_size_bars.txt",
          ["DATASET_SIMPLEBAR", "SEPARATOR TAB", "DATASET_LABEL\tgenes per lineage", "COLOR\t#256abf",
           "WIDTH\t150", "DATA"], bars)
    write(out / "lineage_major_clade_pies.txt",
          ["DATASET_PIECHART", "SEPARATOR TAB", "DATASET_LABEL\tmajor-clade composition", "COLOR\t#000000",
           "FIELD_COLORS\t" + "\t".join(CLADE_COLOUR.values()),
           "FIELD_LABELS\t" + "\t".join(CLADE_COLOUR), "DATA"], pies)
    write(out / "lineage_heatmap.txt",
          ["DATASET_HEATMAP", "SEPARATOR TAB", "DATASET_LABEL\tshare of the species' repertoire (%)",
           "COLOR\t#256abf", "FIELD_LABELS\t" + "\t".join(short),
           "COLOR_MIN\t#ffffff", "COLOR_MAX\t#0d366b", "USE_MID_COLOR\t0", "DATA"], heat)

    print(f"{len(lineages)} lineages; lineage tree has {len(reduced_leaves)} leaves -> {out}")


if __name__ == "__main__":
    main()

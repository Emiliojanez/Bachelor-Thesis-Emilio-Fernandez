#!/usr/bin/env python3
"""
evo_04c_classify_tree.py — read the class C gene tree and answer two questions per protein.

Question 1: is it a V2R?   (column in_v2r_clade; v2r_group says which V2R lineage)
    The tree is rooted on the GABA-B receptors (the most distant class C family). The
    V2R clade is the largest clade that contains frozen proteins and NO outgroup. A frozen
    protein outside that clade groups with another class C family (CaSR, GPRC6A, T1R,
    mGluR) and is flagged `in_v2r_clade = 0`. Known V2Rs (IDs starting REF_) are the
    positive control. If a known V2R sits outside the main clade (mouse Vmn2r1, the
    divergent "family C" V2R, does), the outgroup-free clade around it is a second V2R
    lineage: its members count as V2R with v2r_group = "<gene>_like".

Question 2: is it part of a species-specific expansion?
    Inside the V2R clade, a species-specific clade is a clade whose members all come from
    one species (size >= 2). Such clades arose by duplication after that species split
    from the others in the dataset. Proteins outside them belong to lineages shared with
    other species.

Inputs
    evolution/04_gene_tree/v2r_classC.nwk               (from evo_04b_gene_tree.sh)
    evolution/01_frozen_set/v2r_intact_<version>.manifest.tsv
    evolution/02_qc/qc_table.tsv

Outputs (evolution/04_gene_tree/)
    v2r_classC.rooted.nwk         the same tree, rooted on GABA-B (use this for figures)
    v2r_clade_membership.tsv      per protein: in_v2r_clade, nearest outgroup families if
                                  outside, size of its species-specific clade
    species_specific_clades.tsv   per species: how much of the repertoire sits in
                                  species-specific clades, number and largest size
    counts_after_tree.tsv         per species: inclusive, strict (sequence tests),
                                  in V2R clade, strict AND in V2R clade
    classify_report.txt           rooting used, size and support of the V2R clade, warnings

No external packages needed.

Usage
    python workflow/scripts/evo_04c_classify_tree.py
"""
from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

ROOT_FAMILY = "GABAB"


class Node:
    __slots__ = ("name", "length", "support", "parent", "children",
                 "n_frozen", "n_out", "families", "species")

    def __init__(self) -> None:
        self.name: str = ""
        self.length: float = 0.0
        self.support: str = ""          # FastTree SH-like support of the branch above this node
        self.parent: Node | None = None
        self.children: list[Node] = []
        self.n_frozen = 0
        self.n_out = 0
        self.families: frozenset[str] = frozenset()
        self.species: frozenset[str] = frozenset()


def parse_newick(text: str) -> Node:
    """Iterative Newick parser; internal labels are read as branch supports.
    FastTree writes branch supports as internal node labels."""
    root = Node()
    node = root
    token = ""
    reading_length = False

    def flush(target: Node) -> None:
        nonlocal token, reading_length
        value = token.strip()
        if reading_length:
            target.length = float(value) if value else 0.0
        elif value:
            if target.children:
                target.support = value
            else:
                target.name = value.strip("'")
        token, reading_length = "", False

    for char in text.strip():
        if char == "(":
            child = Node()
            child.parent = node
            node.children.append(child)
            node = child
        elif char == ",":
            flush(node)
            sibling = Node()
            sibling.parent = node.parent
            node.parent.children.append(sibling)
            node = sibling
        elif char == ")":
            flush(node)
            node = node.parent
        elif char == ":":
            flush(node)
            reading_length = True
        elif char == ";":
            flush(node)
            break
        else:
            token += char
    return root


def postorder(root: Node) -> list[Node]:
    order: list[Node] = []
    stack = [root]
    while stack:
        current = stack.pop()
        order.append(current)
        stack.extend(current.children)
    return order[::-1]


def to_newick(root: Node) -> str:
    text: dict[int, str] = {}
    for node in postorder(root):
        label = node.name if not node.children else node.support
        inner = "(" + ",".join(text.pop(id(c)) for c in node.children) + ")" if node.children else ""
        branch = f":{node.length:.6g}" if node.parent is not None else ""
        text[id(node)] = f"{inner}{label}{branch}"
    return text[id(root)] + ";"


def reroot_on_branch(root: Node, below: Node) -> Node:
    """Put a new root in the middle of the branch above `below`.
    Every branch between `below` and the old root is flipped (parent <-> child)."""
    chain: list[Node] = []            # below, its parent,  up to the child of the old root
    current = below
    while current.parent is not None:
        chain.append(current)
        current = current.parent
    attrs = [(n.length, n.support) for n in chain]
    parents = [n.parent for n in chain]

    parents[0].children.remove(below)
    for i in range(1, len(chain)):            # flip every branch between `below` and the old root
        parents[i].children.remove(chain[i])
        chain[i].children.append(parents[i])
    for i in range(1, len(chain)):
        parents[i].parent = chain[i]
        parents[i].length, parents[i].support = attrs[i]

    new_root = Node()
    other = parents[0]
    new_root.children = [below, other]
    below.parent = other.parent = new_root
    below.length = other.length = attrs[0][0] / 2
    other.support = attrs[0][1]

    if len(root.children) == 1:               # old root now has one child: remove it
        child = root.children[0]
        child.length += root.length
        child.support = child.support or root.support
        child.parent = root.parent
        siblings = root.parent.children
        siblings[siblings.index(root)] = child
    return new_root


def annotate(root: Node, species_of: dict[str, str]) -> None:
    for node in postorder(root):
        if not node.children:
            is_out = node.name.startswith("OUT_")
            node.n_out = int(is_out)
            node.n_frozen = int(node.name in species_of)
            node.families = frozenset([node.name.split("_")[1]]) if is_out else frozenset()
            if node.name in species_of:
                node.species = frozenset([species_of[node.name]])
            else:                              
                # outgroups and references get a unique pseudo-species, so that no
                # "species-specific clade" can ever contain one
                node.species = frozenset([f"__{node.name}__"])
        else:
            node.n_out = sum(c.n_out for c in node.children)
            node.n_frozen = sum(c.n_frozen for c in node.children)
            node.families = frozenset().union(*(c.families for c in node.children))
            node.species = frozenset().union(*(c.species for c in node.children))


def main() -> None:
    base_default = Path(__file__).resolve().parents[2]
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--base", type=Path, default=base_default)
    parser.add_argument("--version", default="v1")
    parser.add_argument("--tree", type=Path, default=None, help="default: 04_gene_tree/v2r_classC.nwk")
    args = parser.parse_args()

    evo = args.base / "evolution"
    out = evo / "04_gene_tree"
    tree_path = args.tree or out / "v2r_classC.nwk"
    with (evo / "01_frozen_set" / f"v2r_intact_{args.version}.manifest.tsv").open() as handle:
        manifest = list(csv.DictReader(handle, delimiter="\t"))
    with (evo / "02_qc" / "qc_table.tsv").open() as handle:
        strict = {r["id"]: int(r["strict_provisional"]) for r in csv.DictReader(handle, delimiter="\t")}
    species_of = {m["id"]: m["species"] for m in manifest}
    report: list[str] = [f"tree: {tree_path}"]

    root = parse_newick(tree_path.read_text())
    tips = {n.name: n for n in postorder(root) if not n.children}
    missing = set(species_of) - set(tips)
    if missing:
        sys.exit(f"!! {len(missing)} frozen proteins are not in the tree (e.g. {sorted(missing)[:3]}); "
                 "tree and frozen set are from different versions")
    if not any(name.startswith(f"OUT_{ROOT_FAMILY}_") for name in tips):
        sys.exit(f"!! no OUT_{ROOT_FAMILY}_ sequences in the tree; cannot root")

    # Find the branch whose tips are exactly all GABA-B sequences (or exactly all
    # the others). If GABA-B is not one clade, root on one GABA-B sequence and warn.
    annotate(root, species_of)
    n_tips = len(tips)
    root_tips = [n for name, n in tips.items() if name.startswith(f"OUT_{ROOT_FAMILY}_")]
    counts: dict[int, tuple[int, int]] = {}
    for node in postorder(root):
        if not node.children:
            counts[id(node)] = (int(node in root_tips), 1)
        else:
            counts[id(node)] = (sum(counts[id(c)][0] for c in node.children),
                                sum(counts[id(c)][1] for c in node.children))
    branch = next((n for n in postorder(root) if n.parent is not None and counts[id(n)] in
                   ((len(root_tips), len(root_tips)), (0, n_tips - len(root_tips)))), None)
    if branch is None:
        branch = root_tips[0]
        report.append(f"WARNING: {ROOT_FAMILY} sequences are not one clade; rooted on {branch.name} alone")
    else:
        report.append(f"rooted on the branch separating {ROOT_FAMILY} ({len(root_tips)} sequences) from the rest")
    root = reroot_on_branch(root, branch)
    annotate(root, species_of)
    (out / "v2r_classC.rooted.nwk").write_text(to_newick(root) + "\n")

    # V2R clade = the clade with the most frozen proteins that contains no outgroup
    nodes = postorder(root)
    v2r = max((n for n in nodes if n.n_out == 0), key=lambda n: n.n_frozen)
    in_clade: set[str] = set()
    stack = [v2r]
    while stack:
        current = stack.pop()
        if current.children:
            stack.extend(current.children)
        elif current.name in species_of:
            in_clade.add(current.name)
    group = {pid: "main" for pid in in_clade}
    # Added after the first run, in which 8 proteins grouped with mouse Vmn2r1
    # (decisions log 2026-11-14).
    # A known V2R outside the main clade (mouse Vmn2r1, the divergent "family C" V2R) anchors a
    # second V2R lineage: the largest outgroup-free clade around that reference also counts as V2R.
    extra_groups: list[str] = []
    for name in sorted(n for n in tips if n.startswith("REF_")):
        current = tips[name]
        while current.parent is not None and current.parent.n_out == 0:
            current = current.parent
        if current is v2r or current.n_frozen == 0:
            continue
        label = name.split("_")[2] + "_like"
        members = [n.name for n in postorder(current) if not n.children and n.name in species_of]
        if any(m in in_clade for m in members):
            continue
        for pid in members:
            in_clade.add(pid)
            group[pid] = label
        extra_groups.append(f"{label}: {len(members)} frozen proteins in an outgroup-free clade with {name} "
                            f"(support {current.support or 'NA'})")
    share = len(in_clade) / len(species_of)
    sister_families = sorted(v2r.parent.families) if v2r.parent is not None else []
    n_main = sum(1 for g in group.values() if g == "main")
    report += [f"V2R family: {len(in_clade)} of {len(species_of)} frozen proteins ({share:.1%})",
               f"  main V2R clade: {n_main}"] + [f"  {line}" for line in extra_groups] + [
               f"support of the main V2R clade branch: {v2r.support or 'NA'}",
               f"outgroup families in the next larger clade: {', '.join(sister_families) or 'NA'}"]
    ref_tips = [name for name in tips if name.startswith("REF_")]
    ref_inside = []
    for name in ref_tips:                      # positive control: known V2Rs must sit inside
        current = tips[name]
        while current is not None and current is not v2r:
            current = current.parent
        if current is v2r or any(name.split("_")[2] + "_like" in line for line in extra_groups):
            ref_inside.append(name)
    if ref_tips:
        report.append(f"reference V2Rs inside the V2R family: {len(ref_inside)} of {len(ref_tips)}"
                      + ("" if len(ref_inside) == len(ref_tips) else
                         f"  <- WARNING, outside: {', '.join(sorted(set(ref_tips) - set(ref_inside)))}"))
    else:
        report.append("WARNING: no reference V2Rs (REF_) in the tree; no positive control")
    if share < 0.9:
        report.append("WARNING: V2R clade holds < 90 % of the frozen proteins. Check the rooted tree by eye: "
                      "an outgroup sequence placed inside the V2Rs splits the clade.")

    # Species-specific clades, searched from the top down: on each path the first
    # clade holding >= 2 proteins of one species only. Depends on which species are
    # sampled; use evo_04d for comparisons between species.
    clade_size = {pid: 1 for pid in in_clade}
    stack = [v2r]
    while stack:
        current = stack.pop()
        if len(current.species) == 1 and current.n_out == 0 and current.n_frozen >= 2:
            members = [n.name for n in postorder(current) if not n.children]
            for pid in members:
                clade_size[pid] = len(members)
        else:
            stack.extend(current.children)

    # per-protein table
    rows: list[dict[str, object]] = []
    for m in manifest:
        pid = m["id"]
        nearest = ""
        if pid not in in_clade:
            current = tips[pid]
            while current.parent is not None and current.n_out == 0:
                current = current.parent
            nearest = ",".join(sorted(current.families))
        rows.append({"id": pid, "species": m["species"], "tier": m["tier"],
                     "strict_provisional": strict[pid], "in_v2r_clade": int(pid in in_clade),
                     "v2r_group": group.get(pid, ""),
                     "nearest_outgroup_families": nearest,
                     "species_specific_clade_size": clade_size.get(pid, "")})
    with (out / "v2r_clade_membership.tsv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), delimiter="\t")
        writer.writeheader()
        writer.writerows(rows)

    # per-species table
    counts_rows: list[dict[str, object]] = []
    clade_rows: list[dict[str, object]] = []
    for species in dict.fromkeys(m["species"] for m in manifest):
        sp = [r for r in rows if r["species"] == species]
        inside = [r for r in sp if r["in_v2r_clade"]]
        sizes = [int(r["species_specific_clade_size"]) for r in inside]
        in_specific = sum(1 for s in sizes if s >= 2)
        counts_rows.append({"species": species, "tier": sp[0]["tier"], "inclusive": len(sp),
                            "strict_provisional": sum(int(r["strict_provisional"]) for r in sp),
                            "in_v2r_clade": len(inside),
                            "strict_and_in_v2r_clade": sum(int(r["strict_provisional"]) for r in inside)})
        clade_rows.append({"species": species, "tier": sp[0]["tier"], "v2r_in_clade": len(inside),
                           "in_species_specific_clades": in_specific,
                           "fraction_species_specific": round(in_specific / len(inside), 3) if inside else "",
                           "n_species_specific_clades": round(sum(1 / s for s in sizes if s >= 2)),
                           "largest_species_specific_clade": max(sizes, default="")})
    for name, table in (("counts_after_tree.tsv", counts_rows), ("species_specific_clades.tsv", clade_rows)):
        with (out / name).open("w", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(table[0]), delimiter="\t")
            writer.writeheader()
            writer.writerows(table)

    outside = [r for r in rows if not r["in_v2r_clade"]]
    report.append(f"frozen proteins outside the V2R clade: {len(outside)}")
    report += [f"  {r['id']}\tgroups with: {r['nearest_outgroup_families']}" for r in outside[:50]]
    (out / "classify_report.txt").write_text("\n".join(report) + "\n")
    print("\n".join(report[:10]))
    print(f"tables -> {out}")


if __name__ == "__main__":
    main()

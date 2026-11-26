#!/usr/bin/env python3
"""
evo_08a_reconcile_inputs.py — prepare the gene tree and the species trees for Notung.

Why this step exists
    Reconciliation compares the V2R gene tree with the species tree and explains the
    difference as gene duplications and losses on the branches of the species tree.
    The gene tree from step 04 cannot go into Notung as it is:
      - it contains the class C outgroups and three mouse V2Rs, which are not part of
        any of the 13 species;
      - it contains every frozen protein, while the counts we want to explain are the
        final counts (strict, locus-clean, once per locus; evo_05);
      - Notung reads the species of a gene from its name, and 24 of our IDs contain
        apostrophes, which Newick readers handle badly.
    So this script makes a clean copy. Nothing in steps 01-07 is changed.

What it does
    1. Reads the rooted class C tree (04_gene_tree/v2r_classC.rooted.nwk).
    2. Keeps only proteins that are in the final count (05_comparative/final_set.tsv).
       Removing tips leaves nodes with a single child; those are dissolved and their two
       branch lengths added. The branch that remains gets the HIGHER of the two support
       values: after pruning, both old branches split the kept genes in the same way, so
       the better-supported one is the evidence for that split.
       Where FastTree left a node with three children (identical sequences), it is split
       into two-child nodes joined by weak, zero-length branches (Notung needs a binary tree).
    3. Renames every leaf to  g00001_Eubmac  (running number + species code). Notung's
       "postfix" format reads the species from the text after the last underscore.
       id_map.tsv translates the new names back to the frozen IDs.
    4. Writes the species trees with the same six-letter codes:
         species_main.nwk   topology of config/species_timetree.nwk (TimeTree)
         species_alt.nwk    topology of config/species_topology_alt.nwk (the other
                            arrangement of Iguania, Anguimorpha and snakes)
       Notung gets them without branch lengths and without internal labels (it only
       needs the branching order). The *.named.nwk copies carry clade names for the
       internal nodes; evo_08c and evo_08d use those to label the results.
    5. Cuts out the clade of lineage A6 (136 genes) as a small practice tree, for
       learning Notung in its graphical interface and for a quick first test run.

Inputs   evolution/04_gene_tree/v2r_classC.rooted.nwk
         evolution/05_comparative/final_set.tsv
         evolution/06_lineages/lineage_membership.tsv
         evolution/config/species_sets.tsv, species_timetree.nwk, species_topology_alt.nwk
Outputs  evolution/08_reconciliation/inputs/
           v2r_final.nwk                 gene tree for Notung (final-count genes only)
           id_map.tsv                    new leaf name -> frozen ID, species, lineage
           species_main.nwk, species_alt.nwk              for Notung
           species_main.named.nwk, species_alt.named.nwk  with clade names, for 08c/08d
           practice_A6.nwk               small practice tree (same naming)
           prepare_report.txt            what was kept and removed, and checks
No external packages needed (reuses the Newick reader of evo_04c).

Usage    python workflow/scripts/evo_08a_reconcile_inputs.py
"""
from __future__ import annotations

import argparse
import csv
import importlib.util
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
# The Newick reader/writer lives in evo_04c; load it the same way evo_06 does.
_spec = importlib.util.spec_from_file_location("tree_tools", HERE / "evo_04c_classify_tree.py")
tt = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(tt)
Node = tt.Node

# Names for the internal nodes of the species tree, keyed by the set of species codes
# below the node. Only used to make the result tables readable; a clade not listed
# here is named by joining its species codes.
CLADE_NAMES: dict[frozenset[str], str] = {
    frozenset({"Corcil", "Eubmac", "Podmur", "Rhiflo", "Anocar", "Pogvit", "Furpar", "Helsus",
               "Rhilal", "Liaoli", "Croada", "Najnaj", "Thaele"}): "Squamata",
    frozenset({"Corcil", "Eubmac"}): "Gekkota",
    frozenset({"Podmur", "Rhiflo", "Anocar", "Pogvit", "Furpar", "Helsus",
               "Rhilal", "Liaoli", "Croada", "Najnaj", "Thaele"}): "Unidentata",
    frozenset({"Podmur", "Rhiflo"}): "Lacertoidea",
    frozenset({"Anocar", "Pogvit", "Furpar", "Helsus",
               "Rhilal", "Liaoli", "Croada", "Najnaj", "Thaele"}): "Toxicofera",
    frozenset({"Anocar", "Pogvit", "Furpar"}): "Iguania",
    frozenset({"Pogvit", "Furpar"}): "Acrodonta",
    frozenset({"Anocar", "Pogvit", "Furpar", "Helsus"}): "Iguania+Anguimorpha",
    frozenset({"Helsus", "Rhilal", "Liaoli", "Croada", "Najnaj", "Thaele"}): "Anguimorpha+Serpentes",
    frozenset({"Rhilal", "Liaoli", "Croada", "Najnaj", "Thaele"}): "Serpentes",
    frozenset({"Liaoli", "Croada", "Najnaj", "Thaele"}): "Alethinophidia",
    frozenset({"Croada", "Najnaj", "Thaele"}): "Colubroidea",
    frozenset({"Najnaj", "Thaele"}): "Thamnophis+Naja",
}


# ---------------------------------------------------------------- small helpers

def read_tsv(path: Path) -> list[dict[str, str]]:
    """Read a tab-separated file with a header line into a list of dicts."""
    with open(path, newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def leaves(root: Node) -> list[Node]:
    """All leaves below (and including) `root`, in tree order."""
    return [n for n in tt.postorder(root) if not n.children]


def support_value(node: Node) -> float:
    """FastTree support of the branch above `node` as a number (missing = 0)."""
    try:
        return float(node.support)
    except ValueError:
        return 0.0


def prune_to(root: Node, keep: set[str]) -> Node:
    """Remove every leaf whose name is not in `keep`, then tidy up the tree.

    Tidying means: internal nodes left without children are removed, and nodes left with
    a single child are dissolved (child takes their place, branch lengths are added, the
    higher support of the two branches is kept). Returns the new root, which may be a
    node further down if the old root ended up with one child.
    """
    # First pass, from the leaves upwards (children are always handled before their
    # parent): a child survives if it is a kept leaf, or an internal node that still has
    # children. An internal node whose whole subtree was removed has no children left by
    # the time its parent is looked at, so it disappears too.
    for node in tt.postorder(root):
        if node.children:
            node.children = [c for c in node.children if c.children or c.name in keep]
    # Second pass: dissolve single-child nodes.
    for node in tt.postorder(root):
        for i, child in enumerate(node.children):
            while len(child.children) == 1:
                only = child.children[0]
                only.length += child.length
                if support_value(child) > support_value(only):
                    only.support = child.support
                only.parent = node
                child = only
            node.children[i] = child
            child.parent = node
    # The root itself may now have a single child: move the root down.
    while len(root.children) == 1:
        root = root.children[0]
        root.parent = None
        root.length = 0.0
    return root


def resolve_multifurcations(root: Node) -> int:
    """Turn every node with more than two children into a ladder of two-child nodes.

    FastTree leaves a node with three or more children where sequences are identical
    (all branch lengths 0). Notung's rearrangement needs a binary tree. The new branches
    get length 0 and support 0: they are weak by construction, so Notung is free to
    rearrange them, and for identical sequences of one species every resolution gives
    the same number of duplications anyway. Returns how many nodes were resolved.
    """
    resolved = 0
    for node in tt.postorder(root):
        while len(node.children) > 2:
            first, second = node.children[0], node.children[1]
            joint = Node()
            joint.length, joint.support = 0.0, "0"
            joint.parent = node
            joint.children = [first, second]
            first.parent = second.parent = joint
            node.children = [joint] + node.children[2:]
            resolved += 1
    return resolved


def name_species_tree(root: Node, code_of: dict[str, str]) -> None:
    """Replace species names by codes at the tips and give internal nodes clade names."""
    for node in tt.postorder(root):
        node.length = 0.0
        node.support = ""
        if not node.children:
            name = node.name.strip("'")
            if name not in code_of:
                sys.exit(f"!! species '{name}' in the species tree is not in species_sets.tsv")
            node.name = code_of[name]
    for node in tt.postorder(root):
        if node.children:
            below = frozenset(leaf.name for leaf in leaves(node))
            node.name = CLADE_NAMES.get(below, "+".join(sorted(below)))


def species_newick(root: Node, with_internal_names: bool) -> str:
    """Write a species tree as plain Newick: topology only, optionally with clade names."""
    def write(node: Node) -> str:
        if not node.children:
            return node.name
        inner = "(" + ",".join(write(c) for c in node.children) + ")"
        return inner + (node.name if with_internal_names else "")
    return write(root) + ";"


def gene_newick(root: Node) -> str:
    """Write the gene tree with branch lengths and supports as internal labels.

    Supports stay where FastTree put them (as the name of the internal node), which is
    what Notung's  --edgeweights name  option expects.
    """
    return tt.to_newick(root)


def mrca(root: Node, names: set[str]) -> Node:
    """Smallest clade that contains all leaves whose names are in `names`.

    One pass from the leaves upwards counts how many of the wanted leaves sit below each
    node; the first node (lowest in the tree) that has all of them is the answer.
    """
    hits: dict[int, int] = {}
    for node in tt.postorder(root):
        if node.children:
            hits[id(node)] = sum(hits[id(c)] for c in node.children)
        else:
            hits[id(node)] = int(node.name in names)
        if hits[id(node)] == len(names):
            return node
    return root


# ---------------------------------------------------------------- main

def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("--base", default=str(HERE.parents[1]), help="project root")
    ap.add_argument("--practice-lineage", default="A6",
                    help="lineage cut out as the small practice tree (default A6)")
    args = ap.parse_args()

    evo = Path(args.base) / "evolution"
    out = evo / "08_reconciliation" / "inputs"
    out.mkdir(parents=True, exist_ok=True)
    report: list[str] = []

    # Species codes (Eublepharis_macularius -> Eubmac) and the reverse.
    sets = read_tsv(evo / "config" / "species_sets.tsv")
    code_of = {r["species"]: r["code"] for r in sets}

    # Which proteins are in the final count, and which lineage each belongs to.
    final = {r["id"]: r["species"] for r in read_tsv(evo / "05_comparative" / "final_set.tsv")
             if r["in_final_count"] == "1"}
    lineage_of = {r["id"]: r["lineage"] for r in read_tsv(evo / "06_lineages" / "lineage_membership.tsv")}

    # ---- gene tree ---------------------------------------------------------------
    tree = tt.parse_newick((evo / "04_gene_tree" / "v2r_classC.rooted.nwk").read_text())
    all_leaves = [leaf.name for leaf in leaves(tree)]
    removed = Counter("outgroup" if n.startswith("OUT_") else
                      "mouse reference" if n.startswith("REF_") else
                      "not in final count" for n in all_leaves if n not in final)
    tree = prune_to(tree, set(final))
    kept = [leaf.name for leaf in leaves(tree)]
    missing = set(final) - set(kept)
    if missing:
        sys.exit(f"!! {len(missing)} final-count proteins are not in the tree, e.g. {sorted(missing)[:3]}")
    n_resolved = resolve_multifurcations(tree)
    bad = [n for n in tt.postorder(tree) if n.children and len(n.children) != 2]
    if bad:
        sys.exit(f"!! pruned gene tree is not binary at {len(bad)} nodes; Notung needs a binary tree")

    # New, safe leaf names: g00001_Eubmac. The number follows tree order.
    id_rows = []
    for i, leaf in enumerate(leaves(tree), start=1):
        species = final[leaf.name]
        new = f"g{i:05d}_{code_of[species]}"
        id_rows.append({"leaf": new, "frozen_id": leaf.name, "species": species,
                        "code": code_of[species], "lineage": lineage_of.get(leaf.name, "")})
        leaf.name = new
    (out / "v2r_final.nwk").write_text(gene_newick(tree) + "\n")
    with open(out / "id_map.tsv", "w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(id_rows[0]), delimiter="\t")
        writer.writeheader()
        writer.writerows(id_rows)

    report.append(f"gene tree: {len(all_leaves)} leaves in the class C tree, {len(kept)} kept (final count)")
    for reason, n in removed.most_common():
        report.append(f"  removed {n:5d}  {reason}")
    report.append(f"nodes with >2 children (identical sequences) resolved with weak zero-length branches: {n_resolved}")
    per_species = Counter(r["species"] for r in id_rows)
    report.append("kept per species: " + ", ".join(f"{code_of[s]} {n}" for s, n in per_species.most_common()))
    weak = sum(1 for n in tt.postorder(tree) if n.children and n.parent is not None and support_value(n) < 0.9)
    internal = sum(1 for n in tt.postorder(tree) if n.children and n.parent is not None)
    report.append(f"internal branches: {internal}; with support < 0.9: {weak} ({weak / internal:.0%}) "
                  "-> these are the branches Notung may rearrange at threshold 0.9")

    # ---- practice tree -------------------------------------------------------------
    members = {r["leaf"] for r in id_rows if r["lineage"] == args.practice_lineage}
    if members:
        clade = mrca(tree, members)
        size = len(leaves(clade))
        saved_parent, saved_length = clade.parent, clade.length
        clade.parent, clade.length = None, 0.0           # write it as a tree of its own
        (out / f"practice_{args.practice_lineage}.nwk").write_text(gene_newick(clade) + "\n")
        clade.parent, clade.length = saved_parent, saved_length
        report.append(f"practice tree: lineage {args.practice_lineage}, {len(members)} genes, "
                      f"clade written with {size} leaves")

    # ---- species trees ---------------------------------------------------------------
    for label, source in (("main", "species_timetree.nwk"), ("alt", "species_topology_alt.nwk")):
        sp_tree = tt.parse_newick((evo / "config" / source).read_text())
        name_species_tree(sp_tree, code_of)
        codes = {leaf.name for leaf in leaves(sp_tree)}
        if codes != set(code_of.values()):
            sys.exit(f"!! {source}: species differ from species_sets.tsv: {codes ^ set(code_of.values())}")
        if any(len(n.children) not in (0, 2) for n in tt.postorder(sp_tree)):
            sys.exit(f"!! {source} is not binary")
        (out / f"species_{label}.nwk").write_text(species_newick(sp_tree, False) + "\n")
        (out / f"species_{label}.named.nwk").write_text(species_newick(sp_tree, True) + "\n")
        report.append(f"species tree '{label}' from {source}: {species_newick(sp_tree, True)}")

    (out / "prepare_report.txt").write_text("\n".join(report) + "\n")
    print("\n".join(report))
    print(f"-> {out}")


if __name__ == "__main__":
    main()

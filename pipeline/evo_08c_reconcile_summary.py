#!/usr/bin/env python3
"""
evo_08c_reconcile_summary.py — count duplications and losses on every branch of the species tree.

The question
    Where on the squamate tree did V2R genes get copied, and where were they lost?
    Notung (evo_08b) has already done the hard part: it moved the weakly supported branches
    of the gene tree to where they give the fewest events. This script reads the resulting
    trees and turns each one into tables a reader can use.

How the events are counted (the standard "LCA mapping", Goodman et al. 1979; Page 1994)
    Every gene-tree node is placed on the species tree at the most recent common ancestor
    (LCA) of the species below it. A leaf sits on its own species.
      - A node is a DUPLICATION if it sits on the same species-tree node as one of its two
        children: the gene was copied inside that ancestral species.
        Otherwise it is a SPECIATION: its two children went separate ways when the
        species split.
      - LOSSES: if a child sits further down the species tree than expected, the gene
        lineage skipped some speciations, and at each skipped split one daughter species
        received no copy. Each of those is a loss in that daughter lineage.
    Every event is booked on the branch LEADING TO the species-tree node where it happened.
    Duplications booked on the root (Squamata) happened in the squamate ancestor or before
    it; the data cannot tell those two apart.

    The script counts the events itself instead of parsing Notung's report files (their
    format is not documented in detail). For binary trees this counting is exactly what
    Notung's reconciliation does, so the totals must agree with Notung's own numbers; the
    script checks that wherever it can read them.

Gene copies in ancestors
    copies_end(X)   number of V2R copies in species/ancestor X just before it split
                    (for a living species: its final count).
    copies_start(X) copies that arrived in X from its parent = copies_end(parent).
    Bookkeeping that must hold on every branch:
        copies_end = copies_start + duplications - losses
    The script stops with an error if it does not. copies_end at the root is the estimated
    V2R repertoire of the squamate ancestor (a minimum: genes lost in all 13 lineages
    leave no trace).

Runs that are summarised
    baseline_main, baseline_alt   the gene tree from evo_08a as it is (no rearrangement),
                                  counted on the two species trees. Needs no Notung, and
                                  must agree with Notung's reconcile_main / reconcile_alt.
    every folder in 08_reconciliation/notung/ that contains a tree (reconcile_*, rearr080_*,
                                  rearr090_*, rearr095_*). The practice_* runs are only included
                                  when named with --runs (they are a test, not a result).
    "_alt" in a run name means the alternative species tree; everything else uses "main".

Inputs   evolution/08_reconciliation/inputs/   (evo_08a)
         evolution/08_reconciliation/notung/   (evo_08b, optional)
         evolution/05_comparative/counts_final.tsv  (tip counts must match these)
Outputs  evolution/08_reconciliation/results/<run>/
           events_by_branch.tsv               per branch: duplications, losses, copies
           events_by_branch_and_lineage.tsv   the same split by the 14 deep lineages (evo_06)
           copies_by_node_and_lineage.tsv     copies of each lineage in every ancestor
           checks.txt                         what was checked and the result
         evolution/08_reconciliation/results/
           runs_overview.tsv                  one line per run: totals, D/L score, ancestor size,
                                              agreement with Notung
           runs_by_branch.tsv                 long table run x branch, for the sensitivity check
No external packages needed.

Usage    python workflow/scripts/evo_08c_reconcile_summary.py
         python workflow/scripts/evo_08c_reconcile_summary.py --runs baseline_main rearr090_main
"""
from __future__ import annotations

import argparse
import csv
import importlib.util
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _load(name: str, file: str):
    """Load another script of this folder as a module (same trick as evo_06)."""
    spec = importlib.util.spec_from_file_location(name, HERE / file)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


tt = _load("tree_tools", "evo_04c_classify_tree.py")      # Newick reader/writer
prep = _load("reconcile_inputs", "evo_08a_reconcile_inputs.py")  # pruning helpers
Node = tt.Node

LEAF_RE = re.compile(r"g\d{5}_[A-Z][a-z]{5}")   # our leaf names, e.g. g00042_Helsus
DUP_COST, LOSS_COST = 1.5, 1.0                    # Notung defaults, used for the D/L score


# ---------------------------------------------------------------- species tree

class SpeciesTree:
    """The species tree with the lookups the counting needs (parent, depth, LCA, siblings)."""

    def __init__(self, text: str) -> None:
        # In the *.named.nwk files the internal labels are clade names; the shared
        # Newick reader stores internal labels in .support, so copy them into .name.
        self.root = tt.parse_newick(text)
        self.nodes: dict[str, Node] = {}
        self.depth: dict[str, int] = {}
        for node in reversed(tt.postorder(self.root)):        # parents before children
            if node.children:
                node.name = node.support.strip("'")
            if node.name in self.nodes:
                sys.exit(f"!! species tree has two nodes called {node.name}")
            self.nodes[node.name] = node
            self.depth[node.name] = 0 if node.parent is None else self.depth[node.parent.name] + 1
        self.order = [n.name for n in reversed(tt.postorder(self.root))]   # root first
        self.tips = [n.name for n in tt.postorder(self.root) if not n.children]

    def parent(self, name: str) -> str | None:
        node = self.nodes[name].parent
        return node.name if node is not None else None

    def sibling(self, name: str) -> str:
        parent = self.nodes[name].parent
        return next(c.name for c in parent.children if c.name != name)

    def lca(self, a: str, b: str) -> str:
        """Most recent common ancestor of two species-tree nodes."""
        while self.depth[a] > self.depth[b]:
            a = self.parent(a)
        while self.depth[b] > self.depth[a]:
            b = self.parent(b)
        while a != b:
            a, b = self.parent(a), self.parent(b)
        return a

    def path_down(self, top: str, bottom: str) -> list[str]:
        """Species-tree nodes from just below `top` down to `bottom` (both ends: top
        excluded, bottom included). Empty if top == bottom."""
        path = []
        while bottom != top:
            path.append(bottom)
            bottom = self.parent(bottom)
            if bottom is None:
                sys.exit("!! path_down: 'bottom' is not below 'top' (bug)")
        return path[::-1]


# ---------------------------------------------------------------- reading a gene tree

def newick_text(path: Path) -> str:
    """Read a Newick file and drop comments in square brackets.

    Some programs (Notung among them, in NHX mode) write annotations such as
    [&&NHX:S=Eubmac:D=Y] into the tree. They contain ":" and would be mistaken for branch
    lengths, and nothing in them is needed here, so they are removed before parsing.
    """
    return re.sub(r"\[[^\]]*\]", "", path.read_text())


def read_gene_tree(path: Path, expected: set[str]) -> Node:
    """Read a (possibly Notung-written) gene tree and reduce leaf labels to our IDs.

    Notung may decorate names or add loss leaves; every leaf label is searched for a
    g00001_Code ID, leaves without one (loss nodes) are removed, and the tree is tidied
    with the same pruning used in evo_08a. The leaf set must equal the input leaf set.
    """
    root = tt.parse_newick(newick_text(path))
    for leaf in prep.leaves(root):
        match = LEAF_RE.search(leaf.name)
        leaf.name = match.group(0) if match else ""
    root = prep.prune_to(root, expected)
    prep.resolve_multifurcations(root)
    found = {leaf.name for leaf in prep.leaves(root)}
    if found != expected:
        sys.exit(f"!! {path}: leaves differ from the input tree "
                 f"({len(expected - found)} missing, {len(found - expected)} unexpected)")
    return root


# ---------------------------------------------------------------- the counting

def reconcile(gene_root: Node, sp: SpeciesTree, lineage_of_leaf: dict[str, str]) -> dict:
    """LCA reconciliation of a binary gene tree with the species tree.

    Returns per species-tree node: duplications, losses (each also split by lineage) and
    the number of copies at its end (also by lineage). See the module docstring for the
    logic; the comments below follow it step by step.
    """
    where: dict[int, str] = {}          # gene node -> species-tree node it sits on
    lineage: dict[int, str] = {}        # gene node -> its lineage, or "mixed"
    dup = Counter()                     # species node -> duplications on the branch into it
    loss = Counter()                    # species node -> losses on the branch into it
    dup_lin = defaultdict(Counter)      # species node -> lineage -> duplications
    loss_lin = defaultdict(Counter)
    copies = Counter()                  # species node -> copies at its end
    copies_lin = defaultdict(Counter)

    for g in tt.postorder(gene_root):   # children are always handled before parents
        if not g.children:
            code = g.name.rsplit("_", 1)[1]
            where[id(g)] = code
            lineage[id(g)] = lineage_of_leaf.get(g.name, "")
            copies[code] += 1                       # a leaf is one copy in a living species
            copies_lin[code][lineage[id(g)]] += 1
            continue

        a, b = g.children
        X = sp.lca(where[id(a)], where[id(b)])
        where[id(g)] = X
        kinds = {lineage[id(a)], lineage[id(b)]}
        lineage[id(g)] = kinds.pop() if len(kinds) == 1 else "mixed"
        is_dup = X in (where[id(a)], where[id(b)])

        if is_dup:
            dup[X] += 1
            dup_lin[X][lineage[id(g)]] += 1
        else:
            # A speciation is one copy present at the end of X, which then splits.
            copies[X] += 1
            copies_lin[X][lineage[id(g)]] += 1

        for c in (a, b):
            Y = where[id(c)]
            path = sp.path_down(X, Y)          # X excluded, Y included
            # After a speciation at X the child's copy correctly enters the first node of
            # the path; it is missing from the sibling of every LATER node on the path.
            # After a duplication at X both copies should enter both daughters of X, so the
            # copy is missing from the sibling of EVERY node on the path.
            lost_at = path[1:] if not is_dup else path
            for node in lost_at:
                missing = sp.sibling(node)
                loss[missing] += 1
                loss_lin[missing][lineage[id(c)]] += 1
            # Every species node the copy passes through without a node of its own in the
            # gene tree still holds that copy at its end (a speciation where one daughter
            # lost it). For a duplication this includes X itself, because the copy that
            # leads to c exists at the end of X but c sits further down.
            passed = path[:-1] if not is_dup else ([X] + path[:-1] if path else [])
            for node in passed:
                copies[node] += 1
                copies_lin[node][lineage[id(c)]] += 1

    return {"dup": dup, "loss": loss, "dup_lin": dup_lin, "loss_lin": loss_lin,
            "copies": copies, "copies_lin": copies_lin, "root_on": where[id(gene_root)]}


# ---------------------------------------------------------------- checks

def notung_numbers(run_dir: Path) -> dict[str, float]:
    """Read Notung's own totals from its *.parsable.txt file (written by --parsable).

    The first line holds the values, the second line their names; the ones used here are
    Cost (the D/L score), nD (duplications) and nL (losses). Returns an empty dict if the
    file is missing or looks different.
    """
    for file in sorted(run_dir.glob("*.parsable.txt")):
        lines = [l for l in file.read_text(errors="replace").splitlines() if l.strip()]
        if len(lines) < 2:
            continue
        values, names = lines[0].split("\t"), [n.strip() for n in lines[1].split("\t")]
        table = dict(zip(names, values))
        try:
            return {"D": float(table["nD"]), "L": float(table["nL"]), "score": float(table["Cost"])}
        except (KeyError, ValueError):
            continue
    return {}


def find_tree_file(run_dir: Path) -> Path | None:
    """The tree Notung wrote into a run folder (the only file that is a Newick tree)."""
    skip = (".ntglog", ".txt", ".csv", ".html", ".png")   # Notung's reports; the tree has no ending
    candidates = [f for f in sorted(run_dir.iterdir())
                  if f.is_file() and not f.name.endswith(skip)
                  and f.read_text(errors="replace").lstrip().startswith("(")]
    return candidates[0] if candidates else None


# ---------------------------------------------------------------- main

def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("--base", default=str(HERE.parents[1]), help="project root")
    ap.add_argument("--runs", nargs="*", help="only these runs (default: all that exist)")
    args = ap.parse_args()

    rec = Path(args.base) / "evolution" / "08_reconciliation"
    inp, out = rec / "inputs", rec / "results"
    out.mkdir(parents=True, exist_ok=True)

    id_map = prep.read_tsv(inp / "id_map.tsv")
    lineage_of_leaf = {r["leaf"]: r["lineage"] for r in id_map}
    all_leaves = set(lineage_of_leaf)
    species_trees = {t: SpeciesTree((inp / f"species_{t}.named.nwk").read_text()) for t in ("main", "alt")}
    final_count = {}
    code_of = {r["species"]: r["code"] for r in prep.read_tsv(Path(args.base) / "evolution" / "config" / "species_sets.tsv")}
    for r in prep.read_tsv(Path(args.base) / "evolution" / "05_comparative" / "counts_final.tsv"):
        final_count[code_of[r["species"]]] = int(r["strict_locus_clean"])

    # Collect the runs: the two baselines plus every Notung folder that has a tree.
    runs: list[tuple[str, Path, Path | None]] = [
        ("baseline_main", inp / "v2r_final.nwk", None),
        ("baseline_alt", inp / "v2r_final.nwk", None)]
    notung_dir = rec / "notung"
    if notung_dir.is_dir():
        for run_dir in sorted(p for p in notung_dir.iterdir() if p.is_dir()):
            tree_file = find_tree_file(run_dir)
            if tree_file is None:
                print(f"[{run_dir.name}] no tree file yet, skipped")
                continue
            runs.append((run_dir.name, tree_file, run_dir))
    if args.runs:
        runs = [r for r in runs if r[0] in args.runs]
    else:
        # The practice runs (lineage A6) are only a test of the setup: they are summarised
        # when named with --runs, but stay out of the overview tables by default.
        runs = [r for r in runs if not r[0].startswith("practice")]

    overview, by_branch_all = [], []
    for run, tree_file, run_dir in runs:
        topology = "alt" if run.endswith("_alt") else "main"
        sp = species_trees[topology]
        practice = run.startswith("practice")
        expected = ({LEAF_RE.search(l.name).group(0) for l in prep.leaves(tt.parse_newick(newick_text(tree_file)))
                     if LEAF_RE.search(l.name)} if practice else all_leaves)
        gene = read_gene_tree(tree_file, expected)
        res = reconcile(gene, sp, lineage_of_leaf)
        checks: list[str] = [f"run {run}: tree {tree_file}", f"species tree: {topology}"]

        # ---- check 1: copies at the tips = genes per species in the tree (= final counts)
        leaf_counts = Counter(name.rsplit("_", 1)[1] for name in expected)
        for code in sp.tips:
            if res["copies"][code] != leaf_counts[code]:
                sys.exit(f"!! [{run}] copies at tip {code} = {res['copies'][code]}, leaves = {leaf_counts[code]} (bug)")
            if not practice and leaf_counts[code] != final_count[code]:
                sys.exit(f"!! [{run}] {code}: {leaf_counts[code]} genes in the tree, final count {final_count[code]}")
        checks.append("tip copies equal the genes per species in the tree"
                      + ("" if practice else " and the final counts (evo_05)") + ": OK")

        # ---- check 2: bookkeeping on every branch
        rows = []
        for name in sp.order:
            parent = sp.parent(name)
            start = 1 if parent is None else res["copies"][parent]
            if parent is None and res["root_on"] != name:
                start = 0          # the gene tree's root sits below the species root (practice trees)
            end = res["copies"][name]
            D, L = res["dup"][name], res["loss"][name]
            # On the root the "copies at the start" is the single ancestral gene the
            # whole tree descends from, so the same rule applies there too.
            if (parent is not None or res["root_on"] == name) and end != start + D - L:
                sys.exit(f"!! [{run}] bookkeeping fails on branch {name}: {start} + {D} - {L} != {end} (bug)")
            rows.append({"branch": name, "parent": parent or "", "tip": int(not sp.nodes[name].children),
                         "duplications": D, "losses": L, "copies_start": start, "copies_end": end,
                         "net_change": end - start})
        checks.append("copies_end = copies_start + duplications - losses on every branch: OK")

        total_D = sum(res["dup"].values())
        total_L = sum(res["loss"].values())
        score = DUP_COST * total_D + LOSS_COST * total_L
        checks.append(f"total: {total_D} duplications, {total_L} losses, D/L score {score:g}")

        # ---- check 3: agreement with Notung's own numbers (where they can be read)
        agree = ""
        reference_dir = run_dir
        if run.startswith("baseline"):     # the baselines must match Notung's plain reconciliation
            reference_dir = notung_dir / f"reconcile_{topology}"
        if reference_dir is not None and reference_dir.is_dir():
            theirs = notung_numbers(reference_dir)
            if theirs:
                same = all(abs(theirs[k] - v) < 1e-6 for k, v in
                           (("D", total_D), ("L", total_L), ("score", score)) if k in theirs)
                agree = "yes" if same else "NO"
                checks.append(f"Notung's numbers in {reference_dir.name}: {theirs} -> agree: {agree}")
                if not same:
                    checks.append("  !! disagreement: compare by opening the tree in Notung's interface "
                                  "(the counting rules may differ, e.g. for weak branches or the root)")
            else:
                agree = "not readable"
                checks.append(f"could not find duplication/loss totals in {reference_dir.name}; "
                              "compare by hand with the numbers Notung shows")

        # ---- write the per-run tables
        run_out = out / run
        run_out.mkdir(parents=True, exist_ok=True)
        write_tsv(run_out / "events_by_branch.tsv", rows)
        lineages = sorted({l for c in list(res["dup_lin"].values()) + list(res["loss_lin"].values())
                           + list(res["copies_lin"].values()) for l in c})
        lin_rows = [{"branch": name, "lineage": lin, "duplications": res["dup_lin"][name][lin],
                     "losses": res["loss_lin"][name][lin]}
                    for name in sp.order for lin in lineages
                    if res["dup_lin"][name][lin] or res["loss_lin"][name][lin]]
        write_tsv(run_out / "events_by_branch_and_lineage.tsv", lin_rows,
                  ["branch", "lineage", "duplications", "losses"])
        copy_rows = [{"node": name, **{lin: res["copies_lin"][name][lin] for lin in lineages}}
                     for name in sp.order]
        write_tsv(run_out / "copies_by_node_and_lineage.tsv", copy_rows, ["node"] + lineages)
        (run_out / "checks.txt").write_text("\n".join(checks) + "\n")

        root = sp.order[0]
        overview.append({"run": run, "species_tree": topology, "tree_file": str(tree_file.relative_to(rec)),
                         "duplications": total_D, "losses": total_L, "dl_score": score,
                         "copies_in_squamate_ancestor": res["copies"][root],
                         "agrees_with_notung": agree})
        for r in rows:
            by_branch_all.append({"run": run, **{k: r[k] for k in ("branch", "duplications", "losses",
                                                                   "copies_start", "copies_end")}})
        print(f"[{run}] D={total_D} L={total_L} score={score:g} ancestor={res['copies'][root]} "
              f"notung_agree={agree or '-'}")

    write_tsv(out / "runs_overview.tsv", overview)
    write_tsv(out / "runs_by_branch.tsv", by_branch_all)
    print(f"-> {out}")


def write_tsv(path: Path, rows: list[dict], fields: list[str] | None = None) -> None:
    """Write a list of dicts as a tab-separated table (header from the first row)."""
    fields = fields or (list(rows[0]) if rows else [])
    with open(path, "w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, delimiter="\t")
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    main()

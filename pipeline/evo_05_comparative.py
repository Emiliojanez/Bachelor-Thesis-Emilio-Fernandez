#!/usr/bin/env python3
"""
evo_05_comparative.py — final counts per species and the comparative tests on them.

The three questions this script answers
    Q1  Is V2R repertoire size phylogenetically structured?
        -> phylogenetic signal of log10(count): Pagel's lambda and Blomberg's K.
    Q2  Do active foragers have larger repertoires than sit-and-wait foragers, beyond what
        shared ancestry explains?
        -> PGLS: log10(count) ~ foraging mode (AC = 1, SW = 0).
    Q3  Does a species' level of chemosensory sampling predict its repertoire size?
        -> PGLS: log10(count) ~ log10(baseline tongue-flick rate + 1).
    What it cannot answer: causation, and anything needing more than ~12 species. With this
    sample only large effects are detectable; a non-significant result is weak evidence.

Counts (written to counts_final.tsv)
    inclusive            every frozen protein
    strict               sequence tests (evo_02) AND inside the V2R family (evo_04c)
    strict_locus_clean   strict AND no frameshift/stop codon at the locus AND one protein per
                         locus (evo_03). Where proteins share coding exons, one is kept:
                         manual before automatic, then higher identity, then longer.
                         This is the PRIMARY count.

Tree
    evolution/config/species_timetree.nwk if it exists (export from TimeTree), otherwise
    evolution/config/species_tree_provisional.nwk (approximate node ages, to be replaced).
    Every test is repeated with Grafen branch lengths (topology only) to show how much the
    result depends on the dates.

PGLS is reported for three values of lambda: 1 (Brownian motion), the maximum-likelihood
value, and 0 (ordinary regression, no phylogeny), so the effect of the correction is visible.

Inputs   evolution/config/{species_sets,traits}.tsv, the tree, 02_qc/qc_table.tsv,
         03_locus_check/locus_table.tsv, 04_gene_tree/v2r_clade_membership.tsv
Outputs  evolution/05_comparative/
           counts_final.tsv            the three counts per species
           final_set.tsv               per protein: counted in strict_locus_clean or not
           comparative_input.tsv       exactly the numbers that went into the tests
           phylogenetic_signal.tsv     Q1
           pgls_results.tsv            Q2 and Q3, with all sensitivity runs
Requires numpy, scipy.

Usage    python workflow/scripts/evo_05_comparative.py
"""
"""
Phylogenetic covariane: How much two species are expected to resemble each other based on shared ancestry
Blomberg's K + permutation: Do relatives resemble each other more than chance?
Pagel's lambda (ML): Same question, scaling of the tree 
PGLS: Does a trait predict repertoire size beyond shared ancestry?
Grafen branch lengths: Does the result depend on TimeTree dates?
"""
"""
References to cite: (Orientative, specifics have to be tied down to what actually is fundamental to the methods)
Felsenstein 1985 (Am Nat 125:1);
Grafen 1989 (Phil Trans R Soc B 326:119); 
Pagel 1999 (Nature 401:877); 
Freckleton, Harvey & Pagel 2002 (Am Nat 160:712); 
Blomberg, Garland & Ives 2003 (Evolution 57:717).
"""

from __future__ import annotations

import argparse
import csv
import importlib.util
import math
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("tree_tools", HERE / "evo_04c_classify_tree.py")
tree_tools = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(tree_tools)

SOURCE_RANK = {"IGV": 0, "manual_geneious": 0, "": 0}      
# manual sources rank 0, automatic ("skill/trusted") 1.
# "" = the 28 manual records whose source evo_01 could not parse.


def read_tsv(path: Path) -> list[dict[str, str]]:
    with path.open() as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def write_tsv(path: Path, rows: list[dict[str, object]]) -> None:
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), delimiter="\t")
        writer.writeheader()
        writer.writerows(rows)


# Counts
def final_counts(evo: Path) -> list[dict[str, object]]:
    qc = {r["id"]: r for r in read_tsv(evo / "02_qc" / "qc_table.tsv")}
    locus = {r["id"]: r for r in read_tsv(evo / "03_locus_check" / "locus_table.tsv")}
    clade = {r["id"]: r for r in read_tsv(evo / "04_gene_tree" / "v2r_clade_membership.tsv")}
    parent = {pid: pid for pid in qc}                        
    # union-find: proteins that share a locus, directly or through a chain, form one group
    def find(x: str) -> str:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for pid, row in locus.items():
        for other in filter(None, row["shares_locus_with"].split(",")):
            parent[find(pid)] = find(other)
    groups: dict[str, list[str]] = defaultdict(list)
    for pid in qc:
        groups[find(pid)].append(pid)

    # counted: strict + in the V2R family + no frameshift/stop at the locus.
    # Identity below 0.99 and "not at expected place" do not exclude.
    def qualifies(pid: str) -> bool:
        reasons = locus[pid]["locus_fail_reasons"]
        return (qc[pid]["strict_provisional"] == "1" and clade[pid]["in_v2r_clade"] == "1"
                and not any(k in reasons for k in ("frameshift", "stop_codon", "unmapped")))

    kept: set[str] = set()
    # one per locus: manual first, then higher identity, then longer
    for members in groups.values():
        good = [m for m in members if qualifies(m)]
        if good:
            good.sort(key=lambda m: (SOURCE_RANK.get(qc[m]["source"], 1),
                                     -float(locus[m]["identity"] or 0), -int(qc[m]["length"])))
            kept.add(good[0])
    write_tsv(evo / "05_comparative" / "final_set.tsv",
              [{"id": p, "species": qc[p]["species"], "in_final_count": int(p in kept)} for p in qc])
    rows = []
    for species in dict.fromkeys(r["species"] for r in qc.values()):
        ids = [p for p in qc if qc[p]["species"] == species]
        rows.append({
            "species": species, "tier": qc[ids[0]]["tier"], "inclusive": len(ids),
            "strict": sum(qc[p]["strict_provisional"] == "1" and clade[p]["in_v2r_clade"] == "1" for p in ids),
            "strict_locus_clean": sum(p in kept for p in ids),
        })
    return rows


# Tree
"""Expected covariance of two species under Brownian motion = length of the path
they share from the root. Scaled so the largest value is 1.
Depths are measured from the root of the FULL tree. Fine as long as every subset
contains a gecko (true for all runs): the subset then has the same root."""
def covariance(newick: str, species: list[str], grafen: bool) -> np.ndarray:
    """Phylogenetic covariance (shared root-to-ancestor path) for the given species."""
    root = tree_tools.parse_newick(newick)
    nodes = tree_tools.postorder(root)
    tips = {n.name: n for n in nodes if not n.children}
    keep = set(species)
    n_below: dict[int, int] = {}
    for node in nodes:                                         # pruned tip counts
        n_below[id(node)] = int(node.name in keep) if not node.children else sum(n_below[id(c)] for c in node.children)
    if grafen:      # Grafen: node height = (tips below it in the subset) - 1; ignores dates
        for node in nodes:
            if node.parent is not None:
                node.length = (n_below[id(node.parent)] - 1) - (n_below[id(node)] - 1 if node.children else 0)
    depth: dict[int, float] = {id(root): 0.0}
    for node in reversed(nodes):
        if node.parent is not None:
            depth[id(node)] = depth[id(node.parent)] + node.length

    def ancestors(node: object) -> list[object]:
        chain = []
        while node is not None:
            chain.append(node)
            node = node.parent
        return chain

    matrix = np.zeros((len(species), len(species)))
    chains = [ancestors(tips[s]) for s in species]
    for i in range(len(species)):
        ids_i = {id(a) for a in chains[i]}
        for j in range(len(species)):
            mrca = next(a for a in chains[j] if id(a) in ids_i)
            matrix[i, j] = depth[id(mrca)]
    return matrix / matrix.diagonal().max()


def with_lambda(cov: np.ndarray, lam: float) -> np.ndarray:
    # Pagel's lambda: shrink shared ancestry by lambda, keep the diagonal
    out = cov * lam
    np.fill_diagonal(out, cov.diagonal())
    return out


def gls(y: np.ndarray, x: np.ndarray, cov: np.ndarray) -> dict[str, float]:
    # generalized least squares: regression that allows correlated residuals;
    # the t-test has n - 2 degrees of freedom
    inv = np.linalg.inv(cov)
    xtx = np.linalg.inv(x.T @ inv @ x)
    beta = xtx @ x.T @ inv @ y
    resid = y - x @ beta
    n, p = x.shape
    rss = float(resid @ inv @ resid)
    loglik = -0.5 * (n * math.log(2 * math.pi * rss / n) + np.linalg.slogdet(cov)[1] + n)
    out = {"loglik": loglik, "intercept": float(beta[0])}
    if p > 1:
        se = math.sqrt(rss / (n - p) * xtx[1, 1])
        t = float(beta[1]) / se
        out.update(slope=float(beta[1]), se=se, t=t, p=float(2 * stats.t.sf(abs(t), n - p)))
    return out


def best_lambda(y: np.ndarray, x: np.ndarray, cov: np.ndarray) -> float:
    # maximum likelihood over lambda = 0, 0.01, ..., 1
    grid = np.linspace(0, 1, 101)
    return float(grid[int(np.argmax([gls(y, x, with_lambda(cov, lam))["loglik"] for lam in grid]))])


def blomberg_k(y: np.ndarray, cov: np.ndarray, rng: np.random.Generator, perms: int = 9999) -> tuple[float, float]:
    # K = observed / expected ratio of tip variance to phylogeny-corrected
    # variance (Blomberg et al. 2003); permutation test with fixed seed
    def k_stat(v: np.ndarray) -> float:
        inv = np.linalg.inv(cov)
        ones = np.ones(len(v))
        mean = float(ones @ inv @ v) / float(ones @ inv @ ones)
        r = v - mean
        expected = (np.trace(cov) - len(v) / float(ones @ inv @ ones)) / (len(v) - 1)
        return float((r @ r) / (r @ inv @ r)) / expected
    observed = k_stat(y)
    null = [k_stat(rng.permutation(y)) for _ in range(perms)]
    return observed, (1 + sum(k >= observed for k in null)) / (perms + 1)


# Main
def main() -> None:
    root = HERE.parents[1]
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--base", type=Path, default=root)
    args = parser.parse_args()
    evo = args.base / "evolution"
    out = evo / "05_comparative"
    out.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(1)

    counts = final_counts(evo)
    write_tsv(out / "counts_final.tsv", counts)
    count_of = {r["species"]: r for r in counts}
    traits = {r["species"]: r for r in read_tsv(evo / "config" / "traits.tsv")}
    dated = evo / "config" / "species_timetree.nwk"
    tree_file = dated if dated.exists() else evo / "config" / "species_tree_provisional.nwk"
    newick = tree_file.read_text()

    table = []
    for species, c in count_of.items():
        t = traits[species]
        table.append({**c, "foraging_mode": t["foraging_mode"], "fossorial": t["fossorial"],
                      "baseline_tfr_per_min": t["baseline_tfr_per_min"], "tfr_level": t["tfr_level"],
                      "prey_chemical_discrimination": t["prey_chemical_discrimination"]})
    write_tsv(out / "comparative_input.tsv", table)
    comparable = [r["species"] for r in table if r["tier"] == "comparable"]

    # ---- Q1 phylogenetic signal -------------------------------------------------
    signal = []
    for count_col in ("strict_locus_clean", "inclusive"):
        for label, grafen in ((tree_file.name, False), ("Grafen branch lengths", True)):
            y = np.log10([float(count_of[s][count_col]) for s in comparable])
            cov = covariance(newick, comparable, grafen)
            ones = np.ones((len(y), 1))
            lam = best_lambda(y, ones, cov)
            lr = 2 * (gls(y, ones, with_lambda(cov, lam))["loglik"] - gls(y, ones, with_lambda(cov, 0))["loglik"])
            k, k_p = blomberg_k(y, cov, rng)
            signal.append({"count": count_col, "tree": label, "n": len(y), "pagel_lambda": lam,
                           "lambda_vs_0_p": round(float(stats.chi2.sf(max(lr, 0), 1)), 4),
                           "blomberg_K": round(k, 3), "K_permutation_p": round(k_p, 4)})
    write_tsv(out / "phylogenetic_signal.tsv", signal)

    # ---- Q2 / Q3 PGLS ---------------------------------------------------------------
    def tfr(species: str) -> float:
        return math.log10(float(traits[species]["baseline_tfr_per_min"]) + 1)

    def mode(species: str, liasis_ac: bool = False) -> float:
        if liasis_ac and species == "Liasis_olivaceus":
            return 1.0
        return 1.0 if traits[species]["foraging_mode"] == "AC" else 0.0

    all13 = [r["species"] for r in table]
    with_tfr = [s for s in comparable if traits[s]["baseline_tfr_per_min"]]
    runs = [
        ("Q2 foraging mode", "main: 12 comparable species", comparable, mode, "strict_locus_clean"),
        ("Q2 foraging mode", "inclusive counts", comparable, mode, "inclusive"),
        ("Q2 foraging mode", "Liasis coded AC", comparable, lambda s: mode(s, True), "strict_locus_clean"),
        ("Q2 foraging mode", "without the two fossorial species",
         [s for s in comparable if traits[s]["fossorial"] != "yes"], mode, "strict_locus_clean"),
        ("Q2 foraging mode", "with Naja (lower bound)", all13, mode, "strict_locus_clean"),
        ("Q3 baseline TFR", "main: species-level values only",
         [s for s in with_tfr if traits[s]["tfr_level"] == "species"], tfr, "strict_locus_clean"),
        ("Q3 baseline TFR", "plus genus/family-level values", with_tfr, tfr, "strict_locus_clean"),
        ("Q3 baseline TFR", "plus genus/family-level values, inclusive counts", with_tfr, tfr, "inclusive"),
        ("Q3 baseline TFR", "genus-level added, without Liasis (family-level value)",
         [s for s in with_tfr if traits[s]["tfr_level"] != "family"], tfr, "strict_locus_clean"),
    ]
    results = []
    for question, variant, species, predictor, count_col in runs:
        y = np.log10([float(count_of[s][count_col]) for s in species])
        xcol = np.array([predictor(s) for s in species])
        x = np.column_stack([np.ones(len(y)), xcol])
        for label, grafen in ((tree_file.name, False), ("Grafen branch lengths", True)):
            cov = covariance(newick, species, grafen)
            lam_ml = best_lambda(y, x, cov)
            for lam_label, lam in (("1 (Brownian)", 1.0), (f"ML = {lam_ml:.2f}", lam_ml), ("0 (no phylogeny)", 0.0)):
                if grafen and lam_label.startswith("0"):
                    continue
                fit = gls(y, x, with_lambda(cov, lam))
                results.append({"question": question, "variant": variant, "n": len(y), "tree": label,
                                "lambda": lam_label, "slope_log10_count": round(fit["slope"], 3),
                                "se": round(fit["se"], 3), "t": round(fit["t"], 2), "p": round(fit["p"], 4),
                                "fold_change_per_unit": round(10 ** fit["slope"], 2)})
    write_tsv(out / "pgls_results.tsv", results)
    print(f"tree: {tree_file.name}; tables -> {out}")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
evo_08d_dl_figure.py — draw where V2R genes were gained and lost on the species tree.

What the figures show
    1. dl_tree_<run>.png/.pdf
       The species tree (branching order only; branch lengths carry no meaning here).
       On every branch:  +duplications / -losses  booked on that branch (evo_08c).
       At every ancestor: the estimated number of V2R copies just before it split.
       At the tips: the final count and the baseline tongue-flick rate (traits.tsv), so
       gains and losses can be read next to chemosensory behaviour. No test is run here:
       with 12 species this figure is meant to be looked at, not to give a p-value.
    2. dl_sensitivity.png/.pdf
       For every branch, duplications and losses in each run (baseline, the three
       rearrangement thresholds, both species trees). If a branch's numbers jump between
       runs, that branch's result depends on the choices and must be reported as such.

Which run is drawn
    --run (default: rearr090_main if it exists, otherwise baseline_main). The baseline
    (no rearrangement) overestimates events, because every misplaced gene adds fake
    duplications and losses; the title says so when the baseline is drawn.

Inputs   evolution/08_reconciliation/results/  (evo_08c)
         evolution/08_reconciliation/inputs/species_<main|alt>.named.nwk
         evolution/config/species_sets.tsv, traits.tsv
Outputs  evolution/08_reconciliation/figures/
Requires matplotlib.

Usage    python workflow/scripts/evo_08d_dl_figure.py
         python workflow/scripts/evo_08d_dl_figure.py --run rearr095_main
"""
from __future__ import annotations

import argparse
import csv
import importlib.util
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("reconcile_summary", HERE / "evo_08c_reconcile_summary.py")
summary = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(summary)

GAIN, LOSS, INK, MUTED = "#1f6fb4", "#c0392b", "#222222", "#777777"


def read_tsv(path: Path) -> list[dict[str, str]]:
    """Read a tab-separated file with a header line into a list of dicts."""
    with open(path, newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def layout(sp) -> tuple[dict[str, float], dict[str, float]]:
    """x and y position of every species-tree node for a right-facing cladogram.

    x = number of splits from the root (tips are pulled to the right edge so the species
    names line up); y = tips evenly spaced in tree order, an ancestor halfway between
    its two daughters.
    """
    x = {name: float(sp.depth[name]) for name in sp.order}
    max_x = max(x.values()) + 1
    y: dict[str, float] = {}
    for i, tip in enumerate(reversed(sp.tips)):        # first tip at the top
        y[tip] = float(i)
        x[tip] = max_x
    for node in summary.tt.postorder(sp.root):         # daughters before parents
        if node.children:
            y[node.name] = sum(y[c.name] for c in node.children) / len(node.children)
    return x, y


def tree_figure(run: str, base: Path, out: Path) -> None:
    """Figure 1: species tree with +D/-L on the branches and copies at the nodes."""
    rec = base / "evolution" / "08_reconciliation"
    topology = "alt" if run.endswith("_alt") else "main"
    sp = summary.SpeciesTree((rec / "inputs" / f"species_{topology}.named.nwk").read_text())
    events = {r["branch"]: r for r in read_tsv(rec / "results" / run / "events_by_branch.tsv")}
    sets = read_tsv(base / "evolution" / "config" / "species_sets.tsv")
    species_of = {r["code"]: r["species"] for r in sets}
    tfr = {r["species"]: r["baseline_tfr_per_min"] for r in read_tsv(base / "evolution" / "config" / "traits.tsv")}
    x, y = layout(sp)

    fig, ax = plt.subplots(figsize=(11, 7))
    for name in sp.order:
        node = sp.nodes[name]
        e = events[name]
        # Elbow branch: vertical connector at the parent, horizontal line to the node.
        if node.parent is not None:
            px = x[node.parent.name]
            ax.plot([px, px], [y[node.parent.name], y[name]], color=INK, lw=1)
            ax.plot([px, x[name]], [y[name], y[name]], color=INK, lw=1)
            mid = (px + x[name]) / 2
        else:
            ax.plot([x[name] - 0.6, x[name]], [y[name], y[name]], color=INK, lw=1)
            mid = x[name] - 0.3
        # Events booked on the branch leading to this node: gains above the line,
        # losses below it, so labels on short branches do not run into each other.
        ax.text(mid, y[name] + 0.08, f"+{e['duplications']}", color=GAIN, fontsize=8,
                ha="center", va="bottom")
        ax.text(mid, y[name] - 0.08, f"−{e['losses']}", color=LOSS, fontsize=8,
                ha="center", va="top")
        if node.children:
            # Copies in the ancestor, in a small box at the node.
            ax.text(x[name], y[name], e["copies_end"], fontsize=8, ha="center", va="center",
                    bbox=dict(boxstyle="round,pad=0.25", fc="white", ec=MUTED, lw=0.6))
        else:
            species = species_of[name]
            rate = tfr.get(species, "")
            ax.text(x[name] + 0.15, y[name], species.replace("_", " "), fontsize=9,
                    va="center", fontstyle="italic")
            ax.text(x[name] + 3.3, y[name], e["copies_end"], fontsize=9, va="center", ha="right")
            ax.text(x[name] + 4.3, y[name], rate if rate else "–", fontsize=9, va="center",
                    ha="right", color=MUTED)

    top = max(y.values()) + 0.8
    tip_x = max(x.values())
    ax.text(tip_x + 3.3, top, "V2R genes", fontsize=8, ha="right", color=MUTED)
    ax.text(tip_x + 4.3, top, "TFR/min", fontsize=8, ha="right", color=MUTED)
    title = (f"V2R duplications (+, above the branch) and losses (−, below) per branch; "
             f"boxes: copies in the ancestor  [{run}]")
    if run.startswith("baseline"):
        title += "\nbaseline: gene tree not rearranged, events are overestimated"
    ax.set_title(title, fontsize=10, loc="left")
    ax.set_xlim(min(x.values()) - 0.8, tip_x + 4.6)
    ax.set_ylim(-0.8, top + 0.4)
    ax.axis("off")
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(out / f"dl_tree_{run}.{ext}", dpi=200)
    plt.close(fig)


def sensitivity_figure(base: Path, out: Path) -> None:
    """Figure 2: duplications and losses per branch in every run, side by side."""
    rows = read_tsv(base / "evolution" / "08_reconciliation" / "results" / "runs_by_branch.tsv")
    runs = [r for r in dict.fromkeys(row["run"] for row in rows) if not r.startswith("practice")]
    branches = list(dict.fromkeys(row["branch"] for row in rows))
    value = {(row["run"], row["branch"]): row for row in rows}

    fig, axes = plt.subplots(1, 2, figsize=(11, 0.32 * len(branches) + 1.5), sharey=True)
    markers = "osD^v<>ph*"
    for k, (column, colour, ax) in enumerate((("duplications", GAIN, axes[0]), ("losses", LOSS, axes[1]))):
        for j, run in enumerate(runs):
            ys, xs = [], []
            for i, branch in enumerate(branches):
                if (run, branch) in value:      # branch names differ between species trees
                    ys.append(len(branches) - 1 - i)
                    xs.append(int(value[(run, branch)][column]))
            ax.scatter(xs, ys, s=18, marker=markers[j % len(markers)], color=colour,
                       alpha=0.4 + 0.6 * (j + 1) / len(runs), label=run if k == 0 else None)
        ax.set_title(column, fontsize=10)
        ax.set_xscale("symlog", linthresh=10)     # linear up to 10, logarithmic above
        ax.set_xlim(left=-0.5)                    # keep 0 visible on both panels
        ax.grid(axis="x", color="#e5e5e5")
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
    axes[0].set_yticks(range(len(branches)))
    axes[0].set_yticklabels(branches[::-1], fontsize=8)
    axes[0].legend(fontsize=7, frameon=False, loc="lower right")
    fig.suptitle("Events per branch in every run (sensitivity to threshold and species tree)", fontsize=10)
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(out / f"dl_sensitivity.{ext}", dpi=200)
    plt.close(fig)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("--base", default=str(HERE.parents[1]), help="project root")
    ap.add_argument("--run", help="run to draw (default: rearr090_main, else baseline_main)")
    args = ap.parse_args()

    base = Path(args.base)
    results = base / "evolution" / "08_reconciliation" / "results"
    out = base / "evolution" / "08_reconciliation" / "figures"
    out.mkdir(parents=True, exist_ok=True)
    run = args.run or ("rearr090_main" if (results / "rearr090_main").is_dir() else "baseline_main")
    tree_figure(run, base, out)
    sensitivity_figure(base, out)
    print(f"-> {out}/dl_tree_{run}.png, {out}/dl_sensitivity.png")


if __name__ == "__main__":
    main()

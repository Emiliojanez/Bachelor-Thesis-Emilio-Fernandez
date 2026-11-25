#!/usr/bin/env python3
"""
evo_07_figures.py — the two result figures that are drawn from tables.

  counts_by_species.png     final V2R count per species, in species-tree order,
                            coloured by major clade; a tick marks the curated count
  tfr_vs_repertoire.png     final V2R count against baseline tongue-flick rate
                            (the data behind question 3 in RESULTS.md)

Inputs   evolution/05_comparative/counts_final.tsv, evolution/config/traits.tsv,
         evolution/config/species_timetree.nwk
Outputs  evolution/07_figures/  (PNG at 300 dpi and PDF)
Requires matplotlib.

The statistics are not drawn into the figures; they are in 05_comparative/pgls_results.tsv
and belong in the caption.

Usage    python workflow/scripts/evo_07_figures.py
"""
from __future__ import annotations

import argparse
import csv
import importlib.util
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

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
# Same colours as the iTOL colour ring (Okabe-Ito). Checked for colour-blind separation;
# the weakest pair needs labels, so every point and bar is labelled by name.
CLADE_COLOUR = {"Gekkota": "#E69F00", "Lacertoidea": "#009E73", "Iguania": "#CC79A7",
                "Anguimorpha": "#D55E00", "Serpentes": "#0072B2"}
INK, MUTED, GRID = "#1f1f1e", "#6b6b68", "#e6e5e1"
LABEL_OFFSET = {"Eublepharis_macularius": (-72, -14), "Thamnophis_elegans": (7, -12)}   # move labels that would overlap


def read_tsv(path: Path) -> list[dict[str, str]]:
    with path.open() as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def italic_name(species: str) -> str:
    genus, epithet = species.split("_")
    return f"{genus[0]}. {epithet}"


def style(ax: plt.Axes) -> None:
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelcolor=INK, labelsize=8.5)


def counts_figure(counts: dict[str, dict[str, str]], order: list[str], out: Path) -> None:
    fig, ax = plt.subplots(figsize=(6.4, 4.6))
    for i, sp in enumerate(order):
        c = counts[sp]
        final, curated = int(c["strict_locus_clean"]), int(c["inclusive"])
        minimum = c["tier"] == "lower_bound"
        ax.barh(i, final, height=0.62, color=CLADE_COLOUR[MAJOR[sp]],
                hatch="////" if minimum else None, edgecolor="white", linewidth=0)
        ax.plot([curated, curated], [i - 0.36, i + 0.36], color=INK, linewidth=1.2)
        ax.text(max(final, curated) + 12, i, f"{final}" + ("  (minimum)" if minimum else ""),
                va="center", fontsize=8, color=INK)
    ax.set_yticks(range(len(order)))
    ax.set_yticklabels([italic_name(s) for s in order], fontstyle="italic")
    ax.invert_yaxis()
    ax.set_xlabel("intact V2R genes", color=INK, fontsize=9)
    ax.set_xlim(0, 1000)
    ax.xaxis.grid(True, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    style(ax)
    handles = [Patch(color=col, label=clade) for clade, col in CLADE_COLOUR.items()]
    handles.append(Line2D([0], [0], color=INK, linewidth=1.2, label="curated count (before final checks)"))
    ax.legend(handles=handles, frameon=False, fontsize=7.5, loc="upper left", bbox_to_anchor=(1.01, 1.0))
    ax.set_title("Intact V2R genes per species (final count), species in tree order",
                 fontsize=9.5, color=INK, loc="left")
    for ext in ("png", "pdf"):
        fig.savefig(out / f"counts_by_species.{ext}", dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def tfr_figure(counts: dict[str, dict[str, str]], traits: dict[str, dict[str, str]], out: Path) -> None:
    fig, ax = plt.subplots(figsize=(5.6, 4.4))
    rows = [(sp, t) for sp, t in traits.items() if t["baseline_tfr_per_min"] and counts[sp]["tier"] == "comparable"]
    for sp, t in rows:
        x = math.log10(float(t["baseline_tfr_per_min"]) + 1)
        y = int(counts[sp]["strict_locus_clean"])
        species_level = t["tfr_level"] == "species"
        colour = CLADE_COLOUR[MAJOR[sp]]
        ax.scatter(x, y, s=46, zorder=3, linewidths=1.6, edgecolors=colour,
                   facecolors=colour if species_level else "white")
        offset = LABEL_OFFSET.get(sp, (6, 3))
        ax.annotate(italic_name(sp), (x, y), xytext=offset, textcoords="offset points",
                    fontsize=7.5, color=INK, fontstyle="italic")
    ticks = [0, 1, 2, 5, 10, 20]
    ax.set_xticks([math.log10(v + 1) for v in ticks])
    ax.set_xticklabels([str(v) for v in ticks])
    ax.set_yscale("log")
    ax.set_yticks([30, 100, 300, 1000])
    ax.set_yticklabels(["30", "100", "300", "1000"])
    ax.set_ylim(25, 1200)
    ax.set_xlabel("baseline tongue-flick rate (per minute, log scale)", color=INK, fontsize=9)
    ax.set_ylabel("intact V2R genes (final count, log scale)", color=INK, fontsize=9)
    ax.grid(True, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    style(ax)
    present = {MAJOR[sp] for sp, _ in rows}
    handles = [Patch(color=col, label=clade) for clade, col in CLADE_COLOUR.items() if clade in present]
    handles += [Line2D([0], [0], marker="o", linestyle="", markerfacecolor=INK, markeredgecolor=INK,
                       label="rate measured in this species"),
                Line2D([0], [0], marker="o", linestyle="", markerfacecolor="white", markeredgecolor=INK,
                       label="rate from a congener or the family")]
    ax.legend(handles=handles, frameon=False, fontsize=7.5, loc="lower right")
    ax.set_title("V2R repertoire size and chemosensory sampling (10 species)",
                 fontsize=9.5, color=INK, loc="left")
    for ext in ("png", "pdf"):
        fig.savefig(out / f"tfr_vs_repertoire.{ext}", dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--base", type=Path, default=HERE.parents[1])
    args = parser.parse_args()
    evo = args.base / "evolution"
    out = evo / "07_figures"
    out.mkdir(parents=True, exist_ok=True)

    counts = {r["species"]: r for r in read_tsv(evo / "05_comparative" / "counts_final.tsv")}
    traits = {r["species"]: r for r in read_tsv(evo / "config" / "traits.tsv")}
    tree = tt.parse_newick((evo / "config" / "species_timetree.nwk").read_text())
    order = [n.name for n in tt.postorder(tree) if not n.children and n.name in counts]

    counts_figure(counts, order, out)
    tfr_figure(counts, traits, out)
    print(f"figures -> {out}")


if __name__ == "__main__":
    main()

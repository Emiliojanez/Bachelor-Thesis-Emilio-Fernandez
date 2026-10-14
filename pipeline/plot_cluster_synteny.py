#!/usr/bin/env python3
"""
plot_cluster_synteny.py — single-panel synteny cartoon of the V2R cluster across
species, to scale.

Colouring rule (automatic):
  * Gene names are case-normalised, so 'adat3' and 'ADAT3' are the SAME gene.
  * A gene is coloured + put in the legend ONLY if it appears in >= MIN_SPECIES
    species (i.e. it recurs across organisms — the conserved flanks).
  * Species-specific genes (one-offs, unnamed LOC IDs, etc.) are drawn grey and
    LEFT OUT of the legend.
  * V2Rs are diamonds (filled = intact, open = pseudogene).

Input TSV: species  start  end  strand  type  status
Usage: python plot_cluster_synteny.py cluster_features.tsv   ->   cluster_synteny.png
"""
import sys
from itertools import cycle
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
from matplotlib.lines import Line2D

TSV = sys.argv[1] if len(sys.argv) > 1 else "cluster_features.tsv"

SPECIES_ORDER = ["Anolis_carolinensis", "Pogona_vitticeps",
                 "Furcifer_pardalis", "Thamnophis_elegans"]

FIXED = {"NFATC4": "#2ca02c", "RIPK3": "#9467bd", "ADCY4": "#ff7f0e", "LTB4R": "#d62728"}
V2R_FACE = {"intact": "black", "pseudogene": "white", "partial": "#999999"}
GREY = "#cfcfcf"
DIAMOND_SIZE = 12      # shrink for dense arrays, grow if too sparse
MIN_SPECIES  = 2       # a gene needs to appear in >= this many species to be coloured/legended

df = pd.read_csv(TSV, sep="\t")
if "status" not in df:
    df["status"] = "intact"
df["status"] = df["status"].fillna("intact")
df["type"] = df["type"].astype(str)
# canonical name: V2R stays "V2R"; every other gene is upper-cased so cases merge
df["canon"] = df["type"].where(df["type"] == "V2R", df["type"].str.upper())

order = [s for s in SPECIES_ORDER if s in set(df.species)]
for s in df.species.unique():
    if s not in order:
        order.append(s)

# ---- which genes recur across species? colour only those ----
nonv2r = df[df.type != "V2R"]
per_species = nonv2r.groupby("canon")["species"].nunique()
repeated = sorted([g for g, n in per_species.items() if n >= MIN_SPECIES], key=str.lower)

_fixed_hex = {v.lower() for v in FIXED.values()}
_base = [mcolors.to_hex(c) for c in list(plt.get_cmap("tab20").colors) + list(plt.get_cmap("tab20b").colors)]
palette = cycle([c for c in _base if c.lower() not in _fixed_hex])
gene_color = {g: FIXED.get(g, next(palette)) for g in repeated}

rows, maxspan = {}, 0
for s in order:
    d = df[df.species == s]
    origin = d.start.min()
    span = d.end.max() - origin
    rows[s] = (d, origin, span)
    maxspan = max(maxspan, span)

fig, ax = plt.subplots(figsize=(15, 1.15 * len(order) + 1.4))
has_grey = False

for i, s in enumerate(order):
    y = len(order) - 1 - i
    d, origin, span = rows[s]
    ax.hlines(y, 0, span, color="0.75", lw=1, zorder=1)
    for _, r in d.iterrows():
        x0 = r.start - origin
        w = r.end - r.start
        mid = x0 + w / 2
        if r.type == "V2R":
            face = V2R_FACE.get(str(r.status), "black")
            ax.scatter(mid, y, marker="D", s=DIAMOND_SIZE, facecolor=face,
                       edgecolor="black", lw=0.4, zorder=4)
        else:
            col = gene_color.get(r.canon, GREY)
            if col == GREY:
                has_grey = True
            wv = max(w, maxspan * 0.015)
            if str(r.strand) == "-":
                ax.arrow(x0 + wv, y, -wv, 0, width=0.14, head_width=0.30,
                         head_length=maxspan * 0.010, length_includes_head=True,
                         color=col, zorder=3)
            else:
                ax.arrow(x0, y, wv, 0, width=0.14, head_width=0.30,
                         head_length=maxspan * 0.010, length_includes_head=True,
                         color=col, zorder=3)
    ax.text(-maxspan * 0.015, y, s.replace("_", " "), ha="right", va="center", fontsize=10)

sb = 100_000
ax.plot([0, sb], [-0.9, -0.9], color="k", lw=2)
ax.text(sb / 2, -1.2, "100 kb", ha="center", va="top", fontsize=8)

ax.set_xlim(-maxspan * 0.26, maxspan * 1.02)
ax.set_ylim(-1.5, len(order) - 0.4)
ax.axis("off")
ax.set_title("V2R cluster synteny  (to scale)", fontsize=12)

# legend: only the recurring (conserved) genes, + one grey entry, + V2R markers
legend = [Line2D([0], [0], marker=">", color="w", markerfacecolor=gene_color[g],
                 markersize=11, label=g) for g in repeated]
if has_grey:
    legend += [Line2D([0], [0], marker=">", color="w", markerfacecolor=GREY,
                      markersize=11, label="other (species-specific)")]
legend += [Line2D([0], [0], marker="D", color="w", markerfacecolor="black",
                  markeredgecolor="black", markersize=9, label="V2R intact"),
           Line2D([0], [0], marker="D", color="w", markerfacecolor="white",
                  markeredgecolor="black", markersize=9, label="V2R pseudogene")]
ax.legend(handles=legend, fontsize=8, loc="center left",
          bbox_to_anchor=(1.01, 0.5), frameon=False)

plt.tight_layout()
plt.savefig("cluster_synteny.png", dpi=150, bbox_inches="tight")
print("wrote cluster_synteny.png")
print("coloured (recurring) genes:", ", ".join(repeated) if repeated else "(none)")
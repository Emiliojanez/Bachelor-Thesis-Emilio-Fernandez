#!/usr/bin/env python3
"""
plot_candidates_tree.py  -  HORIZONTAL stacked barplot of V2R candidates,
ordered to match squamate.nwk (top->bottom) so it lines up next to the tree.

Usage: python plot_candidates_tree.py /path/to/annotation/candidates
"""
import glob, os, sys
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

CANDDIR = sys.argv[1] if len(sys.argv) > 1 else "."

# MUST match the tip order of squamate.nwk (top -> bottom)
TREE_ORDER = [
    "Eublepharis_macularius", "Correlophus_ciliatus",
    "Salvator_merianae", "Podarcis_muralis", "Rhineura_floridana",
    "Anolis_carolinensis", "Pogona_vitticeps", "Furcifer_pardalis",
    "Varanus_komodoensis", "Heloderma_suspectum",
    "Rhinotyphlops_lalandei", "Liasis_olivaceus", "Crotalus_adamanteus",
    "Naja_naja", "Thamnophis_elegans",
]

data = {}
for f in glob.glob(os.path.join(CANDDIR, "**", "*_candidates.tsv"), recursive=True):
    sp = os.path.basename(f).replace("_candidates.tsv", "")
    df = pd.read_csv(f, sep="\t")
    n7  = pd.to_numeric(df.get("n_7tm", 0), errors="coerce").fillna(0)
    anf = df.get("ANF", "N").astype(str).str.upper().eq("Y")
    data[sp] = {
        "both":    int(((n7 >= 1) & anf).sum()),
        "partial": int((((n7 >= 1) & ~anf) | ((n7 == 0) & anf)).sum()),
        "none":    int(((n7 == 0) & ~anf).sum()),
        "total":   len(df),
    }

order   = TREE_ORDER                                    # keep every tree tip, even if no data yet
both    = [data.get(s, {}).get("both", 0)    for s in order]
partial = [data.get(s, {}).get("partial", 0) for s in order]
none    = [data.get(s, {}).get("none", 0)    for s in order]
total   = [data.get(s, {}).get("total", 0)   for s in order]

y = range(len(order))
fig, ax = plt.subplots(figsize=(8, 7))
ax.barh(y, both,    color="#225ea8", label="both domains (VFT+7TM)")
ax.barh(y, partial, left=both, color="#41b6c4", label="one domain")
ax.barh(y, none,    left=[b + p for b, p in zip(both, partial)], color="#c7e9b4", label="no domain")

ax.set_yticks(list(y))
ax.set_yticklabels(order)            # comment this out to hide labels and use the tree's instead
ax.invert_yaxis()                    # first tip on top -> aligns with a tree drawn top-to-bottom
for i, t in enumerate(total):
    if t:
        ax.text(t + max(total) * 0.01, i, str(t), va="center", fontsize=8)

ax.set_xlabel("V2R candidate loci")
ax.spines[["top", "right"]].set_visible(False)
ax.legend(loc="lower right", fontsize=8)
plt.tight_layout()
plt.savefig("v2r_candidates_horizontal.png", dpi=150)
print("wrote v2r_candidates_horizontal.png")
print("tip order (top->bottom):")
for s in order:
    print("  ", s, "(no data)" if s not in data else f"= {data[s]['total']}")
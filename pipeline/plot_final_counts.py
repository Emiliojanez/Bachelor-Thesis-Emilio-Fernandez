#!/usr/bin/env python3
"""
plot_final_counts_tree.py — tree-aligned horizontal barplot of FINAL curated V2R
classifications (intact / pseudogene / partial), matching the candidate-count
plot's layout. Species without finished curation are left blank but labelled
"pending" so empty is not misread as zero.

Edit FINAL below as you finish more organisms.
Usage: python plot_final_counts_tree.py     ->    v2r_final_counts_horizontal.png
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# tip order MUST match squamate.nwk (top -> bottom)
TREE_ORDER = [
    "Eublepharis_macularius", "Correlophus_ciliatus",
    "Salvator_merianae", "Podarcis_muralis", "Rhineura_floridana",
    "Anolis_carolinensis", "Pogona_vitticeps", "Furcifer_pardalis",
    "Varanus_komodoensis", "Heloderma_suspectum",
    "Rhinotyphlops_lalandei", "Liasis_olivaceus", "Crotalus_adamanteus",
    "Naja_naja", "Thamnophis_elegans",
]

# final curated counts (intact, pseudogene, partial). Omit a species = still pending.
FINAL = {
    "Podarcis_muralis":       (466, 0, 0),
    "Rhineura_floridana":     (418, 0, 0),
    "Anolis_carolinensis":    (49, 0, 0),
    "Furcifer_pardalis":      (37, 0, 0),
    "Rhinotyphlops_lalandei": (572, 0, 0),
    "Crotalus_adamanteus":    (468, 0, 0),
    "Naja_naja":              (281, 0, 0),
    "Thamnophis_elegans":     (432, 0, 0),
}

COL = {"intact": "#225ea8", "pseudogene": "#f0a202", "partial": "#bbbbbb"}

order = TREE_ORDER
intact  = [FINAL.get(s, (0, 0, 0))[0] for s in order]
pseudo  = [FINAL.get(s, (0, 0, 0))[1] for s in order]
partial = [FINAL.get(s, (0, 0, 0))[2] for s in order]
total   = [i + p + q for i, p, q in zip(intact, pseudo, partial)]
maxtot  = max(total) if any(total) else 1

y = range(len(order))
fig, ax = plt.subplots(figsize=(8, 7))
ax.barh(y, intact,  color=COL["intact"],     label="intact")
ax.barh(y, pseudo,  left=intact, color=COL["pseudogene"], label="pseudogene")
ax.barh(y, partial, left=[a + b for a, b in zip(intact, pseudo)], color=COL["partial"], label="partial")

ax.set_yticks(list(y))
ax.set_yticklabels([s.replace("_", " ") for s in order])
ax.invert_yaxis()                                  # first tip on top

for i, (s, t) in enumerate(zip(order, total)):
    if s in FINAL:
        ax.text(t + maxtot * 0.01, i, str(t), va="center", fontsize=8)
    else:
        ax.text(maxtot * 0.01, i, "pending", va="center", fontsize=8,
                style="italic", color="0.65")

ax.set_xlabel("V2R genes (curated)")
ax.set_xlim(0, maxtot * 1.12)
ax.spines[["top", "right"]].set_visible(False)
ax.legend(loc="upper right", fontsize=9)
plt.tight_layout()
plt.savefig("v2r_final_counts_horizontal.png", dpi=150)
print("wrote v2r_final_counts_horizontal.png")
for s in order:
    print(f"  {s:24s} {'/'.join(map(str, FINAL[s])) if s in FINAL else 'pending'}")
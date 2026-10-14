#!/usr/bin/env python3
"""
plot_annotation_process.py  -  annotation-process figure for Thamnophis.
Panel A: final classification outcome (manual curation result).
Panel B: automated ORF signal (COMPUTED, not edited) vs manual final call.
         -> shows the automated premature-stop flag is unreliable, so manual
            genome-level review was required.  (The tier_guess column is NOT
            used: it was edited during curation and any tier->call comparison
            would be circular.)

Usage: python plot_annotation_process.py Thamnophis_elegans_candidates.tsv
"""
import sys
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

TSV = sys.argv[1] if len(sys.argv) > 1 else "Thamnophis_elegans_candidates.tsv"
df = pd.read_csv(TSV, sep="\t", dtype=str).fillna("")

def norm(x):
    x = x.strip().lower()
    if x in ("intat", "intact (short)"): return "intact"
    if x in ("-", "come back", ""):      return "unresolved"
    return x
df["fc"] = df["final_call_TODO"].map(norm)

CATS   = ["intact", "pseudogene", "artifact", "artifact/pseudo", "unresolved"]
COLORS = {"intact":"#225ea8","pseudogene":"#f0a202","artifact":"#8c8c8c",
          "artifact/pseudo":"#9e6ebd","unresolved":"#d9d9d9"}
LAB    = {"artifact/pseudo":"ambiguous"}

counts = df["fc"].value_counts()
fig, (a1, a2) = plt.subplots(1, 2, figsize=(13, 6))

# ---- Panel A: outcome donut ----
vals = [int(counts.get(c, 0)) for c in CATS]
a1.pie([v for v in vals if v],
       labels=[f"{LAB.get(c,c)}\n{v}" for c, v in zip(CATS, vals) if v],
       colors=[COLORS[c] for c, v in zip(CATS, vals) if v],
       wedgeprops=dict(width=0.42, edgecolor="w"), startangle=90,
       textprops=dict(fontsize=9))
a1.set_title(f"Final classification\n({len(df)} curated candidate loci)")

# ---- Panel B: computed ORF signal -> manual call ----
orf_map = {"M..":"start + no internal stop", "..":"no start / no internal stop", "stop":"premature stop"}
df["orfg"] = df["orf"].str.strip().map(orf_map).fillna("other")
ORFS = ["start + no internal stop", "no start / no internal stop", "premature stop"]
tab = (df.groupby(["orfg", "fc"]).size().unstack(fill_value=0)
       .reindex(columns=CATS, fill_value=0).reindex(index=ORFS, fill_value=0))
bottom = [0]*len(ORFS)
for c in CATS:
    a2.bar(ORFS, tab[c].values, bottom=bottom, color=COLORS[c], label=LAB.get(c, c))
    bottom = [b + v for b, v in zip(bottom, tab[c].values)]
a2.set_ylabel("candidate loci")
a2.set_title("Automated ORF signal (computed)  →  manual call")
a2.tick_params(axis="x", labelrotation=15)
a2.legend(fontsize=8, loc="upper right")

fig.suptitle("V2R annotation: pipeline candidates refined by manual curation (Thamnophis elegans)", fontsize=13)
stop_intact = int(tab.loc["premature stop", "intact"]) if "premature stop" in tab.index else 0
stop_total  = int(tab.loc["premature stop"].sum()) if "premature stop" in tab.index else 0
fig.text(0.5, 0.01,
         f"Of {stop_total} loci flagged with an automated premature stop, {stop_intact} "
         f"({100*stop_intact/max(stop_total,1):.0f}%) were manually confirmed INTACT (miniprot splice artifacts) "
         f"— the automated ORF flag alone would have grossly over-called pseudogenes.",
         ha="center", fontsize=8, style="italic")
plt.tight_layout(rect=[0, 0.05, 1, 0.95])
plt.savefig("annotation_process.png", dpi=150)
print("wrote annotation_process.png"); print(counts.to_string())
# results/ — tables and figures from the curation stage

These files come from the per-species curation, before the analysis in `evolution/`.
**The final counts and all results are in [`evolution/`](../evolution/RESULTS.md).**

| File | Content | Note |
|---|---|---|
| `v2r_counts.tsv` | intact genes per species as they came out of curation | *Podarcis* (466) and *Rhinotyphlops* (572) include one locus each that was later corrected (465, 571) |
| `v2r_candidate_summary.tsv` | candidate loci per species and their domain content | the *Liasis* row is a copy of the *Eublepharis* row (left from a run on the wrong genome) |
| `render_reliability.tsv` | how often the automatic labels of `render_loci.py` agree with the final calls (precision, recall, overcount) | pipeline species only; made by `tools/render_reliability.py` |
| `figures/` | counts and candidates per species at the curation stage | superseded by `evolution/07_figures/` |

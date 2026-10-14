# Eublepharis macularius — V2R manual curation workflow

Goal: end with a **reliable, genome-traceable intact-protein set**, doing each locus **once**.
Core rule: the machine files (`triage.tsv`, `todo.*`) are regenerated; **your calls live only in
`curation_log.tsv`**. Never hand-edit `triage.tsv`.

All paths below are under `annotation/finals/Eublepharis_macularius/triage/`.

---

## 1. Where things stand (already done, no eyes needed)

- **Trusted set = 122 proteins** → `v2r_intact_trusted.faa`
  = 72 strict-PASS (M-start + ANF + single 7TM + length 750–900)
  + 50 recovered by 5′-extension (`v2r_5prime_fixed.faa`, headers carry `new_start` + `5pfix=+Naa`).
  All 122 are M-start, two-domain, no internal stop, 752–935 aa. **Do not re-inspect these** except the
  spot-checks below.
- **Every locus now has a `cand_XXXXX` link** (col `cands` in all tables) → locate it in IGV against
  `genes.bed`.
- The 50 auto-fixes are already recorded in `curation_log.tsv` as `reviewed=Y, final_call=intact`.

## 2. What is left (the manual worklist)

Refresh it any time with:

```bash
python3 workflow/scripts/curation_status.py Eublepharis_macularius --base /mnt/c/Users/emili/Desktop/prakt_arbeit
```

That prints progress + the live intact tally and writes `todo.tsv` / `todo.gff` (only the
**unreviewed** loci). Work them in this priority order (biggest recall first):

| Tier (in `reason`) | ~n | What to check in IGV | Likely call |
|---|---|---|---|
| `rescue: full arch, N stops` | ~80 | Are the ≤2 stops at a mis-placed splice boundary (GT–AG fixable) or real? | intact if splice artifact, else pseudogene |
| `no M-start` (residual) | ~66 | Is there an ATG just upstream / an unmodelled upstream exon → intact; or start genuinely lost → defect | intact (remodel) or pseudogene |
| `candidate not placed by skill` (MISSED) | 49 | Is there a real V2R model at the `cand` locus the skill dropped? | intact / pseudogene / nothing |
| `missing domain` | ~58 | One domain only = fragment or non-V2R | mostly fragment/artifact (quick) |
| `fused/chimeric` | 8 | Two 7TMs = two genes fused in one model | split into constituents |

## 3. The review loop (do this repeatedly)

1. Run `curation_status.py` (above) → open IGV: load the genome
   `data/raw/Eublepharis_macularius/Eublepharis_genome.fna`, then `todo.gff` as a track, and
   `annotation/candidates/Eublepharis_macularius/genes.bed` for `cand` context.
2. Jump to a locus by `scaffold:start-end` (columns in `todo.tsv`). Judge exon structure, GT–AG,
   ORF, and the two domains (`n_7TM`/`n_ANF` are already in the row).
3. **Record the call by editing `todo.tsv`** (this is the file you open in Google Sheets):
   set `reviewed=Y`, `final_call` = `intact | pseudogene | fragment | artifact | chimera`, `notes`.
   Rules so the round-trip is clean:
   - Do **not** reorder or delete columns — only fill `reviewed` / `final_call` / `notes`.
   - Save it back to **exactly** `annotation/finals/Eublepharis_macularius/triage/todo.tsv`
     (inside `triage/`, not one level up).
   - If you had to **edit the model** (fix a splice site, split a chimera, remodel a 5′-truncation),
     put `notes=remodel` so its sequence comes from your correction, not the skill's stored one.
4. Re-run `curation_status.py`. It **ingests your `todo.tsv` edits into `curation_log.tsv`**, then
   regenerates a shrunk `todo.tsv` (your reviewed loci drop out) and updates the tally. Download that
   fresh `todo.tsv` for the next batch. You never revisit a `reviewed=Y` locus.

> `curation_log.tsv` remains the permanent record; `todo.tsv` is your working sheet. Editing either
> works now, but pick one per batch to avoid confusion.

## 4. Spot-checks (confirm the auto tiers once, then trust them)

- **20 PASS + 15 FAIL** are pre-seeded in the log as `PASS_spotcheck` / `FAIL_spotcheck`. Review them;
  if PASS holds and FAIL has no real genes, trust those tiers wholesale.
- **8 large 5′-extensions (>30 aa added)** — verify the extension is real (not across an intron):
  `Eubmac_V2R_NC_072793.1_181747784, _187590054, NC_072801.1_55983271, _56048310, _69610193,
  _70830380, NC_072793.1_178308221, _179634173`. Confirm `reviewed=Y` (keep intact) or demote.

## 5. Sequence sourcing (so the set stays consistent)

- **Confirmed-intact, model unchanged** → take the protein from the skill `.faa`/`v2r_intact_trusted.faa`
  by `locus_id`. Do **not** copy from IGV per gene.
- **Model edited** (remodel/split) → produce the sequence from your corrected CDS (translate from the
  genome), the only re-translation cases.

## 6. Finalize (when todo is empty)

Assemble the final set = `v2r_intact_trusted.faa` (122) + every `final_call=intact` locus from
`curation_log.tsv` (skill `.faa` by locus, or your corrected sequences), minus any spot-check demotions.
Then run one uniform QC over the whole FASTA: M-start, single 7TM + ANF, no internal stop, length in
range. Survivors = your reliable set.

**Genome traceability:** every header carries `scaffold:coord(strand) model=MP… ` and the `cand`
link, so each final protein maps back to the genome and to the original candidate. Keep that.

---

### Current numbers (Eublepharis)
- Trusted, no eyes: **122**
- Manual worklist: ~289 INSPECT (rescues, residual no-M, missed, missing-domain, chimeras) + spot-checks
- Skill raw "intact" was 247; the strict + recovered trusted floor is 122, and the true count will land
  between 122 and ~220 once the rescues and residual no-M are resolved.

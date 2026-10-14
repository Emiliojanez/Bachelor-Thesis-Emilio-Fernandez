# Gene curation — output contract

The `curating-gene-families` / `clade-thinking` skills define the *reasoning process*
(genome-direct-first, per-gene render, verdict taxonomy, the 3-layer definition-of-done). They do
**not** fix a deliverable file layout — that convention was set ad hoc by the first species run
through them (Eublepharis macularius) and will drift on later runs unless it's pinned explicitly
in the prompt. This happened once already: the 2026-08-28 Furcifer pardalis run did real per-locus
curation (a 67-row ledger, verdict-split FASTAs) but shipped only a prose `summary.txt` and an
empty `triage/` folder, instead of the structured layout below.

**Rule: paste the prompt template below every time you invoke either skill for a species/family
close-out**, so the output shape stays comparable across species and across sessions.

## Required deliverable shape

For a species `<Species>` and family `<FAM>` (e.g. `V2R`), the closing step must write to
`annotation/finals/<Species>/`:

- `<Species>_<FAM>_intact_confirmed_batch{N}.faa` / `.tsv` — confirmed intact loci, batched as
  they're closed out (don't hold everything for one giant final batch).
- `<FAM>_fragments.faa` / `.tsv`
- `<FAM>_pseudogenes_final.faa` / `.tsv`
- `triage/` populated with:
  - `curation_log.tsv` — every per-locus decision, one row per locus, with the KEEP/CHANGE +
    generalizable-rule discrepancy ledger the skill's RED-LINES require.
  - `triage.tsv` — skill label vs. verdict-bucket cross-tab (PASS / INSPECT / FAIL) per locus.
  - `inspect.tsv` / `.gff`, `todo.tsv` / `.gff` — worklist tiers still open at hand-off.
  - `dom_<PROFILE>.domtbl` — one per HMM profile used in the structural gate (e.g. 7TM, ANF,
    NCD3G for V2R).
  - `v2r_intact_clean.faa` (or family equivalent) — the confirmed-clean subset.
  - `summary.txt` — verdict-bucket tallies (PASS/INSPECT/FAIL counts) cross-tabbed against skill
    labels, plus the "how much you'd be trusting the raw skill" reliability line.

A run that ends with only a narrative summary and no populated `triage/` is **not done** — the
3-layer definition-of-done (`stage_6_product_assessed.md`) requires the render-completeness check
to pass with no gaps, and that check has to be against real files, not prose.

## Prompt template (paste and fill in blanks)

```
Curate <FAM> for <Species> using the curating-gene-families skill (genome-direct-first,
per-gene render, RED-LINES as written).

Deliverable contract — match the existing Eublepharis macularius output shape exactly
(see annotation/finals/Eublepharis_macularius/ as the reference layout), not a prose summary:
- confirmed-intact batches: <Species>_<FAM>_intact_confirmed_batch{N}.faa/.tsv under
  annotation/finals/<Species>/
- annotation/finals/<Species>/triage/ populated with curation_log.tsv, triage.tsv,
  inspect.tsv+gff, todo.tsv+gff, dom_<PROFILE>.domtbl per HMM profile, the clean intact .faa,
  and summary.txt with the PASS/INSPECT/FAIL cross-tab.

Before stopping: run the stage_6 3-layer definition-of-done check (every gene model has a
verdict; render-completeness check has no gaps; every retained locus has a functional
rationale or an honest outgroup label) and confirm triage/ is actually populated, not just
created. If the session will not finish in one pass, write a handoff per
references/handoff_template.md instead of ending on a prose-only recap.
```

## Why this is a prompt problem, not a skill bug

The skill's SKILL.md and references/*.md specify verdict taxonomy, gating logic, and the
per-gene reasoning discipline, but never name `triage/curation_log.tsv` or the batch-file naming
scheme — those are conventions, not contract. Without re-stating them, a session is free to
satisfy the skill's actual requirements (per-gene verdicts recorded somewhere) while still
producing a differently-shaped deliverable. See `docs/decisions_log.md` (2026-07-18 and
2026-08-28 entries, Furcifer pardalis) for the incident this template is meant to prevent.

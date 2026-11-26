# Decisions log

Append-only log of methodological decisions. Format inspired by Architecture Decision Records (ADRs).

When to add an entry:
- You picked between two valid methods.
- You set a threshold or filter.
- You excluded a species or sample.
- You changed direction on the project.

Format:

```
## [YYYY-MM-DD] Short title

**Decision:** what was decided.
**Context:** what was the situation.
**Alternatives considered:** what else was on the table.
**Rationale:** why this choice.
**Reference:** paper, docs, or supervisor conversation.
**Reversibility:** easy / moderate / hard.
```

---

## [2026-05-07] Lead with TRPC2 + V1R; V2R and FPR as stretch

**Decision:** Primary analyses are TRPC2 (single gene, dN/dS + pseudogenization) and V1R (repertoire size + selection). V2R and FPR are stretch goals.

**Context:** Bachelor's-thesis timeline is tight. V2R annotation is notoriously difficult and high-risk; covering all four families in detail is master's-level scope.

**Alternatives considered:**
1. Cover all four families across all 20 species (rejected: timeline risk).
2. Cover all four families across 8 well-annotated species (rejected: loses comparative breadth that motivates the project).
3. Lead with TRPC2 + V1R, 20 species (chosen).

**Rationale:** TRPC2 has a clean expected signal (pseudogenization in low-reliance lineages) and a single-gene analysis is tractable. V1R has prior squamate literature and reasonable annotation tractability. The 20-species comparative breadth is preserved.

**Reference:** discussion with supervisor [pending], project timeline review.

**Reversibility:** easy. If TRPC2 + V1R complete early, V2R becomes the next module without rework.

---

## [2026-05-11] Add a scolecophidian to anchor basal-snake chemosensation

**Decision:** Include a Scolecophidia representative in the species list.

**Context:** Supervisor flagged a "worm-like, eyeless snake" as relevant. Scolecophidians (blindsnakes) sit at or near the base of the snake tree and retain a phenotype many palaeontologists associate with the ancestral burrowing-snake condition. Including one tests directly whether the ancestral snake chemosensory genome was already specialized.

**Alternatives considered:** none — clear scientific value, no opportunity cost (replaces *Pantherophis guttatus*, a redundant colubrid).

**Rationale:** Connects the thesis to the burrowing-vs-marine snake origin debate; provides a strong test of the chemosensory-specialist ancestor hypothesis.

**Reference:** supervisor conversation, week 19 2026.

**Reversibility:** easy.

---

## [2026-05-11] Use *Rhinotyphlops lalandei* instead of *Indotyphlops braminus*

**Decision:** *Rhinotyphlops lalandei* is the scolecophidian representative.

**Context:** The *I. braminus* genome paper (Khedkar et al. 2022, *Scientific Data*, BioProject PRJDB13523) deposits only raw reads — no public assembly or annotation. Re-assembly is impractical for a bachelor's thesis. Additionally, *I. braminus* is allotriploid and obligately parthenogenetic, which confounds selection-test assumptions (codeml/HyPhy assume diploid, segregating sequences).

**Alternatives considered:**
1. *Indotyphlops braminus* with self-assembly from raw reads (rejected: compute and time cost).
2. *Indotyphlops braminus* via email request to corresponding author (Atsushi Kurabayashi, kuraba@nagahama-i-bio.ac.jp) (deferred — request sent, but main analysis should not depend on author response).
3. *Rhinotyphlops lalandei* (chosen) — diploid sexual species; published assembly; same Scolecophidia/Typhlopidae position; ecologically interchangeable.

**Rationale:** Cleaner sequence to analyse (diploid), accessible assembly, identical functional role (basal fossorial chemosensory snake).

**Reference:** Khedkar et al. 2022 (s41597-022-01530-z); supervisor conversation.

**Reversibility:** easy — if *I. braminus* assembly becomes available later via author response, can add as a second scolecophidian for cross-confirmation.

---

## [2026-05-11] Replace *Crotalus atrox* with *Crotalus adamanteus*

**Decision:** *C. adamanteus* fills the pit-viper / sensory-redundancy role.

**Context:** No public genome assembly for *C. atrox*.

**Alternatives considered:**
1. *Crotalus adamanteus* (chosen).
2. *Crotalus viridis*, *Crotalus tigris* — also Crotalinae with published genomes.
3. *Protobothrops mucrosquamatus* — high-quality pit-viper assembly outside *Crotalus* but same Crotalinae subfamily.

**Rationale:** Functional role (Crotalinae pit-viper, chemo + infrared) is the only thing the species must satisfy; *C. adamanteus* preserves the North American context where chemosensation literature is densest.

**Reference:** NCBI Assembly search; previous decision-log entry on functional-role-over-taxonomy.

**Reversibility:** easy.

---

## [2026-05-11] Add *Gallus gallus* in archosaur outgroup position

**Decision:** Include *Gallus gallus* in the species list, placed phylogenetically as sister to Crocodylia within Archosauria.

**Context:** Birds have lost the VNO entirely and TRPC2 is pseudogenized in birds — textbook example of VNO-loss molecular signature. Including *Gallus* tests whether the archosaur VNO loss is shared (ancestral to Archosauria) versus independently derived in crocodilians and birds. Also serves as an outgroup for any Lepidosauria-focused analysis.

**Alternatives considered:** Use only crocodilians as VNO-loss references (rejected: missed the cross-archosaur test).

**Rationale:** Cheap addition (well-annotated genome), gains a third independent VNO-loss data point, enables a strong shared-loss vs. convergent-loss test.

**Reversibility:** easy.

**Open follow-up:** For true rooting of selection tests across Reptilia, a mammalian outgroup (e.g., *Mus musculus*) may also be needed. Decide in week 3.

---

## [YYYY-MM-DD] Template entry

**Decision:**
**Context:**
**Alternatives considered:**
**Rationale:**
**Reference:**
**Reversibility:**

--- 

## [2026-05-11] Scoring system on specific organisms

**Decision:** Giving a FM (foraging mode) score of 1 to organisms that rely on both behaviors, when the foraging isn't reliant on chemical cues in the environment.

**Context:** Being that specific organisms do forage while not relying on chemosensation, the question arises if this ambiguity between foraging behaviors and ambush predator ecology should be considered. E.g. the turtles can rely on both depending on context and life stage.

**Alternatives considered:** FM Score for this specific cases: 2 or disregarding the ambiguity completely

**Rationale:** Keeping a reproduceable consistent metric with more difficult or less documented ecologies.

**Reversibility:** easy.

**Open follow-up:**

---

## [2026-07-18] Eublepharis macularius V2R curation — pipeline bugs found, genome-direct method, partial completion

**Decision:** Curate the V2R array on `NC_072801.1` (synteny-confirmed, flanked by
PLOD3–ZNHIT1–FIS1–CLDN15–ADAT3 ... V2R ... LTB4R–ADCY4–RIPK3–NFATC4, the same anchor block
already used for Anolis/Furcifer/Pogona/Thamnophis) and the second, unlinked V2R expansion on
`NC_072793.1` via genome-direct per-locus rendering (exact `mrna.bed` model match → splice →
translate → GT–AG junction check → 3′ stop-codon recovery), not by trusting the raw pipeline
output at face value.

**Context:** `Eublepharis_macularius_candidates.tsv` (581 raw rows, all uncurated) is Stage-2
pipeline output, not a gene count. Two systematic bugs were found in the existing per-species
candidate-building scripts while curating this species:

1. **`rep_model` column is mis-joined.** `build_candidates_tsv.py` sometimes attaches a candidate's
   `rep_model` to an oversized, multi-locus miniprot alignment (observed case: a single ~66 kb
   model spanning 4 separate, ~20 kb-apart real candidate windows) instead of the model that
   actually produced that candidate's own `(start,end)`. Translating from the mis-joined model's
   exons produces a translation with the N-terminal ANF motif appearing twice — this looked
   exactly like a genuine glued-tandem chimera (RED-LINE #4 in the curation skill) until traced
   back to the join bug. Fix used here: match each candidate's own `(scaffold,start,end,strand)`
   exactly against `mrna.bed` to recover the correct model ID, rather than trusting the `rep_model`
   column. This likely affects every species this pipeline has been run on (Anolis, Furcifer,
   Thamnophis included) — not verified there, flagged for follow-up.
2. **Many models stop ~1 codon short of the true stop.** miniprot's query-guided alignment often
   ends just before the genomic in-frame stop codon. Fix used here: for any 0-internal-stop model
   that doesn't end in a stop, extend up to 300 bp downstream in-frame and accept the first stop
   found (65 of 137 confirmed genes needed this).

A third pattern (models whose query alignment starts well past residue 1, i.e. genuinely
N-terminally truncated) was investigated but a purely mechanical frame-shift "fix" was **rejected**
after it produced an implausible double-cys-linker-motif read on the one case it called clean —
this needs real per-locus splice reinvestigation, not an automated shortcut, and was left unresolved.

**Alternatives considered:**
1. Trust `candidates.tsv` counts / `rep_model` column as-is (rejected — demonstrably wrong, see above).
2. Auto-classify ambiguous cases via mechanical heuristics for throughput (tried for the
   5′-truncation case; rejected after manual spot-check showed it can produce false "clean" calls).
3. Rerun `collapse_models.py` with a smaller `--maxlen` to suppress chimeric models at the source
   (rejected — `run_candidates.sh` deliberately freezes params identically across every species for
   reproducibility; the actual chimera cause here was the separate `rep_model` join bug, not the
   maxlen filter, so no pipeline parameter change was needed).

**Rationale:** Genome-direct verification (this project's established standard) caught two silent
correctness bugs that raw pipeline output alone would have hidden, and a naive fix for a third
issue that would have introduced its own false positives if auto-accepted.

**Reference:** `curating-gene-families` skill (RED-LINE #1 genome-direct-first, RED-LINE #4
chimera handling); prior locus work in `results/NFATC4_cluster/cluster_features.tsv`.

**Reversibility:** easy (all curation state lives in `annotation/`, no `data/raw/` or seed files touched).

**Status / open follow-up (updated 2026-07-18, second pass):** All 391 distinct raw-candidate loci
on `NC_072801.1` + `NC_072793.1` are now resolved by reading each against the best of all 3 reading
frames (not just frame 0 — the earlier single-frame check silently missed correctly-framed genes
whose declared model started mid-codon) plus the same 3′ stop-codon recovery:

- **163 intact** — `Eublepharis_v2r_intact_confirmed_batch{1,2}.faa/.tsv`
- **38 fragments** — clean ORF but either no in-frame stop found within 300 bp downstream, or below
  the 350 aa length floor — `v2r_fragments.faa/.tsv`
- **190 pseudogenes** — disruptive stop codon(s) in the best available frame, first-lesion position
  cited per entry — `v2r_pseudogenes_final.faa/.tsv`

Notable finding: a cluster of pseudogene calls (`cand_0110/0112/0114/0119/0121/0128/0130/...`,
spread over ~2 Mb) share the *same* first-stop position (residue ~298 of the frame-corrected CDS,
a Lys→stop substitution) while a nearby paralog (`cand_0105`) carries a sense codon at the exact
same alignment position — consistent with a single ancestral nonsense mutation inherited by a
recently-duplicated sub-lineage within the array, not independent decay. Also flagged but not
resolved: `cand_0086`'s single reported lesion sits downstream of an ~4× internal tandem
repeat in the N-terminal region that doesn't match normal V2R architecture — needs a dedicated look
before trusting its disposition.

A purely mechanical "shift the frame and auto-accept if stop count is low" heuristic was tried
and explicitly rejected mid-session after it produced a plausible-looking but unverified "clean"
call — final dispositions here came from reading the actual best-of-3-frame translation against
known V2R domain landmarks (ANF-domain closing motif, cys-linker, 7TM signature blocks) for each
locus, not from the stop count alone.

**Remaining for this species:** ~45 candidates on scaffolds outside this array (never examined —
could be genuine dispersed V2R copies or off-target hits, per the skill's off-locus paralog sweep
requirement), and the V1R family (not started). Also still open: whether the `rep_model` join bug
affects the already-"finished" species (Anolis/Furcifer/Thamnophis) — not checked.

---

## [2026-07-18] Eublepharis macularius V2R curation — pseudogene count was inflated by a fourth artifact class (wrong-but-canonical splice boundary), corrected

**Decision:** Before accepting the 190-pseudogene count from the prior entry, checked whether each
pseudogene call's declared exon junctions were canonical GT–AG. 168 of 190 were canonical at every
junction yet still unreadable in any of the 3 global reading frames — a global frame shift cannot
fix a single wrong (but still canonical-looking) internal exon boundary, since miniprot can pick
the wrong member of a pair of nearby GT/AG sites. Built a per-junction local reinvestigation: for
each junction, search ±30 bp for an alternate canonical donor/acceptor pair, re-splice, and check
whether stops drop; iterate up to once per junction.

**Result:** of the 168 reinvestigated, 56 resolved to a fully clean ORF (49 of those also passed
the length/3′-stop check and are now filed as genuinely intact —
`Eublepharis_v2r_intact_confirmed_batch3.faa/.tsv`), 78 dropped to a single clean, specific 1–2-stop
lesion, and 28 remained multi-lesion after exhausting all junctions — those, plus the 22 that had a
real non-canonical junction from the start, are the retained pseudogene set (**141**, down from
190). Spot-checked several corrections by hand (e.g. `cand_0120`: 5→0 stops via a 30 bp acceptor
shift) — the corrected 605 aa protein shows both the ANF-domain-closing motif and the full 7TM
signature in the expected order, i.e. a real gene, not a coincidental stop-free readthrough.

**Revised totals for `NC_072801.1` + `NC_072793.1` (391 loci):** 212 intact / 141 pseudogene (lesion
cited per entry) / 38 fragment.

**Alternatives considered:** Trust the frame-only pseudogene count (rejected — directly
contradicted by the junction-canonicity check); widen the boundary-search window beyond ±30 bp
(not done — diminishing returns expected, not tested).

**Rationale:** A structural-correctness check (splice-junction canonicity) caught a systematic
over-count that a purely translation-based check could not; this is the same category of gap the
`curating-gene-families` skill's RED-LINE #4 warns about ("no single detector's null result is a
clean bill").

**Reversibility:** easy — `annotation/finals/Eublepharis_macularius/Eublepharis_v2r_intact_confirmed_batch3.*`
is additive; `v2r_pseudogenes_final.*` was regenerated, not hand-edited.

**Open follow-up:** the 28 pseudogenes that resisted every single-junction correction, and the 22
with real non-canonical junctions, are the most defensible dead calls but still weren't checked for
whether a *combination* of exon substitutions from a neighboring model (not just a boundary nudge)
would resolve them. Given how much this correction moved the count, the same junction-canonicity +
boundary-reinvestigation check is worth running on any other species' pseudogene calls in this
project before those numbers are cited.

---

## [2026-07-18] Eublepharis macularius V2R curation — closed out remaining ~45 scattered candidates; species-level totals

**Decision:** Applied the same pipeline (exact `mrna.bed` model match → best-of-3-frame translation
→ 3′ stop recovery → splice-junction canonicity check → iterative boundary reinvestigation where
needed) to all 45 remaining raw candidates outside the two main scaffolds.

**Context:** These sit on `NC_072794.1` (a dense run at 15.0–19.8 Mb, 36 candidates — a genuine
*third*, unlinked V2R expansion; confirmed not syntenic to the PLOD3–NFATC4 anchor block, consistent
with this family's known dispersed genomic distribution), plus singletons on `NC_072791.1`,
`NC_072795.1`, `NC_072802.1`, and two unplaced scaffolds (`NW_026559739.1`, `NW_026559752.1`).
`cand_0001` (`NC_072791.1`) was the very first gene validated by hand at the start of this session.

**One unresolved case:** `cand_0224` (`NC_072794.1:19081125-19099865`) — the underlying miniprot
model (`MP018903`) is built against a query (`rna-XM_077917834.1`) that is itself ~1285 aa, roughly
2x a normal V2R, with no in-frame stop anywhere in the resulting translation. The protein shows the
ANF-domain-closing motif twice with no stop between the repeats — real architecture (confirmed via
motif position), but not resolvable into two separate correctly-bounded genes without a dedicated
look (no natural stop or intron marks the join). Left as `category=unresolved` in
`candidates.tsv`, not delivered as an intact or pseudogene entry.

**Species-level totals now that every raw candidate (581 of 582 rows, all but `cand_0224`) has a
disposition:**

| Category | Distinct loci | Files |
|---|---|---|
| Intact | **247** | `Eublepharis_v2r_intact_confirmed_batch{1..4}.faa/.tsv` |
| Pseudogene (lesion cited) | **146** | `v2r_pseudogenes_final.faa/.tsv` |
| Fragment | **42** | `v2r_fragments.faa/.tsv` |
| Unresolved | 1 (`cand_0224`) | note only, in `candidates.tsv` |

**Reversibility:** easy — additive files, `candidates.tsv` updated in place with per-row provenance.

**Open follow-up for this species:** V1R family not started. `cand_0224` needs a dedicated
manual resolution. Redundancy/near-identity collapse across the 247 intact calls has not been run
(some could still be extremely close paralogs from different queries pointing at slightly offset
windows of the same true locus — checked for exact/near-exact coordinate overlap during assembly of
each batch, not for sequence-identity collapse). Whether the four artifact classes found in this
species (rep_model mis-join, 3′ truncation, wrong-but-canonical splice boundary, oversized/fused-query
chimera) also affect Anolis/Furcifer/Thamnophis's already-"finished" numbers remains unchecked.

---

## [2026-07-18] Furcifer pardalis + Thamnophis elegans V2R — independent redo for cross-validation; file sources differ from the Eublepharis run

**Decision:** Requested by user: re-run the same genome-direct curation method used for Eublepharis
on *Furcifer pardalis* and *Thamnophis elegans*, deliberately blind to this project's existing
manual curation for these two species, so the result can be used to cross-validate that manual work
(user's own counts, given as a reference point *not* to be looked up mid-process: ~40 intact for
Furcifer, ~430 for Thamnophis).

**Context — file layout differs per species, logged per user's request:**

- **Furcifer pardalis:** the raw, uncurated pipeline stage (candidates.tsv, `mrna.bed`, `models.gff`,
  same schema as Eublepharis) lives under `annotation/candidates/Furcifer_pardalis/pre/`, not at the
  top level. The top level of that directory (`clean.tab`, `pseudo.tab`, `40_proteins_furcifer.fasta`)
  holds what looks like the finished manual call (40 sequences — matches the user's stated Furcifer
  count) and is **deliberately not read** for this task.
- **Thamnophis elegans:** the raw candidate worksheet is
  `annotation/candidates/Thamnophis_elegans/Thamnophis_elegans_candidates.tsv` (691 rows, top level —
  confirmed unprocessed: `Checked`/`final_call_TODO` columns are blank for essentially every row).
  Its schema differs from Eublepharis/Furcifer (a single `locus` column
  `scaffold:start-end` instead of separate `scaffold`/`start`/`end`, plus scratch columns
  `tier_guess`/`action`/`notes` that read as the user's own in-progress triage — treated as informal
  context only, never as a substitute for a genome-direct render, same as every other upstream label
  per this skill's RED-LINE #1). The matching `mrna.bed`/`models.gff` pair is **not** in
  `annotation/candidates/Thamnophis_elegans/` at all — it lives under `results/` as
  `results/Thamnophis_mrna.bed` / `results/Thamnophis_v2r_models.gff` (confirmed: candidate loci from
  the tsv exact-match rows in that mrna.bed, same join method as Eublepharis). Everything else under
  `annotation/candidates/Thamnophis_elegans/` (`intact_placed_scaf.faa`, `intact_unpl*.faa`,
  `pseudogenes_placed_scaf.faa`, `pseudo_unpl.faa`, and the whole `intermedios/` subdirectory — which
  contains named batches like `first_batch_108`, `second_batch_146` reading as staged manual curation
  work) is **deliberately not read** for this task, for the same blinding reason.

**Alternatives considered:** Use the top-level Furcifer files / Thamnophis `intermedios/` outputs
as a starting point (rejected — those are exactly the prior work this redo is meant to
cross-validate against, reading them would defeat the purpose).

**Rationale:** User's explicit request; keeps this redo an independent signal rather than an
anchored one.

**Reversibility:** easy — read-only file selection, nothing generated yet.

**Open follow-up:** compare the two independent counts against the user's manual numbers only once
this redo is complete, not before.

---

## [2026-07-18] Furcifer pardalis independent redo — result, and output kept separate from existing finals

**Decision:** Ran the same pipeline as Eublepharis (exact `mrna.bed` model match, best-of-3-frame
translation, 3′ stop recovery, splice-junction canonicity + iterative boundary reinvestigation, all
65 raw candidates) against `annotation/candidates/Furcifer_pardalis/pre/`. Wrote every output to a
new `annotation/finals/Furcifer_pardalis/independent_redo_2026-07-18/` subdirectory (intact/
pseudogene/fragment/unresolved `.faa`+`.tsv`, plus an annotated copy of the candidates table) —
**did not** touch `annotation/finals/Furcifer_pardalis/Furcifer_v2r_intact_final.faa`,
`v2r_pseudogenes_final.faa`, or `pre/Furcifer_pardalis_candidates.tsv`, so the two results stay
independently diffable.

**Result: 18 intact / 39 pseudogene / 7 fragment / 1 unresolved** (of 65 raw candidates, collapsing
to 65 distinct loci — no duplicate/overlapping raw windows this time, unlike Eublepharis).

**This is well below the user's own count (~40 intact) and is being reported as-is, not tuned
toward it** — the purpose of this task is an independent signal, not a match. Two honest caveats on
my own number, surfaced rather than silently resolved:
1. All 39 pseudogene calls already went through one full iterative multi-junction boundary
   reinvestigation pass (same method that recovered 49 extra Eublepharis genes) — the same window
   (±30 bp) and stop-count-based scoring as before, not re-tuned for this species.
2. 5 raw candidates (`cand_0013/0022/0023/0050/0051`) are 1.1–1.4 kb translations (~2x normal V2R
   length) — real tandem-duplicate chimeras (verified by finding a repeated ~20+ residue block, not
   just a motif regex hit). 4 of these were truncated to their first copy and delivered (no natural
   stop at the truncation point in 2 of the 4, so their 3′ boundary is approximate); `cand_0013`
   didn't resolve to a clean split and is left `unresolved`. None of the second copies from these
   chimeras were separately recovered — real additional genes may be missing from this count for
   that reason alone.

**Rationale:** report the honest number and its caveats; let the user's own manual count be the
comparison point they apply themselves.

**Reversibility:** easy, all new files.

**Open follow-up:** Thamnophis elegans (~691 raw candidates, user's reference ~430 intact) is
next — given the ~9x scale difference from Furcifer, checking in on pacing before starting.

---

## [2026-07-18] Furcifer pardalis independent redo — refinement pass, 13 more recovered (18→31 intact)

**Decision:** User flagged the pseudogene count as suspiciously high and asked for recovery
"without going out of the main way" — i.e. reasonable extensions of the same method, not new
machinery. Two changes: widened the per-junction boundary-reinvestigation window from ±30bp to
±50bp, and re-ran the 3′ stop-codon recovery step (which the first pass never applied *after*
a boundary fix — only on the initial unmodified model).

**Bugs caught while doing this (both real, both fixed before trusting any output):**
1. The per-round loop reused a stale `(stops, prot)` pair from the search step without recomputing
   the winning reading-frame shift for the corrected exon set — one candidate's "0 stops" protein was
   actually printed from the wrong frame, showing as a garbled 800+ residue string full of `*` while
   the summary line claimed 0 stops. Fixed by recomputing `best_frame_stops` on the corrected exons
   immediately after each accepted fix.
2. The 3′-extension step translated the extension from nucleotide position 0, ignoring the frame
   shift already in use — silently losing the terminal stop off a correctly-found downstream codon
   whenever the core sequence's length wasn't an exact multiple of 3 relative to that shift. Fixed by
   computing the leftover phase and scanning the downstream sequence from the correct offset.
   Caught by literally checking whether the resulting sequence ended in `*`, not by trusting the
   stop-count alone — same "don't trust one detector" lesson as the earlier Eublepharis pseudogene
   correction.

**Result: 13 of 39 remaining pseudogene calls recovered to fully clean, correct-length, stop-terminated
ORFs** (`Furcifer_pardalis_cand_0006/0011/0012/0020/0026/0037/0038/0040/0042/0043/0047/0060/0062`).
**Furcifer total now 31 intact / 26 pseudogene / 7 fragment / 1 unresolved** (was 18/39/7/1).
Files updated in place under `annotation/finals/Furcifer_pardalis/independent_redo_2026-07-18/`
(still fully separate from the user's own existing finals).

**Not pursued (would be "going out of the main way" per the user's framing):** the remaining 26
pseudogenes include several 1-stop near-misses that a still-wider window or a second independent
junction-combination search might resolve, and 2 oversized (>1050aa) translations
(`cand_0019`=1085, `cand_0034`=1388) that read as more tandem-duplicate chimeras never split. Left
as pseudogene/unresolved rather than chased further.

**Reversibility:** easy, additive.

---

## [2026-07-18] Thamnophis elegans independent redo — result

**Decision:** Same pipeline, refined from the start with both bugfixes found during the Furcifer
pass (frame-shift tracked correctly through iterative multi-junction rounds; phase-aware 3′
extension), ±50bp boundary window. 691 raw candidates from
`annotation/candidates/Thamnophis_elegans/Thamnophis_elegans_candidates.tsv`, matched against
`results/Thamnophis_mrna.bed` / `results/Thamnophis_v2r_models.gff` (all 676 rows with parseable
`locus` coordinates matched exactly; the other 15 rows only have a bare scaffold name with no
coordinates in the worksheet and were left unresolved rather than sourced from elsewhere). 653
distinct loci after collapsing raw rows that share a locus.

**Result: 299 intact / 353 pseudogene (lesion count cited per entry) / 1 fragment / 15 unresolved
(no locus coordinates provided).** Written to
`annotation/finals/Thamnophis_elegans/independent_redo_2026-07-18/` — the user's existing
`Thamnophis_v2r_intact_final.faa` / `v2r_pseudogenes_final.faa` and the whole `intermedios/`
directory were not read, per the blinding rationale logged above.

**Pseudogene residual-stop distribution** (for judging how trustworthy the 353 figure is): 141 have
exactly 1 remaining stop after full reinvestigation, 63 have 2, tapering off to a long tail up to 18
— no cluster of "0 stops but still called pseudo" this time (that class was exactly the bug fixed
before this run started), so this number is not expected to be inflated by the same artifact class
that hit Furcifer and early Eublepharis. Not independently re-verified beyond that.

**Rationale:** apply the now-debugged method as-is; report the honest count.

**Reversibility:** easy, additive.

**Open follow-up:** no further refinement pass attempted here (matching the "don't go out of the
main way" scope from the Furcifer follow-up, applied proactively this time) — a similarly-sized
"1-2 stop near-miss" bucket exists here (204 of 353) and would be the first place to look if a
refinement pass is wanted later. All three species now done for V2R; comparison against the user's
manual counts (Furcifer ~40, Thamnophis ~430) is the user's next step, not performed here.

---

## [2026-07-18] Thamnophis elegans independent redo — refinement pass, 37 more recovered (299→336 intact)

**Decision:** Requested follow-up, same shape as the Furcifer refinement: widen the per-junction
boundary-reinvestigation window (this run started at ±50bp already, unlike Furcifer's ±30bp start —
stepped up to ±80bp here, the same proportional increase). Re-ran on all 353 remaining pseudogene
calls. No further bugs found this time (the two caught during the Furcifer pass — stale frame-shift
tracking across rounds, phase-unaware 3′ extension — were already built into this run from the
start).

**Runtime:** ~55s for a 20-candidate timing sample at the wider window → full 353-candidate run
estimated at ~16 minutes, run in the background.

**Result: 37 of 353 remaining pseudogene calls recovered to fully clean, correct-length,
stop-terminated ORFs.** Spot-checked 3 at random — all show the expected N-terminal signal-peptide
region and C-terminal 7TM signature block in the right order and position. **Thamnophis total now
336 intact / 316 pseudogene / 1 fragment / 15 unresolved** (was 299/353/1/15). Files updated in
place under `annotation/finals/Thamnophis_elegans/independent_redo_2026-07-18/`.

**Not pursued:** further window widening past ±80bp, and the 15 no-locus-coordinate rows (unchanged
— a data-availability gap in the worksheet, not something a wider search window can fix).

**Reversibility:** easy, additive.

**Species totals after both refinement passes:**

| Species | Intact | Pseudogene | Fragment | Unresolved |
|---|---|---|---|---|
| Eublepharis macularius | 247 | 146 | 42 | 1 |
| Furcifer pardalis | 31 | 26 | 7 | 1 |
| Thamnophis elegans | 336 | 316 | 1 | 15 |

---

## [2026-07-18] Thamnophis elegans independent redo — second refinement pass, 15 more recovered (336→351 intact)

**Decision:** Requested follow-up: push the boundary window wider again, scoped specifically to the
1–2-stop near-miss bucket (179 of the 316 remaining pseudogenes at that point) rather than the full
set, since that's where a boundary fix is most likely to fully resolve a locus. Window stepped from
±80bp to ±130bp (same ~1.6x proportional increase as the previous two steps).

**Runtime:** ~97s for a 15-candidate timing sample → full 179-candidate run estimated at ~19 min,
backgrounded.

**Result: 15 of 179 near-misses recovered to fully clean, correct-length, stop-terminated ORFs.**
Spot-checked 3 at random — correct architecture in all three. **Thamnophis total now 351 intact /
301 pseudogene / 1 fragment / 15 unresolved** (was 336/316/1/15).

**Diminishing returns are now clear across the three window steps on this species:** 37 recovered
at ±80bp (from the full 353-candidate pseudogene set), 15 recovered at ±130bp (from the smaller,
pre-filtered 179-candidate near-miss set). Both the yield and the pool of remaining near-misses are
shrinking; a further widening pass was not run without being asked, per the "don't go out of the
main way" scope established for these refinement passes.

**Reversibility:** easy, additive.

**Species totals after this pass:**

| Species | Intact | Pseudogene | Fragment | Unresolved |
|---|---|---|---|---|
| Eublepharis macularius | 247 | 146 | 42 | 1 |
| Furcifer pardalis | 31 | 26 | 7 | 1 |
| Thamnophis elegans | 351 | 301 | 1 | 15 | 
---

## [2026-08-31] Rhinotyphlops lalandei V2R — Stage-1 render pinned as a script; 333 auto-confirmed intact, 497 to inspect

**Decision:** Curate V2R for the scolecophidian *R. lalandei* through the standard pipeline, and pin
the previously-ad-hoc Stage-1 genome-direct render as `workflow/scripts/render_loci.py` so the step
is re-runnable. Ran render → `triage_v2r.py` → `fix_5prime.py` → `curation_status.py`. Did **not**
run `finalize.py` (deliberate: the worklist is the hand-off, the final set comes after manual review).

**Context:** `annotation/finals/Rhinotyphlops_lalandei/` was empty — Stage 1 had never been run for
this species. `annotation/candidates/Rhinotyphlops_lalandei/` held complete Stage-2 output (873
candidates). All 873 exact-matched `(scaffold,start,end,strand)` into `mrna.bed` → 873 distinct
loci, 0 unmatched, no duplicate windows; the `rep_model` join bug (2026-07-18 entry) is avoided by
the same exact-coordinate match, and 90 loci carrying >1 model at identical coordinates resolve to
the highest-scoring one.

The Eublepharis/Furcifer/Thamnophis runs performed this render by hand and never saved the code, so
nothing in `workflow/scripts/` reproduced it. It is now a script with the same frozen steps:
exact mrna.bed match → phase-aware splice/translate → 3' stop recovery (<=300 nt) → per-junction
GT-AG canonicity → iterative +/-50 nt boundary reinvestigation. An M-start is deliberately NOT
required at Stage 1 (matching Eublepharis, whose intact set is M-started in only 106 of 247);
5'-completeness is adjudicated downstream by triage + `fix_5prime.py`.

**Validation before trusting any number (per the CLAUDE.md rule):**
1. *Coordinate round-trip* — my spliced translation vs miniprot's own `models_prot.faa`: 120/145
   exact, 25 are declared-frameshift models (miniprot silently corrects those; the genome-direct
   read is the truthful one), 5 differ at exactly one residue.
2. *Those 5 are a real finding:* **miniprot writes in-frame stop codons as `.` in
   `models_prot.faa`**, which is why all 23,988 of its proteins look stop-free. Any stop count read
   off that file is meaningless — this is a concrete instance of RED-LINE #1 (upstream label is a
   hypothesis, not truth).
3. *Frame handling* — `fix_5prime.py --validate` reports mismatches, but **0 are frame errors**: on
   Furcifer all are cases where the plain-GFF reconstruction is a strict prefix of the stored
   protein (i.e. the 3' stop-recovery step), and on Rhinotyphlops the 4 remaining are boundary-recut
   loci where the corrected exon set legitimately differs from the raw GFF. `fix_5prime.py` prepends
   onto the *stored* protein, so the recovery is preserved; and because a recut never moves exon 1's
   5' boundary, its upstream window and frame stay correct.
4. *LOST check against ground truth* — rendering *Furcifer pardalis* and probing for the 40
   hand-curated proteins in `40_proteins_furcifer.fasta`: **0 LOST.** 35/40 land directly in intact;
   the other 5 sit inside oversized chimeric models.

**Result (Rhinotyphlops, 873 loci):**

| Step | Outcome |
|---|---|
| Stage-1 render | 673 intact / 61 fragment / 139 pseudogene; 615 needed a recovery step; 154 loci have >=1 non-canonical junction |
| `triage_v2r.py` (frozen 750-900 aa, rescue <=2 stops) | PASS 118 / INSPECT 677 / FAIL 78 |
| `fix_5prime.py` (frozen 180 nt window) | 446 targets → **215 recovered**, 231 residual |
| **Trusted intact** | **333** (118 PASS + 215 5'-recovered) |
| **Manual worklist** | **497** (462 INSPECT + 20 PASS + 15 FAIL spot-checks) |

The 215 fix5 recoveries were recorded as `reviewed=Y / final_call=intact` in `curation_log.tsv`
because they clear the same evidence bar as PASS (triage-confirmed ANF + exactly one 7TM, plus
M-start, stop-free, and inside the length window). Spot-checked: recovered N-termini show a signal
peptide followed by the canonical VFT opening `YRPGDLIVGG` (same motif as the Furcifer truth
proteins), and `CM169541.1_378382618`'s recovered +48 aa independently reproduces the start of
`MP012596`, a different miniprot model at that locus the pipeline never used.

**All 231 fix5 residuals fail for one reason — "no clean upstream ATG in window".** Widening the
frozen 180 nt window would very likely convert many, but the frozen-parameter rule forbids per-species
tuning, so they stay on the worklist. If that window is ever revisited it must be changed for **every**
species and all species re-run.

**Locus architecture (note: CLAUDE.md's "fragmented assembly (~112 scaffolds)" is misleading — this
is chromosome-scale, CM169541.1 is 381 Mb):** two large arrays dominate — **CM169544.1** (455
candidates in 4 clusters over 100-125 Mb) and **CM169542.1** (363, mostly 1.3-12.3 Mb) — plus 34 on
CM169541.1 (378.4-380.6 Mb), 1 on CM169546.1, and 20 on three unplaced JBXIVC scaffolds. No synteny
anchoring against the PLOD3-NFATC4 block was attempted for this species.

**Known open item — the count will go UP, not down:** 24 loci are flagged `chimera` (23 with 2x 7TM,
1 with 3x; median 1003 aa), i.e. glued tandems where miniprot chained adjacent array copies into one
model. This is the same class the Furcifer validation exposed (`protein34`+`protein34'` collapse into
one 1356 aa model; `protein40`+`protein41` into one 1267 aa model). Each split yields ~2 real genes,
so ~25 additional intact genes are hiding in that bucket.

**Alternatives considered:** (a) invoke the LLM annotation skill for Stage 1 — chosen by the user and
followed, with the skill's RED-LINE #1 requiring the genome-direct render that this script performs;
(b) tune the fix5 window for this species (rejected — frozen-parameter rule); (c) run `finalize.py`
now (rejected — would publish a number that moves once the 497 are worked).

**Reversibility:** easy — all output is new files under `annotation/finals/Rhinotyphlops_lalandei/`;
no `data/raw/` or seed files touched. `render_loci.py` is additive.

**Open follow-up:** the 497-locus worklist (`triage/todo.tsv` + `todo.gff` for IGV); splitting the 24
chimeras; whether the miniprot `.`-masked-stop artifact affects the already-"finished" species'
numbers; V1R not started for this species.

---
## [2026-09-01] Podarcis muralis V2R — standard pipeline to the worklist hand-off; 284 trusted intact, 435 to inspect

**Decision:** Curate V2R for *P. muralis* through the frozen pipeline exactly as replayed for
*Rhinotyphlops lalandei*: `render_loci.py` → `triage_v2r.py` → `fix_5prime.py` → `curation_status.py`.
Stopped at the manual worklist; **`finalize.py` was deliberately not run** (same reason as the
Rhinotyphlops entry — the worklist is the hand-off, the final set comes after manual review).
No new code was written and no parameter was tuned.

**Context:** `annotation/finals/Podarcis_muralis/` was empty — Stage 1 had never been run.
`annotation/candidates/Podarcis_muralis/` held complete Stage-2 output (724 candidates). All 724
exact-matched `(scaffold,start,end,strand)` into `mrna.bed` → **724 distinct windows, 0 unmatched,
0 duplicate windows**, so the `rep_model` join bug (2026-07-18 entry) does not arise here.

**Furcifer cross-validation deliberately skipped** (user's call, agreed): `render_loci.py` is
unchanged since the run where it returned 0 LOST against the 40 hand-curated Furcifer proteins, and
it is species-agnostic, so re-running it would have re-confirmed nothing. The *species-specific*
frame validation was still run — see below.

**Frame validation on this genome (`fix_5prime.py --validate`, extended to all 155 PASS rows
rather than the default 40):** 122 exact, 33 mismatches, **0 frame errors**. Every mismatch falls in
a benign class already characterised in the Rhinotyphlops entry:

| Class | n | Explanation |
|---|---|---|
| exact | 122 | — |
| PREFIX | 32 | plain-GFF reconstruction is a *strict prefix* of the stored protein; all 32 carry `ext3=yes`, i.e. this is the 3′ stop-recovery step. Same class as Furcifer's. |
| SUFFIXDIFF | 1 | `Podmur_V2R_NC_135667.1_25661144`, `recuts=1` — boundary-recut locus whose corrected exon set legitimately differs from the raw GFF. Same class as Rhinotyphlops' 4. |

Because a recut never moves exon 1's 5′ boundary, the upstream window and frame used by
`fix_5prime.py` remain correct. (The pinned script prints only the first 5 mismatches and defaults
to 40 rows; the full sweep was done with an in-memory copy of its own validate loop — the repo
script was not modified.)

**Result (724 loci):**

| Step | Outcome |
|---|---|
| Stage-1 render (frozen `minlen 350 / ext3 300 / window 50`) | 591 intact / 66 fragment / 67 pseudogene; 408 needed a recovery step; 88 loci have ≥1 non-canonical junction |
| `triage_v2r.py` (frozen 750–900 aa, rescue ≤2 stops) | PASS 155 / INSPECT 529 / FAIL 40 |
| `fix_5prime.py` (frozen 180 nt window) | 299 arch-ok no-M targets → **129 recovered**, 170 residual |
| **Trusted intact** | **284** (155 PASS + 129 5′-recovered) |
| **Manual worklist** | **435** (`triage/todo.tsv` + `todo.gff` for IGV) |

The skill-vs-verdict discrepancy is milder than Rhinotyphlops': the tests auto-confirm 26% of
Stage-1 'intact' (vs 17% there), and 339 Stage-1 'intact' models lack an M-start.

The 129 fix5 recoveries were recorded `reviewed=Y / final_call=intact` in `curation_log.tsv`,
following the Rhinotyphlops precedent — they clear the same evidence bar as PASS (triage-confirmed
ANF + exactly one 7tm_3, plus M-start, stop-free, inside the length window).

**New finding — the two pinned scripts disagree on the length ceiling.** `triage_v2r.py` uses
750–900 aa for PASS; `fix_5prime.py` accepts 750–**950**. **13 of the 129 recoveries are 901–950 aa**,
i.e. accepted by fix5 but outside the window triage would have needed for a PASS. They are recorded
as intact (fix5's frozen acceptance is the authority for its own output) but carry an explicit tag in
the `notes` column so they stay separable and can be pulled back out. This inconsistency was present
in the Rhinotyphlops run too and went unremarked there; **it is a frozen-parameter question that must
be settled for every species at once, not per-genome**, so nothing was changed here.

**All 170 fix5 residuals fail for the single reason "no clean upstream ATG in window"** — the same
uniform failure mode as Rhinotyphlops' 231. Widening the frozen 180 nt window would likely convert
many, but the frozen-parameter rule forbids per-species tuning.

**Locus architecture** — all 724 candidates sit on placed chromosomes, none on unplaced scaffolds.
Three chromosomes carry real arrays: **NC_135667.1** (413 in 3 clusters: 7.6–14.7 Mb n=245,
21.8–27.3 Mb n=147, 38.7–39.0 Mb n=23), **NC_135656.1** (138; 118.5–124.2 Mb n=126 plus a small
109.5–112.8 Mb group), **NC_135672.1** (86, almost all 0.5–7.2 Mb), plus NC_135670.1 (51 in two
groups), NC_135668.1 (20), NC_135666.1 (8), NC_135664.1 (5) and three singletons. No synteny
anchoring against the PLOD3–NFATC4 block was attempted for this species.

**Known open item — the count will go UP, not down:** **40 loci are flagged chimera (all exactly
2×7TM; median 965 aa, range 616–1268)**, all sitting in INSPECT. These are glued tandems where
miniprot chained adjacent array copies into one model — the same class the Furcifer validation
exposed. Each split yields ~2 real genes, so roughly **40 additional intact genes are hiding in that
bucket**. The split was offered and *not* performed in this run (user scoped the work to the
worklist hand-off).

**Provenance / reproducibility gap:** repo HEAD at time of run is `5919f2d`, but **the four pipeline
scripts are UNTRACKED in git** (`render_loci.py` md5 9cfef865ec8d, `triage_v2r.py` def7a20d08b0,
`fix_5prime.py` f2aa016cb3b9, `curation_status.py` 011cab55dd73; HMMER 3.4, profiles PF00003
a74853075b1a / PF01094 6f4f6ee2ac11). CLAUDE.md requires recording "the commit that produced a
species' final set" — that is currently impossible for any species, because the scripts that produce
the sets have never been committed. Flagged, not fixed (committing was outside this run's scope).

**Alternatives considered:** (a) run the Furcifer cross-validation anyway (rejected by user — script
unchanged since it passed); (b) push through `finalize.py` by auto-resolving the 435 INSPECT loci
myself (rejected — would publish a number not backed by the manual review the pipeline calls for);
(c) split the 40 chimeras in this run (offered, not requested); (d) widen the fix5 window to convert
the 170 residuals (rejected — frozen-parameter rule).

**Reversibility:** easy — all output is new files under `annotation/finals/Podarcis_muralis/`; no
`data/raw/`, seed files, existing finals, or pinned scripts were touched.

**Open follow-up:** the 435-locus worklist; splitting the 40 chimeras; the 750–900 vs 750–950
ceiling inconsistency (decide once, re-run all species); committing the pipeline scripts so a
species' final set can cite a commit; V1R not started for this species.

---

## [2026-09-16] Podarcis muralis V2R — manual curation complete + finalize; 466 intact, QC passed

**Decision:** After manual IGV review of the worklist (564/564 rows reviewed, todo empty), ran
`finalize.py` (sheet = `curation_log.tsv`, `--igv manually_curated_podarcis_translation.fasta`) to
produce the final set. Built the missing `v2r_intact_trusted.faa` (= `v2r_intact_clean.faa` +
`v2r_5prime_fixed.faa`, 155+129=284) which the Stage-1 run had not written.

**Result:** **466 intact** (467 deduped-by-candidate, 1 excluded: `cand_525` internal-stop; 200 from
manual IGV + 266 auto skill/trusted; 5 no-M kept as flags). Pseudogene 57 / fragment 176 (from
`curation_log` final_call). `annotation/finals/Podarcis_muralis/Podarcis_muralis_v2r_final.faa`.

**QC (same battery as Eublepharis/Rhinotyphlops) — passed:**
- *Redundancy:* 1 exact + 6 near-identical of 466. Assembly is **hap1** (`rPodMur119.hap1.1`), so no
  diploid double-counting.
- *Locus distribution:* 460/466 on 5 chromosomes (302 in one array on `NC_135667.1`); only 2 on tiny
  scaffolds → not fragmentation-inflated.
- *Class-C contamination screen:* no aligner available in-session, so used an **alignment-free 6-mer
  proximity to the V2R reference seeds** (`qbal_all_seqs.fasta` + `all_v2r_serpentes.fasta`) as a
  proxy — a true V2R shares many 6-mers with known V2Rs, a mGluR/CaSR/T1R/GABA-B would not. Median
  V2R-similarity 0.98; **only `cand_1` (0.33) is a clear outlier** and is a likely non-V2R class-C
  GPCR. It is currently IN the final set — flagged for removal pending a proper check (466→465 if
  removed).

**Interpretation note (not a claim, for framing):** 466 ≈ Thamnophis manual 432. Podarcis is *visual
but an active tongue-flicking forager* — so the discriminating axis is **foraging mode / vomeronasal
reliance, not vision loss**: visual *ambush* iguanians stay small (Anolis 49, Furcifer 37), the
visual *active-forager* lacertid is large.

**Alternatives considered:** remove `cand_1` automatically (rejected — needs a real class-C
discriminator, hmmsearch/tree, not the k-mer proxy); split the 40 chimeras flagged in the 09-01 entry
(not done this run — would raise the count further); treat 466 as directly comparable to the
pure-manual Thamnophis 432 (rejected — method non-uniformity, see open follow-up).

**Reference:** CLAUDE.md "V2R annotation — reproducibility"; prior Podarcis Stage-1 entry (2026-09-01).

**Reversibility:** easy — additive final files; `data/raw/`, seeds, and pinned scripts untouched.

**Open follow-up (method-level, applies to all species):**
1. **Thamnophis pipeline calibration** — run the full pipeline on Thamnophis and compare to the
   pure-manual 432; until then pipeline counts (320/466/572) and the manual 432 are not strictly
   comparable. Highest-value open item.
2. **Proper class-C screen across all species** — hmmsearch vs class-C HMMs or a V2R tree with
   mGluR/CaSR/T1R/GABA-B outgroups, to confirm the k-mer proxy's "minimal contamination" verdict and
   remove any contaminants (e.g. Podarcis `cand_1`).
3. Chimera splitting (Podarcis 40, Rhinotyphlops 24) still pending — will raise counts.
4. The 750–900 vs 750–950 ceiling inconsistency; committing the pipeline scripts (still untracked).

**Running final tally (`results/v2r_final_counts.tsv`):** Eublepharis 320, Podarcis 466, Anolis 49,
Furcifer 37, Rhinotyphlops 572, Thamnophis 432 (manual). Next: *Rhineura floridana* (amphisbaenian,
fossorial — independent-lineage test of the fossorial/chemo-reliance expansion).

---

## [2026-09-16] Rhineura floridana V2R — standard pipeline to the worklist hand-off; 239 trusted intact, 317 to inspect

**Decision:** Curate V2R for the amphisbaenian *R. floridana* through the frozen pipeline exactly as
replayed for *Rhinotyphlops lalandei* (2026-08-31) and *Podarcis muralis* (2026-09-01):
`render_loci.py` → `triage_v2r.py` → `fix_5prime.py --validate` → `fix_5prime.py` →
`curation_status.py`. Stopped at the manual worklist; **`finalize.py` was deliberately not run**
(same reason as both prior entries — the worklist is the hand-off, the final set comes after manual
review). No new code was written and no parameter was tuned.

**Context:** `annotation/finals/Rhineura_floridana/` did not exist — Stage 1 had never been run.
`annotation/candidates/Rhineura_floridana/` held complete Stage-2 output (571 candidates). All 571
exact-matched `(scaffold,start,end,strand)` into `mrna.bed` → **571 distinct windows, 0 unmatched,
0 duplicate windows**, so the `rep_model` join bug (2026-07-18 entry) does not arise here; 63 windows
carry >1 model at identical coordinates and resolve to the highest-scoring one. Locus tag `Rhiflo`
(script default; distinct from Rhinotyphlops' `Rhilal`).

**Furcifer cross-validation deliberately skipped** (user's call, agreed — same reasoning as Podarcis):
the four pipeline scripts are **md5-identical** to the versions recorded in the 2026-09-01 entry
(`render_loci.py` 9cfef865ec8d, `triage_v2r.py` def7a20d08b0, `fix_5prime.py` f2aa016cb3b9,
`curation_status.py` 011cab55dd73), as are the profiles (PF00003 a74853075b1a, PF01094 6f4f6ee2ac11)
and HMMER 3.4. `render_loci.py` is species-agnostic and unchanged since it returned 0 LOST against
the 40 hand-curated Furcifer proteins, so re-running it would have re-confirmed nothing. The
*species-specific* frame validation was still run.

**Frame validation on this genome (`fix_5prime.py --validate`, extended to all 98 PASS rows rather
than the default 40): 0 frame errors.** The raw pass rate looks alarming — only 34/98 exact, a 65%
mismatch rate against Podarcis' 21% — but every one of the 64 mismatches falls in a benign class
already characterised in the two prior entries, and the elevated rate is fully explained by this
genome's unusually high 3′-recovery rate (395/571 loci needed a recovery step, 69%):

| Class | n | Explanation |
|---|---|---|
| exact | 34 | — |
| PREFIX | 62 | plain-GFF reconstruction is a *strict prefix* of the stored protein; **all 62 carry `ext3=yes, recuts=0`**, i.e. this is the 3′ stop-recovery step. Same class as Furcifer's and Podarcis' 32. |
| RECON_HAS_STOP | 2 | `recuts=1` — boundary-recut loci whose corrected exon set legitimately differs from the raw GFF, the raw frame still carrying stops. Same class as Rhinotyphlops' 4 and Podarcis' 1. |

**Zero loci showed N-terminal divergence**, which is the only class that would indicate a real frame
error. Because a recut never moves exon 1's 5′ boundary, the upstream window and frame used by
`fix_5prime.py` remain correct. (As for Podarcis, the full sweep used an in-memory copy of the
script's own validate loop — the repo script prints only the first 5 mismatches and defaults to 40
rows, and **was not modified**.)

**Result (571 loci):**

| Step | Outcome |
|---|---|
| Stage-1 render (frozen `minlen 350 / ext3 300 / window 50`) | 441 intact / 43 fragment / 87 pseudogene; 0 loci without a model; 395 needed a recovery step; 77 loci have ≥1 non-canonical junction |
| `triage_v2r.py` (frozen 750–900 aa, rescue ≤2 stops) | PASS 98 / INSPECT 423 / FAIL 50 |
| `fix_5prime.py` (frozen 180 nt window) | 266 arch-ok no-M targets → **141 recovered**, 125 residual |
| **Trusted intact** | **239** (98 PASS + 141 5′-recovered) |
| **Manual worklist** | **317** (282 INSPECT + 20 PASS + 15 FAIL spot-checks) |

The skill-vs-verdict discrepancy sits between the two prior genomes: the tests auto-confirm 22% of
Stage-1 'intact' (Rhinotyphlops 17%, Podarcis 26%), and 296 Stage-1 'intact' models lack an M-start.

The 141 fix5 recoveries were recorded `reviewed=Y / final_call=intact` in `curation_log.tsv`,
following the Rhinotyphlops and Podarcis precedent — they clear the same evidence bar as PASS
(triage-confirmed ANF + exactly one 7tm_3, plus M-start, stop-free, inside the length window).

**`v2r_intact_trusted.faa` was built in this run** (= `v2r_intact_clean.faa` 98 + `v2r_5prime_fixed.faa`
141 = 239, 0 duplicate ids). Stage 1 does not write it; the Podarcis run had to reconstruct it later
at finalize time, so it is written up-front here.

**The 750–900 vs 750–950 ceiling inconsistency recurs, third genome running.** `triage_v2r.py` uses
750–900 for PASS, `fix_5prime.py` accepts 750–950; **8 of the 141 recoveries are 901–945 aa**, i.e.
accepted by fix5 but outside the window triage would have needed for a PASS. Recorded as intact
(fix5's frozen acceptance is the authority for its own output) but carrying an explicit
`ceiling_901_950` tag in the `notes` column so they stay separable and can be pulled back out.
Nothing was changed — this is a frozen-parameter question that must be settled for every species at
once (Podarcis 13, Rhineura 8, Rhinotyphlops unquantified).

**All 125 fix5 residuals fail for the single reason "no clean upstream ATG in window"** — the same
uniform failure mode as Rhinotyphlops' 231 and Podarcis' 170. Widening the frozen 180 nt window would
likely convert many, but the frozen-parameter rule forbids per-species tuning. Note the worklist's
no-M tier is 180, not 125: the other 55 are no-M loci that never became fix5 targets because they
failed its architecture gate (exactly one 7TM + ≥1 ANF).

**Locus architecture — the most concentrated of any genome run so far.** 562 of 571 candidates sit
on just **two chromosomes**: **NC_084490.1** (373, in 3 clusters: 6.5–15.4 Mb n=200, 24.1–33.5 Mb
n=158, 35.9–38.4 Mb n=15) and **NC_084482.1** (183; 216.7–229.0 Mb n=155 plus two small groups at
194.5–194.9 and 207.3–208.0 Mb). The remainder: NC_084497.1 (4), NC_084481.1 (1), NC_084494.1 (1)
and 9 on two unplaced NW_ scaffolds. Only 3 of the 239 trusted proteins come from non-placed
scaffolds, so the repertoire is **not** fragmentation-inflated. No synteny anchoring against the
PLOD3–NFATC4 block was attempted for this species.

**Known open item — the count will go UP, not down:** **25 loci are flagged chimera** (24 with
2×7TM, 1 with 3×; median 986 aa, range 611–1177), all sitting in INSPECT. These are glued tandems
where miniprot chained adjacent array copies into one model — the same class the Furcifer validation
exposed, and unsurprising given how tightly arrayed this genome is. Each split yields ~2 real genes,
so roughly **25 additional intact genes are hiding in that bucket**. Not performed in this run
(scoped to the worklist hand-off, per the two prior entries).

**Preliminary ecological read — flagged as provisional, NOT a result.** The candidate pool itself
(571) is markedly smaller than the two other fossorial/chemo-reliant genomes run through this
pipeline (Rhinotyphlops 873 → 572 final; Podarcis 724 → 466 final), and the trusted floor is 239
against 317 still to review. **No comparative claim should be made until the worklist is worked**,
because the pipeline's trusted floor has historically landed at roughly half the final count
(Podarcis 284 → 466). The honest statement today is only that Rhineura's *candidate* pool is ~35%
smaller than Rhinotyphlops'. If that survives curation it is the interesting outcome — the
fossorial-expansion expectation that motivated including this species would predict the opposite,
and the amphisbaenian is the independent-lineage test of exactly that expectation.

**Provenance / reproducibility gap (unchanged, still not fixable):** repo HEAD is `5919f2d`, but
**the four pipeline scripts remain UNTRACKED in git** (md5s above). CLAUDE.md requires recording "the
commit that produced a species' final set" — still impossible for any species, for the third run
running. Flagged, not fixed (committing was outside this run's scope).

**Alternatives considered:** (a) run the Furcifer cross-validation anyway (rejected by user — scripts
md5-identical to the run where it passed); (b) push through `finalize.py` by auto-resolving the 317
INSPECT loci (rejected — would publish a number not backed by the manual review the pipeline calls
for, and `results/v2r_final_counts.tsv` accordingly keeps Rhineura at `pending`); (c) split the 25
chimeras in this run (not requested); (d) widen the fix5 window to convert the 125 residuals
(rejected — frozen-parameter rule); (e) treat the 65% validate mismatch rate as a blocker (rejected
after classifying all 64 — 0 frame errors, all benign).

**Reference:** CLAUDE.md "V2R annotation — reproducibility"; `docs/gene_curation_output_contract.md`;
prior Stage-1 entries (2026-08-31 Rhinotyphlops, 2026-09-01 Podarcis).

**Reversibility:** easy — all output is new files under `annotation/finals/Rhineura_floridana/`; no
`data/raw/`, seed files, existing finals, or pinned scripts were touched.

**Open follow-up:** the 317-locus worklist (`triage/todo.tsv` + `todo.gff` for IGV); splitting the 25
chimeras; the 750–900 vs 750–950 ceiling inconsistency (decide once, re-run all species); committing
the pipeline scripts; the class-C contamination screen owed across all species; Thamnophis pipeline
calibration (still the highest-value open item); V1R not started for this species.

---

## 2026-09-17 — Rhineura floridana V2R finalize (Stage 2) + finalize.py correctness fixes

**Decision:** Rhineura floridana V2R intact repertoire finalized at **418** (pseudogene 40, fragment
78; curation_log 458/458 reviewed). Written to
`annotation/finals/Rhineura_floridana/triage/Rhineura_floridana_v2r_final.faa` (418 records, headers
carry cand + coords + source). Provenance: 196 IGV/manual + 222 auto (trusted/skill), 3 no-Mstart
flags kept (non-fatal). Running counts table updated (was `pending`).

**QC (same battery as prior species):** 201 clean / 4 internal-stop pseudo in the manual file;
0 duplicate candidates after suffix-aware keying; all M-start; length 739–933 (median 857); 0 exact
duplicate sequences; 3 scaffolds, chromosome-concentrated (148 + 51 on two chromosomes) → no
fragmentation inflation. Class-C 6-mer proxy screen: median V2R-similarity 0.66, only 2 below 0.50
(cand_362 0.46, cand_545 0.47) — in line with other species; flagged for the eventual real class-C
tree screen, not excluded.

**Two finalize.py bugs found and fixed (correctness, NOT threshold tuning):**
1. *Chimera-suffix collision.* Rhineura's chimera splits are named `cand_00207_2` / `protein207_2`.
   The old `ncand()` regex `cand_0*(\d+)` dropped the `_2`, so both halves mapped to one candidate and
   deduped to a single gene (5 chimera second-copies at risk: cand_207/310/398/415/430_2). Fixed:
   `ncand()` now preserves a trailing `_N` chimera suffix, and coord lookup strips it so the `_N` copy
   inherits the parent-locus coordinates.
2. *Auto-PASS overriding human demotion.* The "add trusted PASS/5'-fix loci not already present" step
   re-added trusted-set loci even when the reviewer had explicitly called them fragment/pseudogene/
   artifact. For Rhineura this resurrected cand_266 and cand_570 (both manually called fragment),
   giving 420 instead of the reviewer's 418. Fixed: finalize now builds a `demoted` set from the sheet
   and never re-adds a human-demoted locus. Human review overrides the auto label.
   Both fixes applied to `workflow/scripts/finalize.py` and the working copy; md5 recorded on commit.

**Retroactive impact (read-only diagnostic, no re-finalize performed):** bug #2 also inflated the
three previously finalized pipeline species by small amounts — Eublepharis 320→317 (cand_202, 224,
226), Podarcis 466→465 (cand_68), Rhinotyphlops 572→571 (cand_859). Bug #1 does not affect them
(no `_N` chimera naming). These corrections do not change any biological conclusion but should be
locked by re-running `finalize.py` on those three; deferred pending user go-ahead (CLAUDE.md: no
re-doing analyses without instruction).

**Interpretation (user's framing, recorded not endorsed):** 418 for a fossorial amphisbaenian
supports active-foraging / tongue-flick rate as the primary expansion driver and argues against
fossoriality / vision loss as an independent driver of *further* expansion (Rhineura ≪ the ~570 of
the blind snake Rhinotyphlops, and the snake magnitude is lineage-amplified). Still descriptive; no
statistical test yet.

**Reversibility:** easy — new files only; no data/raw, seeds, or existing finals of other species
touched. The three retroactive corrections are not yet applied.

**Open follow-up (carried forward):** re-finalize Eublepharis/Podarcis/Rhinotyphlops with fixed
script; commit the (still untracked) pipeline scripts + record producing commit per species;
Thamnophis pipeline calibration (highest-value); real class-C tree screen across all species;
750–900 vs 750–950 ceiling; split remaining chimeras in earlier species; V1R not started.

---

## [2026-09-18] Crotalus adamanteus V2R — standard pipeline to the worklist hand-off; 268 trusted intact, 502 to inspect

**Decision:** Curate V2R for the pit-viper *C. adamanteus* through the frozen pipeline exactly as
replayed for *Rhinotyphlops lalandei* (2026-08-31), *Podarcis muralis* (2026-09-01) and *Rhineura
floridana* (2026-09-16): `render_loci.py` → `triage_v2r.py` → `fix_5prime.py --validate` →
`fix_5prime.py` → `curation_status.py`. Stopped at the manual worklist; **`finalize.py` was
deliberately not run** (same reason as all three prior entries — the worklist is the hand-off, the
final set comes after manual review). No new code was written and no parameter was tuned.

**Context:** `annotation/finals/Crotalus_adamanteus/` did not exist — Stage 1 had never been run.
`annotation/candidates/Crotalus_adamanteus/` held complete Stage-2 output (**902 candidates — the
largest pool of any genome run through this pipeline**, vs Rhinotyphlops 873, Podarcis 724, Rhineura
571). All 902 exact-matched `(scaffold,start,end,strand)` into `mrna.bed` → **902 distinct windows,
0 unmatched, 0 duplicate windows**, so the `rep_model` join bug (2026-07-18 entry) does not arise;
87 windows carry >1 model at identical coordinates and resolve to the highest-scoring one. Locus tag
`Croada`. Genome `data/raw/Crotalus_adamanteus/genome.fa` = *C. adamanteus* isolate DRR0105,
chromosome-scale (`CM077918.1` = chromosome 1). **All 902 candidates sit on placed chromosomes; the
assembly contributes no unplaced scaffolds to this family at all** — the first genome in the panel
for which that is true.

**Furcifer cross-validation deliberately skipped** (user's call, same reasoning as Podarcis and
Rhineura): the four pipeline scripts are **md5-identical** to the versions recorded in the 2026-09-01
and 2026-09-16 entries (`render_loci.py` 9cfef865ec8d, `triage_v2r.py` def7a20d08b0, `fix_5prime.py`
f2aa016cb3b9, `curation_status.py` 011cab55dd73), as are the profiles (PF00003 a74853075b1a,
PF01094 6f4f6ee2ac11, PF07562 921e8b3492ba) and HMMER 3.4. `render_loci.py` is species-agnostic and
unchanged since it returned 0 LOST against the 40 hand-curated Furcifer proteins. The
*species-specific* frame validation was still run.

**Frame validation on this genome (`fix_5prime.py --validate`, extended to all 161 PASS rows rather
than the default 40): 0 frame errors.** 79/161 exact; every one of the 82 mismatches falls in a
benign class already characterised in the three prior entries:

| Class | n | Explanation |
|---|---|---|
| exact | 79 | — |
| PREFIX | 67 | plain-GFF reconstruction is a *strict prefix* of the stored protein; **all 67 carry `ext3=yes, recuts=0`**, i.e. the 3′ stop-recovery step. Same class as Furcifer's, Podarcis' 32, Rhineura's 62. |
| RECON_HAS_STOP | 15 | all `recuts≥1` — boundary-recut loci whose corrected exon set legitimately differs from the raw GFF, the raw frame still carrying stops. Same class as Rhinotyphlops' 4, Podarcis' 1, Rhineura's 2. |

**Zero loci showed N-terminal divergence**, the only class that would indicate a real frame error.
Because a recut never moves exon 1's 5′ boundary, the upstream window and frame used by
`fix_5prime.py` remain correct. The RECON_HAS_STOP class is 15 here against ≤4 in every prior
genome; that tracks this genome's high recut load (216 of 902 loci recut, 147 with ≥1 non-canonical
junction), not a new failure mode. (As before, the full sweep used an in-memory copy of the script's
own validate loop — the repo script prints only the first 5 mismatches, defaults to 40 rows, and
**was not modified**.)

**Result (902 loci):**

| Step | Outcome |
|---|---|
| Stage-1 render (frozen `minlen 350 / ext3 300 / window 50`) | 543 intact / 81 fragment / 278 pseudogene; 0 loci without a model; 431 needed a recovery step; 216 recut; 147 loci have ≥1 non-canonical junction |
| `triage_v2r.py` (frozen 750–900 aa, rescue ≤2 stops) | PASS 161 / INSPECT 574 / FAIL 167 |
| `fix_5prime.py` (frozen 180 nt window) | 254 arch-ok no-M targets → **107 recovered**, 147 residual |
| **Trusted intact** | **268** (161 PASS + 107 5′-recovered) |
| **Manual worklist** | **502** (467 INSPECT + 20 PASS + 15 FAIL spot-checks) — `triage/todo.tsv` + `todo.gff` for IGV |

The skill-vs-verdict discrepancy is the mildest of the four pipeline genomes: the tests auto-confirm
**29%** of Stage-1 'intact' (Rhinotyphlops 17%, Rhineura 22%, Podarcis 26%), and 294 Stage-1 'intact'
models lack an M-start.

The 107 fix5 recoveries were recorded `reviewed=Y / final_call=intact` in `curation_log.tsv`,
following the Rhinotyphlops / Podarcis / Rhineura precedent — they clear the same evidence bar as
PASS (triage-confirmed ANF + exactly one 7tm_3, plus M-start, stop-free, inside the length window).

**`v2r_intact_trusted.faa` was built in this run** (= `v2r_intact_clean.faa` 161 +
`v2r_5prime_fixed.faa` 107 = 268, 0 duplicate ids), up-front as for Rhineura rather than
reconstructed later at finalize time as Podarcis needed.

**The 750–900 vs 750–950 ceiling inconsistency recurs, fourth genome running.** `triage_v2r.py` uses
750–900 for PASS, `fix_5prime.py` accepts 750–950; **11 of the 107 recoveries are 901–950 aa**,
accepted by fix5 but outside the window triage would have needed for a PASS. Recorded as intact
(fix5's frozen acceptance is the authority for its own output) but carrying an explicit
`ceiling_901_950` tag in the `notes` column so they stay separable. Nothing was changed — this is a
frozen-parameter question that must be settled for every species at once (Podarcis 13, Rhineura 8,
Crotalus 11, Rhinotyphlops unquantified).

**All 147 fix5 residuals fail for the single reason "no clean upstream ATG in window"** — the same
uniform failure mode as Rhinotyphlops' 231, Podarcis' 170 and Rhineura's 125. Widening the frozen
180 nt window would likely convert many, but the frozen-parameter rule forbids per-species tuning.

**NEW FINDING — the pseudogene fraction is 2–3× any prior genome, and it is not obviously an
artifact.** Stage-1 calls 278/902 (**31%**) pseudogene, against Podarcis 9%, Rhineura 15%,
Rhinotyphlops 16%. Breakdown of the 278: internal-stop counts run 1 (n=97), 2 (n=43), 3 (n=32),
4 (n=28), 5 (n=22), 6+ (n=44, up to 12); only 25 are frame-shifted and only 38 carry a non-canonical
junction, so the bulk are ordinary in-frame nonsense lesions rather than render failures. **140 of
the 278 carry just 1–2 stops**, and triage's rescue tier puts **114 of them back into INSPECT as
potential missed intacts** — so this number will move down once the worklist is worked, but the
1-stop mode (n=97) is exactly the signature of recent, ongoing pseudogenisation rather than a
systematic mis-call. Flagged as the single most interesting thing in this genome and the first item
to check during manual review.

**Locus architecture — two arrays, no unplaced scaffolds.** 786 of 902 candidates sit on just two
chromosomes: **CM077936.1** (472; 128.9–140.1 Mb n=402 plus 113.4–120.3 Mb n=70) and **CM077919.1**
(314; 0.1–12.1 Mb n=267, 19.5–24.1 Mb n=39, 14.9–15.2 Mb n=8). The remainder: CM077918.1 (58,
0.8–3.3 Mb), CM077932.1 (27), CM077935.1 (18), CM077931.1 (12), CM077922.1 (1). **Zero candidates on
unplaced scaffolds**, and all 268 trusted proteins come from placed chromosomes, so the repertoire
is categorically not fragmentation-inflated. No synteny anchoring against the PLOD3–NFATC4 block was
attempted for this species.

**Known open item — the count will go UP, not down:** **13 loci are flagged chimera** (all exactly
2×7TM; median 713 aa, range 493–1299), all sitting in INSPECT. Notably *fewer* than prior genomes
(Podarcis 40, Rhinotyphlops 24, Rhineura 25) despite the larger candidate pool. Each split yields
~2 real genes, so roughly **13 additional intact genes are hiding in that bucket**. Not performed in
this run (scoped to the worklist hand-off, per the three prior entries).

**Preliminary ecological read — flagged as provisional, NOT a result.** The `species_table.md`
rationale for including this species is the *sensory-redundancy* hypothesis (heat-sensing pit organ +
chemoreception → predicted reduced vomeronasal repertoire). **The Stage-1 data do not support a
reduced repertoire and may support the opposite**: the candidate pool (902) is the largest in the
panel, larger than the blind snake Rhinotyphlops (873 → 572 final). What *is* elevated is the
pseudogene fraction (31%). If both survive curation, the honest description is "large array,
unusually high pseudogenisation" — i.e. redundancy showing up as *decay within a large repertoire*
rather than as a small repertoire. **No comparative claim should be made until the 502-locus worklist
is worked**, because the trusted floor has historically landed at roughly half the final count
(Podarcis 284 → 466, Rhineura 239 → 418). On that ratio Crotalus would land somewhere near
450–520, but that is an extrapolation, not a result, and `results/v2r_final_counts.tsv` accordingly
keeps Crotalus at `pending`.

**Metadata gap (not fixed here):** `data/metadata/species.tsv` and CLAUDE.md both carry the Crotalus
accession as `TBD`, yet a chromosome-scale assembly is present and was used. The assembly identifies
itself only as "*Crotalus adamanteus* isolate DRR0105"; the GCA/GCF number was not resolvable
offline, so nothing was invented and the field was left `TBD`. Should be filled in from NCBI before
the final species table ships.

**Provenance / reproducibility gap (unchanged, still not fixable):** repo HEAD is `5919f2d`, but
**the pipeline scripts remain UNTRACKED in git** (md5s above; `finalize.py` is now 19422dd99060,
i.e. carrying the two 2026-09-17 correctness fixes). CLAUDE.md requires recording "the commit that
produced a species' final set" — still impossible for any species, for the fourth run running.
Flagged, not fixed (committing was outside this run's scope).

**Alternatives considered:** (a) run the Furcifer cross-validation anyway (rejected by user — scripts
md5-identical to the run where it passed); (b) push through `finalize.py` by auto-resolving the 502
INSPECT loci (rejected — would publish a number not backed by the manual review the pipeline calls
for, and there is no manual IGV extraction for this species yet); (c) split the 13 chimeras in this
run (not requested); (d) widen the fix5 window to convert the 147 residuals (rejected —
frozen-parameter rule); (e) treat the 31% pseudogene rate as a render failure and retune
(rejected — the lesion-count distribution and the low frameshift/non-canonical share argue it is
largely real; it goes to manual review, not to a parameter change).

**Reference:** CLAUDE.md "V2R annotation — reproducibility"; `docs/gene_curation_output_contract.md`;
prior Stage-1 entries (2026-08-31 Rhinotyphlops, 2026-09-01 Podarcis, 2026-09-16 Rhineura).

**Reversibility:** easy — all output is new files under `annotation/finals/Crotalus_adamanteus/`; no
`data/raw/`, seed files, existing finals of other species, or pinned scripts were touched.

**Open follow-up:** the 502-locus worklist (`triage/todo.tsv` + `todo.gff` for IGV); the 31%
pseudogene fraction (first thing to check in manual review; 114 already rescueable); splitting the 13
chimeras; the 750–900 vs 750–950 ceiling inconsistency (decide once, re-run all species); committing
the pipeline scripts; re-finalizing Eublepharis/Podarcis/Rhinotyphlops with the fixed `finalize.py`
(still deferred); the real class-C tree screen owed across all species; Thamnophis pipeline
calibration (still the highest-value open item); resolving the Crotalus accession; V1R not started
for this species.

---

## 2026-09-24 — Crotalus adamanteus V2R finalize (Stage 2)

**Decision:** Crotalus adamanteus V2R intact repertoire finalized at **468** (curation_log calls:
pseudogene 110, fragment 171; 609 loci reviewed, todo empty). Written to
`annotation/finals/Crotalus_adamanteus/triage/Crotalus_adamanteus_v2r_final.faa` (468 records).
Provenance: 219 IGV/manual + 249 auto trusted/skill. Run with the fixed finalize.py (demotion-override
+ chimera-suffix handling; md5 19422dd9…). Running counts table updated (was `pending`).

**QC:** 219 clean / 1 internal-stop in the manual file; 0 duplicate candidates; all M-start; length
706–956 (median 864); 6 scaffolds, chromosome-concentrated (117+75+21 on three chromosomes) → no
fragmentation inflation. Class-C 6-mer proxy: median 0.71, only 1 below 0.50 (cand_434) — normal.

**Two edge cases resolved:**
- *2 exact-duplicate protein sequences* = genuine recent tandem paralogs, kept: cand_389/394 (same
  chromosome CM077932.1, ~820 kb apart) and cand_608/636 (CM077936.1, ~636 kb apart). Distinct coords
  rule out same-locus double-counting; flagged only as a possible (unlikely) collapsed-assembly
  artifact.
- *cand_52 excluded* (finalize QC internal-stop): reviewer called it intact with note "moved
  candidate", but the extracted translation has 10 internal stops (frame/strand error after the move,
  or a true pseudogene). Dropped from the intact set → 469 unique keys, 468 written. Owed back to the
  reviewer: re-extract if the model is fixable, else recode as pseudogene.

**Interpretation (recorded, refined from user's read):** 468 for a viper places an *ambush* predator
near the top of the sampled repertoires (≈ Podarcis 465, > Rhineura 418, approaching the colubroid
active foragers). The user reads this as the original hypothesis not holding. Refinement: a high count
in Crotalus does **not** sink the chemosensory-ecology hypothesis; it sinks *foraging mode
(active vs ambush) as a proxy for it*. Pit vipers are ambush hunters but strike-release-and-relocate
chemosensory trailers with high vomeronasal reliance, so foraging mode and VNO reliance decouple here.
Crotalus is the predicted decoupling case (flagged in the 2026-09-18 taxon-sampling discussion). The
defensible axis going forward is tongue-flick rate / VNO reliance, not the ambush–active dichotomy —
and this data point argues for coding species on that axis rather than on foraging mode.

**Reversibility:** easy — new files only; no data/raw, seeds, or other finals touched.

**Open follow-up (carried):** re-finalize Eublepharis/Podarcis/Rhinotyphlops with the fixed script
(still owed); resolve cand_52; commit still-untracked pipeline scripts + record producing commit per
species; Thamnophis pipeline calibration; real class-C tree screen; 750–900 vs 750–950 ceiling.

---

## [2026-09-24] Liasis olivaceus V2R — standard pipeline to the worklist hand-off; 200 trusted intact, 385 to inspect

**Decision:** Curate V2R for the olive python *L. olivaceus* through the frozen pipeline exactly as
replayed for *Rhinotyphlops lalandei* (2026-08-31), *Podarcis muralis* (2026-09-01), *Rhineura
floridana* (2026-09-16) and *Crotalus adamanteus* (2026-09-18): `render_loci.py` → `triage_v2r.py` →
`fix_5prime.py --validate` → `fix_5prime.py` → `curation_status.py`. Stopped at the manual worklist;
**`finalize.py` was deliberately not run** (same reason as all four prior entries — the worklist is
the hand-off, the final set comes after manual review, and there is no IGV extraction for this
species yet). No new code was written and no parameter was tuned.

**Scope caveat (flagged, not resolved):** CLAUDE.md's species table still carries Liasis olivaceus as
"pending decision to include". This run was explicitly requested, so it was performed; the inclusion
decision itself is untouched and the species stays `pending` in `results/v2r_final_counts.tsv`.

**Context:** `annotation/finals/Liasis_olivaceus/` did not exist — Stage 1 had never been run.
`annotation/candidates/Liasis_olivaceus/` held complete Stage-2 output (**581 candidates**, the
smallest snake pool in the panel vs Crotalus 902, Rhinotyphlops 873, Thamnophis-era sets). All 581
exact-matched `(scaffold,start,end,strand)` into `mrna.bed` → **581 rendered, 0 without a model**, so
the `rep_model` join bug (2026-07-18 entry) does not arise. Locus tag `Liaoli`. Genome
`data/raw/Liasis_olivaceus/genome.fna`, chromosome-scale (NC_ accessions). 575 candidates placed,
6 unplaced (`NW_026559739.1` ×2, `NW_026559752.1` ×4).

**Furcifer cross-validation deliberately skipped**, on the same basis as the three prior entries: the
four pipeline scripts are **md5-identical** to the versions recorded in the 2026-09-01, 2026-09-16 and
2026-09-18 entries (`render_loci.py` 9cfef865ec8d, `triage_v2r.py` def7a20d08b0, `fix_5prime.py`
f2aa016cb3b9, `curation_status.py` 011cab55dd73), as are the profiles (PF00003 a74853075b1a,
PF01094 6f4f6ee2ac11, PF07562 921e8b3492ba) and HMMER 3.4. The *species-specific* frame validation
was still run.

**Frame validation on this genome (`fix_5prime.py --validate`, extended to all 120 PASS rows rather
than the default 40): 0 frame errors.** 84/120 exact; both mismatch classes are benign and already
characterised:

| Class | n | Explanation |
|---|---|---|
| exact | 84 | — |
| PREFIX | 35 | plain-GFF reconstruction is a *strict prefix* of the stored protein; **all 35 carry `ext3=yes, recuts=0`**, i.e. the 3′ stop-recovery step. Same class as Crotalus' 67, Rhineura's 62, Podarcis' 32. |
| RECON_HAS_STOP | 1 | `recuts=1` — a boundary-recut locus whose corrected exon set legitimately differs from the raw GFF. Same class as Crotalus' 15, Rhinotyphlops' 4. |

**Zero loci showed N-terminal divergence**, the only class that would indicate a real frame error.
Because a recut never moves exon 1's 5′ boundary, the upstream window and frame used by
`fix_5prime.py` remain correct. (As before, the full sweep used a scratchpad copy of the script's own
validate loop — the repo script prints only the first 5 mismatches and defaults to 40 rows, and
**was not modified**.)

**Result (581 loci):**

| Step | Outcome |
|---|---|
| Stage-1 render (frozen `minlen 350 / ext3 300 / window 50`) | 448 intact / 65 fragment / 68 pseudogene; 0 loci without a model; 327 needed a recovery step; 50 recut; 61 loci have ≥1 non-canonical junction |
| `triage_v2r.py` (frozen 750–900 aa, rescue ≤2 stops) | PASS 120 / INSPECT 430 / FAIL 31 |
| `fix_5prime.py` (frozen 180 nt window) | 208 arch-ok no-M targets → **80 recovered**, 128 residual |
| **Trusted intact** | **200** (120 PASS + 80 5′-recovered) |
| **Manual worklist** | **385** (350 unreviewed INSPECT + 20 PASS + 15 FAIL spot-checks) — `triage/todo.tsv` + `todo.gff` for IGV |

Skill-vs-verdict discrepancy sits in the usual band: the tests auto-confirm **27%** of Stage-1
'intact' (Crotalus 29%, Podarcis 26%, Rhineura 22%, Rhinotyphlops 17%), and 246 Stage-1 'intact'
models lack an M-start.

The 80 fix5 recoveries were recorded `reviewed=Y / final_call=intact` in `curation_log.tsv`,
following the four-genome precedent — they clear the same evidence bar as PASS (triage-confirmed
ANF + exactly one 7tm_3, plus M-start, stop-free, inside the length window).

**`v2r_intact_trusted.faa` was built in this run** (= `v2r_intact_clean.faa` 120 +
`v2r_5prime_fixed.faa` 80 = 200, 0 duplicate ids; lengths 752–944 aa, median 861).

**The 750–900 vs 750–950 ceiling inconsistency recurs, fifth genome running.** `triage_v2r.py` uses
750–900 for PASS, `fix_5prime.py` accepts 750–950; **11 of the 80 recoveries are 901–950 aa**,
accepted by fix5 but outside the window triage would have needed for a PASS. Recorded as intact
(fix5's frozen acceptance is the authority for its own output) but carrying an explicit
`ceiling_901_950` tag in the `notes` column so they stay separable. Nothing was changed — this is a
frozen-parameter question that must be settled for every species at once (Podarcis 13, Rhineura 8,
Crotalus 11, Liasis 11, Rhinotyphlops unquantified).

**All 128 fix5 residuals fail for the single reason "no clean upstream ATG in window"** — the same
uniform failure mode as Rhinotyphlops' 231, Podarcis' 170, Rhineura's 125 and Crotalus' 147.
Widening the frozen 180 nt window would likely convert many, but the frozen-parameter rule forbids
per-species tuning.

**Pseudogene fraction is low and unremarkable — the opposite of Crotalus.** Stage 1 calls 68/581
(**12%**) pseudogene, against Crotalus 31%, Rhinotyphlops 16%, Rhineura 15%, Podarcis 9%. Lesion
counts: 1 (n=32), 2 (n=12), 3 (n=5), 4 (n=4), 5 (n=6), 6+ (n=9); only 12 are frame-shifted and only 7
carry a non-canonical junction. **44 of the 68 carry just 1–2 stops**, and triage's rescue tier puts
**38 of them back into INSPECT as potential missed intacts**, so this number will fall further once
the worklist is worked.

**Locus architecture — three arrays, no unplaced contribution to the trusted set.** 572 of 581
candidates sit on three chromosomes: **NC_072801.1** (336; densest at 69–70 Mb n=105 and 55–56 Mb
n=68), **NC_072793.1** (200; 177–179 Mb n=91, 175–176 Mb n=43, 162 Mb n=19) and **NC_072794.1** (36;
18–19 Mb n=32). Singletons on NC_072791.1, NC_072795.1, NC_072802.1. The 6 unplaced-scaffold
candidates all landed in INSPECT, so **all 200 trusted proteins come from placed chromosomes**
(127 + 61 + 12) — the repertoire is categorically not fragmentation-inflated. No synteny anchoring
against the PLOD3–NFATC4 block was attempted for this species.

**Known open item — the count will go UP, not down:** **18 loci are flagged chimera** (≥2×7TM;
median 701 aa, range 610–1154), all sitting in INSPECT. Each split yields ~2 real genes, so roughly
**18 additional intact genes are hiding in that bucket**. Not performed in this run (scoped to the
worklist hand-off, per the four prior entries).

**Preliminary ecological read — flagged as provisional, NOT a result.** *L. olivaceus* is a
nocturnal ambush constrictor, i.e. on the ambush side of the foraging-mode axis that the 2026-09-24
Crotalus entry argued should be replaced by tongue-flick rate / VNO reliance. The candidate pool
(581) is the smallest of any snake run through this pipeline, and the trusted floor (200) is
correspondingly the lowest snake floor so far. **No comparative claim should be made until the
385-locus worklist is worked**, because the trusted floor has historically landed at roughly half the
final count (Podarcis 284 → 466, Rhineura 239 → 418, Crotalus 268 → 468). On that ratio Liasis would
land somewhere near 350–420, which would still be the lowest snake count in the panel — but that is
an extrapolation, not a result, and `results/v2r_final_counts.tsv` accordingly keeps Liasis at
`pending`. Note this is the datum that would *support* the chemosensory-ecology hypothesis on the
VNO-reliance axis (pythons are lower-tongue-flick ambushers than the strike-and-trail vipers), so it
should be held to the same evidentiary bar as Crotalus was, not accepted faster because it fits.

**Provenance / reproducibility gap (unchanged, still not fixable):** repo HEAD is `5919f2d`, but
**the pipeline scripts remain UNTRACKED in git** (md5s above). CLAUDE.md requires recording "the
commit that produced a species' final set" — still impossible for any species, for the fifth run
running. Flagged, not fixed (committing was outside this run's scope).

**Alternatives considered:** (a) run the Furcifer cross-validation anyway (rejected — scripts
md5-identical to the run where it returned 0 LOST; species-specific frame validation was run
instead); (b) push through `finalize.py` by auto-resolving the 430 INSPECT loci (rejected — would
publish a number not backed by the manual review the pipeline calls for); (c) split the 18 chimeras
in this run (not requested, deferred with precedent); (d) widen the fix5 window to convert the 128
residuals (rejected — frozen-parameter rule); (e) resolve the CLAUDE.md "pending decision to include"
status as part of this run (rejected — a sampling decision, not a curation decision).

**Reference:** CLAUDE.md "V2R annotation — reproducibility"; `docs/gene_curation_output_contract.md`;
prior Stage-1 entries (2026-08-31 Rhinotyphlops, 2026-09-01 Podarcis, 2026-09-16 Rhineura,
2026-09-18 Crotalus).

**Reversibility:** easy — all output is new files under `annotation/finals/Liasis_olivaceus/`; no
`data/raw/`, seed files, existing finals of other species, or pinned scripts were touched.

**Open follow-up:** the 385-locus worklist (`triage/todo.tsv` + `todo.gff` for IGV); splitting the 18
chimeras; the 38 rescueable pseudogenes; the 750–900 vs 750–950 ceiling inconsistency (decide once,
re-run all species); resolving the Liasis inclusion decision in CLAUDE.md; committing the pipeline
scripts; re-finalizing Eublepharis/Podarcis/Rhinotyphlops with the fixed `finalize.py` (still
deferred); Crotalus cand_52; the real class-C tree screen owed across all species; Thamnophis
pipeline calibration (still the highest-value open item); V1R not started for this species.

---

## 2026-09-26 — Liasis olivaceus finalize ABORTED: wrong genome (Eublepharis) in data/raw

**Decision:** Did NOT QC/finalize Liasis olivaceus. The entire Liasis_olivaceus run was built on the
**Eublepharis macularius** genome by mistake. Count stays `pending` in results/v2r_final_counts.tsv.

**Evidence (unambiguous):**
- `data/raw/Liasis_olivaceus/genome.fna` headers read "Eublepharis macularius isolate TG4126 …
  MPM_Emac_v1.0"; `genomic.gff` = assembly GCF_028583425.1, taxid 481883 (Eublepharis macularius).
- `annotation/candidates/Liasis_olivaceus/genes.bed` is byte-identical to the Eublepharis one
  (581/581 candidate lines shared, same scaffolds NC_0727xx.1).
- All 194 manual-curation sequences carry Eublepharis descriptions.
Root cause: wrong FASTA placed in data/raw/Liasis_olivaceus/. All downstream (candidates, triage,
5'-fix, manual curation) inherited it.

**Consequence:** the manual curation in that folder is a second independent pass over Eublepharis,
not Liasis — unusable as a Liasis data point (would inject a phantom python into the comparison).

**Silver lining (reproducibility measure, recorded not acted on):** treating it as Eublepharis run 2
vs the published Eublepharis run 1 — would-finalize 374 vs 300 (approx, quick diagnostic), 266 genes
shared, 34 only in run 1, 108 only in run 2; trusted sets 200 vs 122. ~25% end-to-end swing on the
identical genome, blending skill non-determinism (different trusted seed) and human-curation variance.
Concrete support for the deterministic-pipeline + manual-review discipline; candidate case study for
the reliability section.

**Correct action (owed):** download Liasis olivaceus rLiaOli1 — GCA_030867105.1 (hap1) or
GCA_030867085.1 (hap2), pick one haplotype (hap1 to match the Podarcis single-hap convention) —
replace data/raw/Liasis_olivaceus/, re-run skill → triage → fix5 → manual curation → finalize.
Recommend a genome-identity guard in the pipeline (assert genome.fna header organism matches the
species dir) so this can't recur silently.

**Reversibility:** nothing written for Liasis; no finalize file produced; count left pending.

---

## [2026-09-26] Naja naja V2R — standard pipeline to the worklist hand-off; 151 trusted intact, 518 to inspect

**Decision:** Curate V2R for the Indian cobra *N. naja* through the frozen pipeline exactly as
replayed for Rhinotyphlops / Podarcis / Rhineura / Crotalus: `render_loci.py` → `triage_v2r.py` →
`fix_5prime.py --validate` → `fix_5prime.py` → `curation_status.py`. Stopped at the manual worklist;
**`finalize.py` was deliberately not run** (no IGV extraction exists for this species; same reason as
all prior Stage-1 entries). No new code, no parameter tuned. Count stays `pending` in
`results/v2r_final_counts.tsv`.

**Prior work set aside, not deleted (user instruction: ignore previous Naja finals).**
`annotation/finals/Naja_naja/` held a 2026-08-26 ad-hoc run (pre-pipeline; its `summary.txt` reported
"PASS 120 / FRAGMENT 631 / FAIL 139 / INSPECT 166"). All 9 files (`Naja_v2r_intact.faa`,
`genomedirect_all.faa`, `hits.faa`, `v2r_fragments.faa`, `v2r_ledger.tsv`, `summary.txt`,
3× `dom_*.domtbl`) were moved unchanged into `annotation/finals/Naja_naja/_superseded_2026-08-26/`
before the render wrote anything. `v2r_fragments.faa` would otherwise have been overwritten and would
have matched triage's `*fragment*` glob. Nothing from that folder feeds this run (globs are
non-recursive).

**Genome-identity guard (lesson of the 2026-09-26 Liasis abort), passed before running anything:**
`data/raw/Naja_naja/genome.fa` headers read "*Naja naja* isolate NN01" (CM019148.1…, WGS contigs
SOZL01*), i.e. GCA_009733165.1 — consistent with CLAUDE.md's GCF_009733165.1. `candidates/Naja_naja/
genes.bed` md5 e12bb10d8db0 is unique across all 12 candidate sets (not a copy of another species);
all 1056 candidate scaffolds exist in the `.fai`.

**Provenance:** scripts md5-identical to the 2026-09-18/24 entries (`render_loci.py` 9cfef865ec8d,
`triage_v2r.py` def7a20d08b0, `fix_5prime.py` f2aa016cb3b9, `curation_status.py` 011cab55dd73;
`finalize.py` 19422dd99060 untouched), profiles PF00003 a74853075b1a / PF01094 6f4f6ee2ac11 / PF07562
921e8b3492ba, HMMER 3.4. Repo HEAD 5919f2d, scripts still **untracked** (sixth run running).
Furcifer cross-validation skipped on the same md5-identity basis as prior entries.

**Join:** 1056 candidates exact-matched `(scaffold,start,end,strand)` into `mrna.bed` → 0 unmatched,
0 duplicate windows, 115 windows with >1 model (resolved to highest score). Locus tag `Najnaj`.

**Frame validation (`fix_5prime.py --validate`, all 93 PASS, full classification in-memory; repo
script not modified): 0 frame errors, 0 N-terminal divergence.** 49 exact; 31 PREFIX (all
`ext3=yes, recuts=0` — 3′ stop recovery); 13 RECON_HAS_STOP (all `recuts≥1`). Same benign classes as
every prior genome.

**Result (1056 loci):**

| Step | Outcome |
|---|---|
| Stage-1 render (frozen `minlen 350 / ext3 300 / window 50`) | 410 intact / 125 fragment / **521 pseudogene**; 0 without a model; 340 needed a recovery step; 121 loci with ≥1 non-canonical junction |
| `triage_v2r.py` (750–900 aa, rescue ≤2 stops) | PASS 93 / INSPECT 541 / **FAIL 422** |
| `fix_5prime.py` (180 nt window) | 179 arch-ok no-M targets → **58 recovered**, 121 residual (all "no clean upstream ATG in window") |
| **Trusted intact** | **151** (93 PASS + 58 5′-recovered; all M-start, stop-free, 750–909 aa, median 849; 0 exact-duplicate sequences) |
| **Manual worklist** | **518** (483 unreviewed INSPECT + 20 PASS + 15 FAIL spot-checks) — `triage/todo.tsv` + `todo.gff` |

Skill-vs-verdict: tests auto-confirm **22%** of Stage-1 'intact' (Crotalus 29%, Liasis-as-Eublepharis
27%, Podarcis 26%, Rhineura 22%, Rhinotyphlops 17%); 262 Stage-1 'intact' lack an M-start. The 58
fix5 recoveries recorded `reviewed=Y / final_call=intact` (precedent); **1 is 901–950 aa**, tagged
`ceiling_901_950` (ceiling inconsistency recurs, sixth genome). `v2r_intact_trusted.faa` built in this
run.

**NEW FINDING 1 — the pseudogene/FAIL load is the highest in the panel, and may partly be an assembly
property rather than biology. UNRESOLVED.** Stage 1 calls 521/1056 (**49%**) pseudogene (Crotalus 31%,
Rhinotyphlops 16%, Podarcis 9%); triage FAILs 422 (Crotalus 167), 417 of them Stage-1 pseudogenes, and
**207 of the 422 FAILs still carry full ANF + 7TM architecture** (they fail on stops, not on domains).
Lesion counts: 1 (n=92), 2 (74), 3 (73), 4 (66), 5 (61), 6+ (**155**, vs Crotalus 56). The discriminating
signal: **miniprot itself flags a frameshift in 557/1056 (53%) of the rendered models**, against
Crotalus 27%, Rhinotyphlops 15%, Podarcis 11%. Stop density after the first stop is sparse (median
0.28 stops/20 aa, ≈ Crotalus 0.23), so these are not long out-of-frame tails — the render's
best-frame choice is working — but a 2–5× excess of indel-bearing models is exactly what uncorrected
base-level indel errors in an assembly would produce, and equally what heavy real pseudogenisation
would produce. **The V2R data alone cannot distinguish the two.** The needed control is a
frameshift/indel rate on conserved single-copy genes (e.g. miniprot or BUSCO on this assembly vs
Crotalus); not run here. I have not verified the NN01 assembly's sequencing/polishing strategy and make
no claim about it. **Consequence for the thesis: if assembly error, the Naja intact count will be
biased low and is not directly comparable to the other snakes.** This must be settled before Naja is
used in any comparative test.

**NEW FINDING 2 — first snake with a large unplaced-contig contribution.** 322/1056 candidates (30%)
sit on 138 unplaced `SOZL01*` contigs (Crotalus 0, Rhinotyphlops 20). Unplaced loci FAIL at 52%
(163/322) vs 35% placed — consistent with lower sequence quality or contig-edge truncation. Haplotig
inflation was checked for the trusted set: the 20 unplaced trusted proteins were blastp'd against the
131 placed trusted proteins → best hits **53–92% identity** (haplotigs would be ≥99%) → distinct
paralogs, not duplicates. (Only checked against the trusted set; re-check at finalize against the full
final set.)

**Locus architecture:** three arrays on placed chromosomes — **CM019155.1** (311; 67.8–146.8 Mb),
**CM019149.1** (277; 0–32.7 Mb), **CM019148.1** (126; 368.8–375.0 Mb, chromosome end) — plus CM019165.1
(13) and the unplaced contigs (largest SOZL01000352.1, 29). Trusted by scaffold: 66 / 46 / 18 / 1 on
CM, 20 unplaced.

**Chimeras:** only **8** flagged (all 2×7TM, INSPECT, median 677 aa) — fewest in the panel.

**Preliminary ecological read — provisional, NOT a result.** *N. naja* is an active-foraging elapid,
expected high on the VNO-reliance axis. The candidate pool (1056) is the largest in the panel, but the
trusted floor (151) is the lowest snake floor, driven by Finding 1. The usual floor→final ratio
(≈0.5–0.6) does **not** apply here: it would give ~250–300, but 104 rescueable pseudogenes plus 207
architecture-complete FAILs mean the final count is dominated by how Finding 1 is resolved. No number
should be extrapolated.

**Alternatives considered:** (a) delete the 2026-08-26 files (rejected — move is reversible and
satisfies "ignore"); (b) auto-resolve INSPECT and finalize (rejected — no manual review / IGV export);
(c) retune rescue_max_stops or the fix5 window for this genome's high lesion load (rejected —
frozen-parameter rule); (d) run a BUSCO/miniprot indel-rate control now (deferred — out of this run's
scope, but it is the top open item for this species).

**Reversibility:** easy — new files under `annotation/finals/Naja_naja/` (render outputs, `render/`,
`triage/`); prior files preserved in `_superseded_2026-08-26/`; no `data/raw/`, seeds, other species'
finals or pinned scripts touched.

**Open follow-up:** (1) assembly indel-rate control vs Crotalus before trusting any Naja count;
(2) the 518-locus worklist (`triage/todo.tsv` + `todo.gff` for IGV), prioritising the 104 rescueable
pseudogenes and a spot-check of the 207 architecture-complete FAILs for single-indel frameshifts;
(3) 8 chimera splits; (4) finalize with IGV export; (5) carried: 750–900 vs 750–950 ceiling, commit
the pipeline scripts, Liasis genome replacement, Crotalus cand_52.

---

## 2026-10-09 — Naja naja V2R finalize (Stage 2) + assembly-limitation analysis

**Decision:** Naja naja V2R intact finalized at **281** (curation_log: pseudogene 113, fragment 252;
576 loci reviewed). Written to annotation/finals/Naja_naja/triage/Naja_naja_v2r_final.faa (281
records; 150 manual + 131 auto). Genome identity confirmed Naja naja (CM0191xx.1, isolate NN01).
Flagged in results table as **assembly-limited LOWER BOUND**, not directly comparable to the
chromosome-clean species.

**QC:** 150 clean / 1 internal-stop in manual file; 0 duplicate candidates; length 777–925 (median
856); class-C median 0.73 (0 below 0.5). 3 candidates excluded by finalize QC for internal stops —
cand_651, cand_462, cand_467 (reviewer called intact; translations carry internal stops → re-extract
or recode as pseudogene).

**Assembly-limitation analysis (backs the low tally, with a correction to the framing):**
- Global contiguity is actually GOOD: N50 224 Mb, 19 chromosomes = 94.3% of a 1.77 Gb assembly;
  unplaced scaffolds (1878 of them) = only 5.7% (101 Mb). So "low-quality assembly" is wrong as a
  blanket statement.
- BUT V2R candidates are ~7x over-represented in that unplaced 5.7%: 322/1056 candidates (30%) sit on
  unplaced scaffolds, vs 0–2% for the chromosome-level snakes (Crotalus 0%, Rhineura 2%, Rhinotyphlops
  0%). On unplaced scaffolds the calls are fragment 101 / pseudo 37 / intact 21 (64% fragment, vs 36%
  on chromosomes).
- Genome N/gap content = 6.2% (109.7 Mb) — high for a chromosome-scale assembly; intra-chromosome
  gaps break array genes.
- Redundancy test (8-mer Jaccard of 322 unplaced loci vs 734 placed loci): only 2 near-identical
  (>=0.90) → the unplaced pile is NOT redundant haplotigs duplicating chromosome genes; 313 score
  <0.5 (metric biased low for fragments, so this bounds redundancy, not novelty). Of 101 unplaced
  fragments, 99 are non-redundant. Conclusion: the unplaced V2R sequence is real family sequence the
  assembly failed to resolve into complete ORFs, not duplication artifact.

**Interpretation / project direction:** 281 is a FLOOR, not a repertoire estimate; true count is
plausibly higher but unquantifiable from this assembly (fragments may be split halves of one gene or
degraded pseudogenes — can't resolve without a better/phased assembly). Consequence: Naja must NOT be
used as a hypothesis data point — its low count is an array-fragmentation artifact, not a biological
signal, so it can neither support nor contradict the foraging-mode / VNO-reliance axis. Exclude from
the primary quantitative comparison or carry explicitly as a censored lower bound.

Re: the 2021 claim (class-C GPCR family counts unreliable across genomes due to quality differences):
NOT refuted by the post-2021 N50 jump. N50 measures global contiguity, not local resolution of
tandem-arrayed, segmentally-duplicated families like V2R — exactly the regions that stay fragmented
or get shunted to unplaced scaffolds even in chromosome-scale assemblies. Naja is a concrete case
where the concern still bites. Correct framing for the thesis: the caveat is array-specific assembly
resolution lagging headline metrics, not overall assembly quality. This is per-genome, so counts are
comparable only among assemblies with a comparably resolved V2R cluster (quantify unplaced-candidate
fraction per species as a confidence flag).

**Reversibility:** easy — new files only.

**Open follow-up (carried):** re-finalize Eublepharis/Podarcis/Rhinotyphlops with fixed script;
resolve cand_651/462/467 + Crotalus cand_52; add genome-identity guard to pipeline (Liasis lesson);
add per-species unplaced-candidate-fraction confidence column to the counts table; Liasis re-run on
correct genome; commit untracked pipeline scripts; Thamnophis calibration; real class-C tree screen.

---

## 2026-10-09 — Salvator merianae assembly assessment: unreliable for V2R (decision pending)

**Finding:** The Salvator genome in data/raw (QVOM02 = GCA_003586115.1, HLtupMer3, 2018) is genuinely
unreliable for a V2R repertoire count. Did NOT curate/finalize; count stays pending.

Diagnostics:
- Global contiguity looks okay (scaffold N50 55 Mb, 93% of 2.07 Gb in scaffolds >=1Mb) BUT contig
  N50 is only ~521 kb — short relative to the V2R array's repeat structure.
- N/gap content low (1.66%) — not an N-masking problem (unlike the hypothesis for this one).
- V2R candidates: 1934 (~2x every other species), median locus 12 kb (full-size, not tiny junk),
  but 77% (1482/1934) sit on scaffolds <1Mb — the array is shattered across 509 small scaffolds even
  though the genome bulk is in large ones.
- Self-redundancy only ~7–9% (exact+near-dup) → NOT primarily haplotype duplication; the 2x candidate
  count reflects genuine fragmentation/dispersal, not parallel-haplotype inflation.
=> Gene boundaries and tandem-array structure can't be resolved across 509 scaffolds; count would be
high-variance in both directions (fragmentation over-count + scaffold-edge losses). Same reliability
failure as Naja, driven by contig-level fragmentation through the array.

**No better teiid to swap TO:** only NCBI Salvator assembly is this 2018 scaffold one; no
chromosome-level Tupinambis or Aspidoscelis genome exists (cytogenetics only). Swapping species loses
the independent teiid active-forager lineage and gains nothing — Podarcis already covers lacertoid
active forager.

**Options (user to decide):**
1. Try the DNA Zoo Hi-C chromosome-length (2n=38) assembly built FROM HLtupMer3 — same species,
   chromosome-scale placement, keeps the teiid. CAVEAT: Hi-C re-scaffolds the SAME 521kb contigs, so
   it fixes long-range order but NOT contig-level fragmentation through the array — may improve
   placement without resolving gene models. Worth testing, not guaranteed to rescue the count.
2. If (1) fails, carry Salvator as a censored LOWER BOUND (like Naja) or drop it and lean on Podarcis
   for the active-forager-lizard signal.
3. Do NOT swap species — no better-assembled teiid exists.

Recommend option 1 as a cheap test before deciding.

---

## [2026-10-09] Liasis olivaceus V2R — re-run on the correct genome; standard pipeline to the worklist hand-off; 320 trusted intact, 577 to inspect

**Decision:** Re-curate V2R for *L. olivaceus* on the replaced genome through the frozen pipeline,
exactly as replayed for Rhinotyphlops / Podarcis / Rhineura / Crotalus / Naja: `render_loci.py` →
`triage_v2r.py` → `fix_5prime.py --validate` → `fix_5prime.py` → `curation_status.py`. Stopped at the
manual worklist; **`finalize.py` deliberately not run** (no IGV review exists yet). No new code, no
parameter tuned. Count stays `pending` in `results/v2r_final_counts.tsv`.

**Supersedes** the numbers in the 2026-09-24 Liasis entry (581 candidates / 200 trusted / 385 to
inspect), which were computed on the Eublepharis genome (2026-09-26 abort). Those entries stay as
written (append-only); their "smallest snake pool" ecological read is void.

**Genome-identity guard, passed before running anything:** all 45 sequences in
`data/raw/Liasis_olivaceus/genome.fna` read "*Liasis olivaceus olivaceus* isolate rLiaOli2"
(CM175371.1…, unplaced JBXAUJ01*); 0 non-Liasis headers. Candidates regenerated 2026-10-09;
`genes.bed` md5 85a77a39369f matches no other species (the aborted set was byte-identical to
Eublepharis); all candidate scaffolds present in the `.fai`. `annotation/finals/Liasis_olivaceus/`
was empty at start (old wrong-genome output already removed). **Isolate note:** the 2026-09-26 entry
recommended rLiaOli**1** (GCA_030867105.1); the genome on disk is rLiaOli**2**. Fine for curation, but
its GCA accession could not be resolved offline and was not invented — fill in from NCBI.

**Provenance:** scripts md5-identical to the Naja/Crotalus entries (`render_loci.py` 9cfef865ec8d,
`triage_v2r.py` def7a20d08b0, `fix_5prime.py` f2aa016cb3b9, `curation_status.py` 011cab55dd73;
`finalize.py` 19422dd99060 untouched), profiles PF00003 a74853075b1a / PF01094 6f4f6ee2ac11 / PF07562
921e8b3492ba, HMMER 3.4. Repo HEAD 5919f2d, scripts still **untracked**. Furcifer ground-truth check
skipped on the md5-identity basis (user's explicit call).

**Assembly:** 45 sequences, 1.486 Gb, scaffold N50 204 Mb (L50 3), 17 sequences ≥10 Mb. **932/934
candidates on chromosomes** (CM175374.1 644, CM175372.1 282, CM175371.1 5, CM175376.1 1) and 2 on
JBXAUJ010000023.1 — the cleanest V2R array resolution in the panel alongside Crotalus. Unlike Naja and
Salvator, this count is not assembly-limited.

**Frame validation (all 167 PASS, scratchpad copy of the validate loop; repo script not modified):
0 frame errors, 0 N-terminal divergence.** 73 exact; 75 PREFIX (all `ext3=yes, recuts=0`); 19
RECON_HAS_STOP (all `recuts≥1`). Same benign classes as every prior genome.

**Result (934 loci):**

| Step | Outcome |
|---|---|
| Stage-1 render (frozen `minlen 350 / ext3 300 / window 50`) | 732 intact / 58 fragment / 144 pseudogene; 0 without a model; 583 needed a recovery step; 129 recut; 148 loci with ≥1 non-canonical junction |
| `triage_v2r.py` (750–900 aa, rescue ≤2 stops) | PASS 167 / INSPECT 695 / FAIL 72 |
| `fix_5prime.py` (180 nt window) | 363 arch-ok no-M targets → **153 recovered**, 210 residual (all "no clean upstream ATG in window") |
| **Trusted intact** | **320** (167 PASS + 153 5′-recovered; all M-start, stop-free, 750–921 aa, median 857) |
| **Manual worklist** | **577** (542 unreviewed INSPECT + 20 PASS + 15 FAIL spot-checks) — `triage/todo.tsv` + `todo.gff` |

Skill-vs-verdict: tests auto-confirm **23%** of Stage-1 'intact' (Crotalus 29%, Podarcis 26%,
Rhineura 22%, Naja 22%, Rhinotyphlops 17%); 416 Stage-1 'intact' lack an M-start. The 153 fix5
recoveries recorded `reviewed=Y / final_call=intact / notes=5prime_fixed` (precedent); **14 are
901–950 aa**, tagged `ceiling_901_950` (ceiling inconsistency recurs). `v2r_intact_trusted.faa` built
in this run (= clean 167 + fixed 153, 0 duplicate ids). Trusted by chromosome: CM175374.1 246,
CM175372.1 74.

**Pseudogenes are low and look real, not an assembly artefact:** 144/934 (**15%**; Naja 49%, Crotalus
31%, Podarcis 9%). Lesion counts 1 (n=62), 2 (26), 3 (12), 4 (15), 5 (10), 6+ (19); only 18 frame-shifted
and 24 with a non-canonical junction. Panel-wide, miniprot flags a frameshift in only **26/934 (2.8%)**
models (Naja 53%, Crotalus 27%, Podarcis 11%) — the lowest indel signal in the panel, consistent with
a high-accuracy assembly. **73 Stage-1 pseudogenes are rescueable** (full architecture, ≤2 stops) and
sit in INSPECT.

**Exact-duplicate trusted proteins (2 pairs) — kept as genuine tandem paralogs:** cand_0415/0416
(CM175374.1, 93.86 Mb, adjacent, 4 kb apart, 848 aa) and cand_0809/0812 (CM175374.1, 110.5 Mb, 27 kb
apart, 868 aa). Non-overlapping coordinates and distinct miniprot models rule out double-counting;
flagged only as a possible (unlikely) collapsed-repeat artefact, as for Crotalus.

**Locus architecture — two arrays:** **CM175374.1** 85–112 Mb (densest 105–111 Mb) and
**CM175372.1** 1–17 Mb. Same two-array pattern as Crotalus and Naja. No PLOD3–NFATC4 synteny
anchoring attempted.

**Known open item — the count will go UP:** **22 chimeras** (19 with 2×7TM, 3 with 3×7TM; 584–1256 aa),
all in INSPECT; ~22+ additional genes once split.

**Preliminary ecological read — provisional, NOT a result.** The trusted floor (320) is among the
highest Stage-1 floors in the panel (Rhinotyphlops 333; Crotalus 268, Podarcis 284, Rhineura 239). On the
historical floor→final ratio (~0.57: Podarcis 284→466, Rhineura 239→418, Crotalus 268→468) Liasis
would land near ~560, i.e. at or above Crotalus. That is an extrapolation, not a result. If it holds,
a nocturnal ambush python with a repertoire as large as a strike-and-trail viper argues further
against foraging mode as the ecological proxy (cf. 2026-09-24 Crotalus entry) — to be held to the same
evidentiary bar, and not interpreted before the worklist is worked.

**Alternatives considered:** (a) run the Furcifer check (declined by user — md5-identical scripts;
species-specific frame validation run instead); (b) finalize by auto-resolving INSPECT (rejected — no
manual review); (c) widen the fix5 window / retune for 210 residuals (rejected — frozen-parameter
rule); (d) resolve the CLAUDE.md "pending decision to include" status (rejected — sampling decision,
user's call).

**Reversibility:** easy — new files under `annotation/finals/Liasis_olivaceus/` (batches, `render/`,
`triage/`); no `data/raw/`, seeds, other species' finals or pinned scripts touched.

**Open follow-up:** the 577-locus worklist (prioritise the 73 rescueable pseudogenes and 22 chimera
splits); finalize with IGV export; resolve rLiaOli2 accession + CLAUDE.md inclusion status; carried:
750–900 vs 750–950 ceiling, commit pipeline scripts, Crotalus cand_52, Naja cand_651/462/467,
re-finalize Eublepharis/Podarcis/Rhinotyphlops, Salvator decision.

---

## 2026-10-14 — Eublepharis run 2 finalized as OFFICIAL; counts table reschema'd

**Decision:** Eublepharis run 2 (annotation/finals/Eublepharis_RUN2/, the second independent manual
curation of the Eublepharis genome, mislabeled "Liasis" during the Sep-26 incident) is finalized at
**372 intact** and adopted as the OFFICIAL Eublepharis count, replacing run 1 (320). Written to
Eublepharis_RUN2/triage/Eublepharis_RUN2_v2r_final.faa (372 records; 190 manual + 182 auto; fixed
finalize.py). 2 internal-stop candidates excluded (cand_347, cand_351 — re-extract or recode). QC:
192 clean / 2 internal-stop in manual file, 1 no-M, length 738–924, 2 exact-dup.

**Reproducibility note (must surface in thesis):** run1 320 vs run2 372 on the IDENTICAL genome =
+52 (+16%). Driven mainly by a more permissive skill/trusted seed in run2 (trusted 200 vs 122) plus
curation variance. User chose run2 as official; run1 retained as the comparison point. This is the
concrete inter-run spread for the reliability section — the official number carries a ~15% method
uncertainty band on one genome.

**Counts table reschema:** results/v2r_final_counts.tsv rewritten — dropped pseudogene/fragment
columns, added `method` (full_manual vs pipeline). full_manual = Furcifer (37), Anolis (49),
Thamnophis (432), Pogona (in progress). pipeline = all others. Eublepharis updated to 372/RUN2.

**Still owed (unchanged):** Podarcis (466) and Rhinotyphlops (572) still carry the +1 finalize bug
(human-demotion-override) — should be re-finalized to 465/571 with the fixed script before the table
is truly final. Anolis final file path assumed Anolis_v2r_intact_final.faa (confirm it exists in
finals/). Liasis in curation (floor 320). Salvator excluded (assembly). cand_347/351 (Eub run2),
cand_52 (Crotalus), cand_651/462/467 (Naja) pending re-extract/recode.

---

## 2026-10-14 — Eublepharis macularius run 2 finalized and made official; folder/ID cleanup; repository restructure

**Result:** run 2 (standard pipeline, *E. macularius* genome NC_0728xx) finalized: **372 intact**
(190 manual IGV + 182 auto skill/trusted; 2 excluded for internal stops; 2 no-M and 1 length flag
kept as non-fatal flags — the 1,321 aa model is a probable unsplit chimera, to check). curation_log
final_call: 274 intact-reviewed / 56 pseudogene / 135 fragment.

**Run 1 vs run 2 (same genome):** run 1 (annotation skill before the output contract / deterministic
triage) gave 320 intact; **296/320 run-1 loci are recovered in run 2**, and run 2 adds 76. Run 1 is
superseded, kept for this comparison only.

**Folder/ID cleanup (labels only — no sequence or call changed):**
- run 1 moved: `annotation/finals/Eublepharis_macularius` and `annotation/candidates/Eublepharis_macularius`
  -> `annotation/archive/Eublepharis_macularius_run1_pre_contract/{finals,candidates}`.
- run 2 had been launched under the Liasis label. IDs renamed in all run-2 text files:
  `Liasis_olivaceus_cand_` -> `Eublepharis_macularius_cand_`, `Liaoli_V2R` -> `Eubmac_V2R`;
  files `Liaoli_*` -> `Eubmac_*`, `manually_curated_Liasis*` -> `manually_curated_Eublepharis*`,
  `Eublepharis_RUN2_v2r_final.faa` -> `Eublepharis_macularius_v2r_final.faa`.
  `annotation/candidates/Eublepharis_RUN2` -> `annotation/candidates/Eublepharis_macularius`.
  Verified: 372 sequences and identical row counts before/after. Pre-rename backup in
  `_backup/2026-10-14_before_eublepharis_rename/`.
- Thamnophis final set: 2 duplicate FASTA IDs (different sequences) renamed with `_b`; 432 unique.

**Counts table / figure:** `results/v2r_final_counts.tsv` reports intact counts only (pseudogene/
fragment calls not used for comparisons). `plot_final_counts.py` now reads that table instead of
hardcoded values.

**Repository:** working folder (`prakt_arbeit`) and git repo (`thesis-repo`) separated. Files reach the
repo only via `tools/sync_to_repo.sh`, which calls `tools/export_annotation.py` to build a uniform
per-species layout (`annotation/<Species>/{<Species>_v2r_intact.faa, qc/, cds/, nonintact/, work/}`).
Old skeleton preserved as tag `v0-draft`.

---

## 2026-10-21 — Liasis olivaceus V2R finalize (Stage 2) — re-run on CORRECT genome

**Decision:** Liasis olivaceus (olive python) V2R intact finalized at **615** — now the largest in the
dataset. Written to annotation/finals/Liasis_olivaceus/triage/Liasis_olivaceus_v2r_final.faa (615
records; 312 manual/IGV + 303 auto). Genome verified correct this time: rLiaOli2 (GCA_057929265.1,
hap2), candidates on CM1753xx. curation_log: intact 470, fragment 128, pseudogene 99, artifact 33;
730 reviewed, todo 0. Run with fixed finalize.py. 2 internal-stop candidates excluded (cand_89,
cand_239 — re-extract or recode). Counts table updated (was pending/floor 320).

**QC (full final set):** length 718–923 (median 860), 4 <750, 18 >900, 4 no-M (non-fatal); 2
exact-dup sequences (negligible, likely real tandem duplicates); 4 scaffolds, chromosome-concentrated
(429 on CM175374.1, 183 on CM175372.1), **0% unplaced** → clean chromosome-level assembly, no
fragmentation inflation (opposite of Naja/Salvator). Class-C 6-mer median 0.72, 2 below 0.5. New
final_call category "artifact" (33) handled by finalize's demotion override (artifact = not intact).

**Interpretation — this is a pivotal data point against the original hypothesis.** A nocturnal AMBUSH
python holds the LARGEST measured repertoire (615 > Rhinotyphlops 572 > Crotalus 468). Within
Serpentes the foraging-mode contrast now reads: active foragers Thamnophis 432, Naja ≥281(floor);
ambush Crotalus 468, Liasis 615. Ambush species are at/above the active foragers — foraging mode does
NOT predict repertoire size within snakes, and if anything runs opposite to the active>ambush
prediction. Consistent with the Crotalus decoupling note (2026-09-24): the snake expansion is a
clade-level (lineage) amplification, not a foraging-mode signal. Supports reframing the axis to
clade/VNO-reliance and treating the squamate-wide pattern (iguanian visual ambush 37–49 vs snakes
400–615) as the real contrast, not within-snake foraging mode.

**Reversibility:** easy — new files only; correct-genome re-run supersedes the Sep-26 Eublepharis
contamination (that run2 is now the official Eublepharis, 372).

**Open follow-up (carried):** re-finalize Podarcis 466→465 and Rhinotyphlops 572→571 (fixed script)
to clear the last known-wrong rows; confirm Anolis final file placed in finals/; resolve
cand_89/239 (Liasis), cand_347/351 (Eub run2), cand_52 (Crotalus), cand_651/462/467 (Naja);
Salvator excluded (assembly); Pogona manual in progress; Correlophus/Varanus/Heloderma pending.

---

## 2026-10-27 — Pogona vitticeps V2R finalize (Stage 2, FULL MANUAL route)

**Decision:** Pogona vitticeps V2R intact finalized at **165** (full-manual route, not the pipeline;
different file layout). Cleaned set written to annotation/finals/Pogona_vitticeps/
Pogona_vitticeps_v2r_final.faa by removing the 9 internal-stop proteins from the 174-seq manual
translation fasta. Log = annotation/candidates/Pogona_vitticeps/Pogona_vitticeps_candidates.tsv
(category col: intact 167, pseudogene 30, artifact 68, partial 2). Counts table updated (was pending).

**Layout note (full-manual species):** fasta headers key by Geneious proteinN + scaffold, the TSV log
by cand_NNNN + coords — no shared id, so no clean id-join (same situation as Furcifer/Anolis). Final
set produced by sequence-level QC (drop internal-stop) rather than finalize.py.

**QC:** 174 seqs → 165 clean / 9 internal-stop removed; 1 no-M kept as flag (protein185); length
636–992 (median 847); 0 exact-dup; class-C 6-mer median 0.87 (highest of all species, consistent with
a small well-resolved iguanian set).

**Reconciliation (2-gene gap, flagged to user):** log intact = 167 vs cleaned fasta = 165. The 9
removed internal-stop proteins include ~2 that were category=intact but whose export still carries
stops (protein3 = 2 stops, a borderline splice case). So 165 = 167 − 2 intact-calls-with-stops. If
those 2 are re-translated/re-modeled clean, count becomes 167; otherwise they are pseudogenes. Left at
165 (in-hand clean count) pending user re-check.

**Owed to user (verify before thesis):** 4 class-C-low proteins all on scaffold NC_135788.1
(protein41 0.39, protein50 0.40, protein47 0.45, protein76 0.45) — clustered on one scaffold, possible
non-V2R class-C GPCR contamination (mGluR/T1R/CaSR); verify by tree/BLAST vs class-C outgroups before
finalizing the iguanian counts. Small repertoire makes a few contaminants proportionally significant.

**Interpretation:** 165 for a visual, omnivorous agamid is mid-iguanian — far above the chameleon
Furcifer (37) and Anolis (49), well below all snakes (400–615). Reinforces the squamate-wide pattern
(clade-level) over within-group foraging mode as the V2R-size driver. Note Pogona's 165 is notably
higher than the other two iguanians — worth checking whether the 4 class-C-low inflate it.

**Open follow-up (carried):** re-check Pogona 2 stop-intacts + 4 class-C-low; re-finalize Podarcis
466→465 and Rhinotyphlops 572→571; confirm Anolis final file placed; resolve cand_89/239 (Liasis),
cand_347/351 (Eub run2), cand_52 (Crotalus), cand_651/462/467 (Naja); Salvator excluded;
Correlophus/Varanus/Heloderma pending.

---

## 2026-11-01 — Correlophus ciliatus V2R finalize (Stage 2) + class-C anomaly resolved

**Decision:** Correlophus ciliatus V2R intact finalized at **417** (pipeline route). Written to
annotation/finals/Correlophus_ciliatus/triage/Correlophus_ciliatus_v2r_final.faa (417 records; 230
manual/IGV + 187 auto; 0 excluded). Genome verified Correlophus (CM1731xx). curation_log: intact 375,
fragment 82, pseudogene 54, artifact 32; 543 reviewed, todo 0. Fixed finalize.py. Counts table
updated (was pending).

**QC:** manual file 232 seqs → 231 clean / 1 internal-stop; all M-start; length 761–1139 (median 868),
6 >900; 0 dup candidates; 0 exact-dup; 3 flags kept (2 no-M, 1 len).

**Class-C screen anomaly — investigated and resolved as NOT contamination.** Correlophus class-C
6-mer median was 0.59 (vs 0.71–0.87 all other species; 60% <0.6), which looked alarming. Checks:
(1) sister gecko Eublepharis RUN2 scores 0.83 → geckos are not inherently low, so it's not blanket
reference bias; (2) the 30 proteins <0.5 are distributed across the whole repertoire (cand_1…415),
not clustered on one scaffold like Pogona's suspect block; (3) decisive — the similarity distribution
is UNIMODAL and uniformly shifted (53% in 0.5–0.6, 40% in 0.6–0.7, nothing below 0.4), whereas
non-V2R class-C contaminants (different gene families) would form a distinct low peak at 0.2–0.4.
No such peak exists. Conclusion: the Correlophus V2R repertoire is genuinely ~0.2 more divergent from
the (Eublepharis/snake-weighted) seed set than Eublepharis is — a seed-representation effect, not
false positives. 417 all have V2R architecture/M-start/normal length → count trusted. Optional
confirmation: a tree with class-C outgroups (mGluR/CaSR/T1R/GABA-B), but distribution shape already
argues clean.

**Caveat for the reliability section:** the k-mer class-C proxy is seed-composition sensitive and
under-scores lineages distant from the seeds (here Diplodactylidae). It flags *candidates to check*,
not a hard contamination call; interpret per-species relative to a congener, not an absolute cutoff.

**Interpretation:** 417 for an arboreal sit-and-wait gecko — both geckos now substantial (Eublepharis
372, Correlophus 417), overlapping the low snakes and far above iguanians (37–165). Another
"ambush/sit-and-wait" species refusing a small repertoire; continues to support clade-level over
foraging-mode as the driver.

**Open follow-up (carried):** optional Correlophus class-C tree confirmation; re-finalize Podarcis
466→465 and Rhinotyphlops 572→571; confirm Anolis final file placed; Pogona 2 stop-intacts + 4
class-C-low; resolve cand_89/239 (Liasis), cand_347/351 (Eub run2), cand_52 (Crotalus),
cand_651/462/467 (Naja); Salvator excluded; Varanus/Heloderma pending.

---

## 2026-11-09 — Heloderma suspectum V2R finalize (Stage 2) — count CLEAN but EXCEPTIONAL

**Decision:** Heloderma suspectum V2R intact finalized at **883** (pipeline route). Written to
annotation/finals/Heloderma_suspectum/triage/Heloderma_suspectum_v2r_final.faa (883 records; 422
manual/IGV + 461 auto). Genome verified Heloderma (NC_1394xx). curation_log: intact 708, fragment 272,
pseudogene 114, artifact 116; 1210 reviewed, todo 0. 3 internal-stop excluded (cand_1187, 1209, 143).
Counts table updated with EXCEPTIONAL caveat.

**Batch-header normalization (user worked in batches, names kept as proteinX):** headers are
scaffold-qualified (NC_xxx_-_proteinN_translation) and proteinN is globally unique EXCEPT one
collision — NC_139459.1_-_protein13_translation appeared twice as two DIFFERENT genes (850 vs 855 aa,
both clean). Renamed the 2nd to protein13_2 (→ cand_13_2 via chimera-suffix logic) in a
*.normalized.fasta copy (original untouched); finalize run off the normalized file so both genes are
kept. FLAG: confirm cand_13_2's true candidate identity/coords (it falls back to locus).

**QC (sanity battery, because 883 is a dataset outlier):**
- Redundancy LOW: 9 exact-dup (1%), 74 near-dup (8%) — not assembly-duplication inflation.
- Placement CLEAN: 0% unplaced, all 883 on chromosomes; two carry huge tandem arrays (NC_139463.1 =
  467, NC_139459.1 = 355).
- class-C median 0.59–0.61 but UNIMODAL + shifted (nothing <0.3, 2% <0.5) → same seed-divergence
  effect as Correlophus (anguimorph distant from snake-weighted seeds), NOT bimodal contamination.
=> Internally the 883 is clean and reproducible.

**External reality check (the real caveat):** 883 is ~2x the highest published squamate V2R count
(eastern diamondback = Crotalus adamanteus = 430 full-length, Vonk/Schield-type genome studies;
terrestrial snakes mean ~350). Same-species calibration: our Crotalus = 468 vs published 430 → pipeline
runs ~+10% over published full-length. A +10% offset does NOT explain a 2x gap. Even our manual-only
intact (708) and strict auto-trusted floor (480) each exceed the published record. So 883 is either a
genuine unprecedented anguimorph V2R expansion OR the pipeline's inclusive counting (manual +
5'-recovered + auto-trusted, recent near-dup paralogs retained) compounds in a very large array.
**Do NOT use 883 as a load-bearing/headline number without validation:** (a) phylogenetic check —
build a V2R tree for Heloderma with class-C outgroups (mGluR/CaSR/T1R/GABA-B) to confirm all 883 are
V2R and not an inflated mix; (b) literature check for any anguimorph/helodermatid-specific V2R count;
(c) decide a consistent "intact" definition (full-length-strict vs inclusive) and apply it uniformly —
our counts (Liasis 615, Rhinotyphlops 572, Heloderma 883) all exceed published maxima, suggesting a
systematic inclusivity offset worth quantifying across the whole dataset before cross-study comparison.

**Interpretation:** Heloderma is a high-VNO active-forager anguimorph, so a large repertoire is
ecologically expected and consistent with the clade-level pattern — but the magnitude is a separate
claim needing the validation above. Pair with Varanus (last species) before concluding on Anguimorpha.

**Open follow-up (carried):** Heloderma phylogenetic validation + dataset-wide intact-definition
audit vs published counts; confirm cand_13_2 identity; re-finalize Podarcis 466->465 &
Rhinotyphlops 572->571; confirm Anolis final placed; resolve stop-codon flags (Heloderma
1187/1209/143, Liasis 89/239, Eub 347/351, Crotalus 52, Naja 651/462/467); Pogona 2 stop-intacts + 4
class-C-low; Correlophus optional tree; Salvator excluded; Varanus pending (last).

---

## 2026-11-14 — Assembly tiers: one rule for Naja, Varanus and Salvator

**Decision:** Species are assigned to one of three tiers by a single criterion, how well the
assembly resolves the V2R array (share of V2R candidates on unplaced or small scaffolds), instead of
case-by-case decisions.
- **comparable** (12 species): used in all figures and statistical tests.
- **lower_bound** (*Naja naja*, 281): 322/1056 candidates (30 %) on unplaced scaffolds vs 0–2 % in the
  other chromosome-level snakes. Reported and plotted with a distinct marker, kept in the gene tree,
  left out of statistical tests on counts.
- **not curated** (*Salvator merianae*, *Varanus komodoensis*): no final set. Salvator: 1,863/1,934
  candidates on unplaced scaffolds, spread over 509 scaffolds (entry 2026-10-09). Varanus: scaffold-level
  assembly, 906/909 candidates on unplaced scaffolds spread over 339 scaffolds (318 candidates on
  scaffolds holding ≤ 2 candidates); triage left 54 auto-confirmed and 673 loci to inspect. Curation
  was stopped there: the result would be a loose lower bound, not a repertoire estimate.

**Rationale:** An intact gene on a fragmented assembly is still a real gene, so fragmentation can only
undercount intact genes; all three species are lower bounds in principle. The previous handling used
three different criteria (Naja kept as "final", Salvator excluded, Varanus left "pending"), which is
hard to defend. This entry also records the Varanus decision, which had no entry so far.

**Consequence / limitation:** two of the three active-foraging lizards planned as the high-reliance
test (Varanus, Salvator) are lost; Anguimorpha is represented by Heloderma alone.

**Recorded in:** `evolution/config/species_sets.tsv` (column `tier`).

**Reversibility:** easy — a better assembly moves a species up a tier.

---

## 2026-11-14 — Frozen dataset v1 (5,173 proteins, 13 species)

**Decision:** All downstream analyses read one frozen dataset,
`evolution/01_frozen_set/v2r_intact_v1.faa`, built by `workflow/scripts/evo_01_freeze_set.py` from
the per-species finals listed in `evolution/config/species_sets.tsv`. Sequences are copied unchanged;
IDs are made unique with a 6-letter species code; the manifest maps every frozen ID to its original
record and source file; `freeze_report.tsv` holds the md5 of each input.

**Records left out (2), listed in `evolution/config/freeze_exclusions.tsv`:** Podarcis `cand_68` and
Rhinotyphlops `cand_859`, the two loci re-added by `finalize.py` bug #2 (entry 2026-09-17). This
applies the logged corrections 466 → 465 and 572 → 571 at freeze time. The per-species final FASTAs
were NOT re-finalized or edited.

**Not changed:** Podarcis `cand_1` (possible non-V2R class C receptor, entry 2026-09-16) and
Eublepharis `cand_526` (1,321 aa, probable fusion) stay in v1; the QC table and the outgroup tree
decide on them.

**Reversibility:** easy — new files only; a changed final set gives v2, v1 is not overwritten.

---

## 2026-11-14 — Two definitions of "intact": inclusive and strict (provisional)

**Decision:** Counts are reported under two definitions, both derived by rule from
`evolution/02_qc/qc_table.tsv` (`workflow/scripts/evo_02_qc_table.py`, pyhmmer 0.12.3 = HMMER 3.4,
`--cut_ga`):
- **inclusive** = every frozen protein (curation definition: no internal stop; start codon and length
  are flags).
- **strict** = starts with M; 700–950 aa; ANF (PF01094) + NCD3G (PF07562) present; exactly one 7tm_3
  (PF00003) covering ≥ 80 % of the model; domain order ANF–NCD3G–7tm_3.
The same tests are applied to pipeline and full-manual species (the domain test had not been run on
the full-manual sets before).

**Alternatives considered:** (a) keep one inclusive definition — leaves 472–1,321 aa proteins in sets
described as 750–900 aa; (b) apply the triage window 750–900 — would drop ~6 % of proteins, and the
> 900 aa group occurs at a similar rate in every species; the 700–950 window already used as the
`finalize.py` QC flag was taken instead, so no new threshold was tuned on the results. The 80 %
7tm_3 coverage threshold IS a new choice.

**Result (v1):** inclusive 5,173, strict 4,846 (93.7 %); per species 89.7–97.8 %. Species order is
almost unchanged (Spearman rho = 0.98 between inclusive and strict counts). 233 of the 327 strict
failures are "no NCD3G hit at the gathering threshold" alone or in combination — to be checked
whether these are real V2Rs with a divergent cysteine-rich domain before NCD3G is kept as a hard
criterion.

**Still provisional:** "one protein per locus" (exon-level mapping) and "inside the V2R clade"
(tree with class C outgroups) are not part of the strict definition yet.

**Reversibility:** easy — flags only, no protein removed.

---

## 2026-11-14 — NCD3G stays a hard criterion of the strict definition

**Decision:** A protein without an NCD3G (PF07562) hit at the gathering threshold is not counted as
strict-intact. Confirms the provisional rule of the previous entry; strict v1 = 4,846 of 5,173.

**Rationale:** the remaining set is large enough for every planned analysis, and the criterion is
objective and identical for all species. The 233 proteins concerned stay in the frozen set and in the
gene tree (flag only), so their placement can still be inspected.

**Reversibility:** easy — rule in `evo_02_qc_table.py`, no protein removed.

---

## 2026-11-14 — Gene tree with class C outgroups: method

**Decision:** One tree of all 5,173 frozen proteins plus 15 reviewed human class C receptors
(`evolution/config/outgroups.tsv`: CaSR, GPRC6A, T1R1–3, mGluR1–8, GABA-B1/2), built by
`evo_04a_outgroups.py` → `evo_04b_gene_tree.sh` → `evo_04c_classify_tree.py`.
- Alignment: MAFFT `--auto` (Katoh & Standley 2013). L-INS-i is more accurate but does not scale to
  ~5,200 sequences on a 16 GB laptop.
- Trimming: trimAl `-gappyout` (Capella-Gutiérrez et al. 2009); automated, no hand-picked threshold.
- Tree: FastTree `-lg -gamma` (Price et al. 2010), SH-like local supports. IQ-TREE 2 with model
  selection and bootstraps is the stronger method but not feasible on all sequences on this machine;
  it remains an option on clustered representatives if a better-supported backbone is needed.
- Rooting: on the GABA-B receptors, the most divergent class C family.
- V2R clade: the largest clade containing no outgroup protein. Frozen proteins outside it are flagged
  `in_v2r_clade = 0`. Species-specific clade: a clade of ≥ 2 proteins from a single species.

**Alternatives considered:** outgroups taken from the RefSeq proteomes in `data/raw` — rejected
because NCBI names many V2Rs "extracellular calcium-sensing receptor-like", so product names are not a
safe outgroup definition; reviewed human proteins are unambiguous. Tree on the 7TM region only — not
used; full-length alignment after trimming keeps the ligand-binding domain signal.

**Status:** scripts written; classification logic tested on a toy tree only. Not yet run on the data.

**Reversibility:** easy — new files only.

---

## 2026-11-14 — Gene tree: squamate outgroups and reference V2Rs added (before the first run)

**Decision:** The tree input now holds, besides the frozen proteins and the 15 human outgroups:
- 6 squamate class C outgroups from the *Thamnophis elegans* RefSeq proteome
  (`evolution/config/outgroups_squamate.tsv`: CaSR, GPRC6A, mGluR2/7/8, GABA-B1), selected by accession
  and exact product name (no "-like", no "LOW QUALITY"). No squamate T1R: the *Thamnophis* T1R records
  are fragments (380 and 171 aa).
- 3 mouse V2Rs (`evolution/config/reference_v2r.tsv`: Vmn2r1, Vmn2r26, Vmn2r116) as positive control.
  They do not define the V2R clade; `evo_04c_classify_tree.py` reports how many fall inside it.

**Rationale:** with human outgroups only, every outgroup sits on a long branch and "largest
outgroup-free clade" is a definition without a control. This amends the method entry above (which
rejected RefSeq outgroups by product name in general); exact-name records listed by accession are safe.

**Reversibility:** easy — config tables.

---

## 2026-11-14 — Recent duplication: nearest-paralog identity is the primary measure

**Decision:** The primary per-species measure of recent expansion is the identity of each protein to
its closest paralog in the same species (`evo_04d_paralog_identity.py`, computed from the tree
alignment; pairs must share ≥ 400 alignment columns). The share of the repertoire in species-specific
clades (`evo_04c`) is kept as a secondary description.

**Rationale:** the species-specific clade share depends on taxon sampling: a species with no close
relative in the dataset (*Heloderma*, *Rhineura*, *Rhinotyphlops*) gets a high share by construction,
species with close relatives (*Naja*, *Crotalus*, *Thamnophis*) a low one. Nearest-paralog identity
does not depend on which other species are sampled.

**Caveats:** gene conversion between tandem copies and assembly collapse/duplication also affect the
top of the identity distribution; identity from a large multiple alignment is slightly lower than
pairwise identity. The 400-column minimum is a new threshold.

**Reversibility:** easy — new files only.

---

## 2026-11-14 — Locus check (step 03): design

**Decision:** `evo_03_locus_check.py` aligns each species' frozen proteins to its own genome with
miniprot (`--outs 0.97 -N 20`) and picks one alignment per protein: inside the candidate window
(pipeline species), else on the stated scaffold (full-manual species), else the best one; identical
tandem copies are assigned to distinct loci where a clean alternative exists. `locus_ok` requires
identity and coverage ≥ 0.99, no frameshift, no stop codon, expected place, and coding exons not
shared with another frozen protein. Number of coding exons and the number of exons spanned by the
7tm_3 domain are reported per gene as descriptive checks of the gene model, not as exclusion criteria.

**Rationale:** header coordinates are candidate windows (343 same-strand neighbours overlap), so "one
protein per gene" could not be shown; protein-to-genome alignment can hide frameshifts in short
introns, so exon structure has to be visible.

**Not included:** CDS extraction (not needed for the planned analyses). The benchmark against
published counts is a template only (`evolution/config/published_counts.tsv`, empty).

**Status:** written; GFF parsing and selection logic tested on an existing miniprot file, not yet run
on the frozen set.

**Reversibility:** easy — flags only.

---

## 2026-11-14 — Gene tree result (v1) and correction of the V2R-family rule

**Result:** tree of 5,173 frozen proteins + 21 outgroups + 3 mouse V2Rs (MAFFT 7.526, trimAl 1.5,
FastTree 2.1.11). Rooted on GABA-B. Main V2R clade: 5,165 frozen proteins, branch support 0.990, with
mouse Vmn2r26 and Vmn2r116 inside. The other 8 frozen proteins (one each in Eublepharis, Podarcis,
Anolis, Pogona, Furcifer, Liasis, Crotalus, Naja; 915–929 aa; ~40 % identical to their closest
paralog) form one clade with mouse Vmn2r1 (support 1.000).

**Decision:** these 8 are V2Rs (orthologues of the divergent mouse "family C" V2R Vmn2r1), not other
class C receptors. `evo_04c_classify_tree.py` was changed: besides the main clade, an outgroup-free
clade around a reference V2R also counts as V2R, labelled in the new column `v2r_group`
(`main` / `Vmn2r1_like`). With this rule all 5,173 frozen proteins are V2Rs; no protein is removed by
the tree. Final counts v1 = column `strict_and_in_v2r_clade` (equal to the strict counts).

**Why the first rule was wrong:** "largest outgroup-free clade" assumes V2Rs are one clade. In this
tree the Vmn2r1-like group, CaSR + GPRC6A + T1R, and the main V2R clade meet at a poorly resolved node
(support 0.847 / 0.000), so the Vmn2r1-like group fell outside. The positive control caught it.

**Open:** the Vmn2r1-like gene is found in 8 of 13 species. It is absent from the frozen sets of
Correlophus, Rhineura, Heloderma, Rhinotyphlops and Thamnophis; to be checked whether it is missing
from the genome, was not among the candidates, or was called non-intact.

**Also fixed:** `evo_03_locus_check.py` ignores empty GFFs left by an interrupted run, and takes the
scaffold from the original ID for the 28 full-manual records whose Geneious name carries a suffix
(e.g. `protein34'`), which `evo_01` did not parse (IDs unchanged in v1; to be cleaned in a v2).

**Reversibility:** easy.

---

## 2026-11-15 — Locus check result, final counts, trait table and first comparative tests

**Locus check (v1, all 13 species):** all 5,173 proteins map to their genome; 4,897 have a clean locus.
116 proteins share coding exons with another protein (possible double counts, almost all pipeline
species), 45 show a frameshift or stop codon at the locus, 116 are below 99 % identity without any
other flag (median 98.3 %), 6 are not at the place named in their header. Six coding exons is the
most common structure in every species (71–86 %). Open: 809 five-exon proteins lack the first exon
(~70 aa shorter, start codon taken in exon 2); 188 automatic seven-exon proteins are ~40 aa shorter in
the large third exon. Both classes to be sampled in IGV before a v2 freeze.

**Decision — primary count:** `strict_locus_clean` = strict sequence tests AND inside the V2R family AND
no frameshift/stop at the locus AND one protein per locus (where proteins share coding exons one is
kept: manual before automatic, then higher identity, then longer). Computed by
`workflow/scripts/evo_05_comparative.py` into `evolution/05_comparative/counts_final.tsv`; no file of
the frozen set is changed. Inclusive counts are kept as the sensitivity series.

**Decision — traits (`evolution/config/traits.tsv`):** foraging mode in two levels (AC / SW) following
Baeckens et al. 2017 Table 1 with the primary source per species; baseline tongue-flick rate from the
same table (species level for 7 lizards, genus level for Crotalus and Thamnophis, family level for
Liasis); prey chemical discrimination recorded but not tested (only Anolis and Furcifer are "no").
Liasis is coded SW from species descriptions (primary source still needed) against AC for Python regius
in Baeckens; the two fossorial species are coded AC with a `fossorial` flag. Both choices have a
sensitivity run. Traits were assigned after the counts were known; the tests are exploratory.

**Tree:** `evolution/config/species_tree_provisional.nwk` carries approximate node ages written from
memory of published squamate timetrees. PROVISIONAL: to be replaced by a TimeTree export saved as
`evolution/config/species_timetree.nwk` (the script picks it up automatically). Every test is repeated
with Grafen branch lengths.

**First results (12 comparable species; to be re-run on the final tree):** repertoire size shows
phylogenetic signal (Blomberg's K 1.21 dated / 0.74 Grafen, permutation p = 0.034). Foraging mode is
not supported once phylogeny is included (1.7-fold, p = 0.24; depends on how Liasis is coded).
Baseline tongue-flick rate is positively related to repertoire size (species-level values, n = 7:
p = 0.033 under Brownian motion on the provisional tree, 0.067 with Grafen branch lengths).

**Reversibility:** easy — derived tables only.

---

## 2026-11-15 — Timetree in place; comparative tests re-run; lineage table and heatmap

**Tree:** the TimeTree export (`docs/species/timetree.nwk`) was copied to
`evolution/config/species_timetree.nwk` and replaces the provisional tree in all tests. Its topology
places Iguania sister to Anguimorpha and leaves Anolis / Pogona / Furcifer as an unresolved split
(zero-length branch at 106 Ma).

**Comparative results on the timetree (12 comparable species, count = strict_locus_clean):**
phylogenetic signal K = 1.27, permutation p = 0.026 (Pagel's lambda = 1.0); foraging mode 1.6-fold,
p = 0.28; baseline tongue-flick rate, species-level values (n = 7) p = 0.047, with genus/family-level
values (n = 10) p = 0.014 (Grafen branch lengths: 0.067 and 0.026). Exploratory, traits assigned after
the counts were known.

**Decision — lineage definition (`workflow/scripts/evo_06_lineages.py`):** deep V2R lineages are cut
top-down from the main V2R clade: a clade is split into the largest well-supported clades inside it
(support >= 0.95, >= 100 proteins) when at least two of them together hold >= 80 % of its proteins;
otherwise it is a lineage. This gives 14 lineages (A1–A7, B1–B7) holding 4,628 of the 5,173 frozen
proteins; 523 fall between lineages ("A/B other"), 8 are Vmn2r1-like, 9 basal. Alternatives tried:
minimum size 40 (36 lineages, too fine for one figure), 150 (11 lineages). The thresholds are choices
and the result is a description of this FastTree topology, not a reconciliation.

**Outputs:** `evolution/06_lineages/` (membership, lineage table, species-by-lineage table, heatmap).

**Reversibility:** easy — derived tables only.

---

## 2026-11-15 — Project tidied: readable docs, local notes, sync extended

**What changed:** bench `README.md` rewritten (the old one was a placeholder); `evolution/README.md`
shortened; `evolution/RESULTS.md` added (results in plain words); `docs/decisions_summary.md` added (one
line per decision, pointing to this log). The repo's `README.md` and `STATUS.md` are now written in
`docs/repo/` and copied to the repo root by `tools/sync_to_repo.sh`; the versions that were on the repo
before are kept in `docs/repo/_previous/`. `_local/` holds personal notes (map, roadmap) and is
git-ignored and never synced. The sync now also copies `evolution/` (without raw miniprot output, the
large alignment and tool logs) and `envs/`. `results/v2r_final_counts.tsv`: Varanus status changed from
"pending" to "not curated", following the entry of 2026-11-14.

**Why:** the analysis grew quickly over two days; the aim is that every file is either hand-made and
readable or generated and reproducible, and that it is clear which is which.

---

## 2026-11-26 — Corrections and additions after reviewing the analysis scripts

**Length window (correction of the entry 2026-11-14 "Two definitions of intact").** That entry says the
700–950 aa window was taken from the QC flag in `finalize.py`. That is wrong: 700–950 appears only in the
docstring of `finalize.py`; its code flags proteins outside 400–1100 aa. The window is justified by the
data instead: median length 857 aa; 700–950 aa contains 99.4 % of all 5,173 frozen proteins and matches
the 1st–99th percentile (745–921 aa) of the 4,873 proteins with a complete domain set (M start, ANF,
NCD3G, one 7tm_3 covering ≥ 80 %). The window itself is unchanged.

**Vmn2r1-like rule is post hoc.** The rule that an outgroup-free clade around a reference V2R also counts
as V2R (entry 2026-11-14, "Gene tree result") was added after the first tree was seen. It is justified by
the positive control (mouse Vmn2r1 is a known V2R), but the methods must say it was added afterwards.
In the reduced lineage tree the Vmn2r1-like group sits next to CaSR/GPRC6A/T1R with support 0.000 at
the joining node: its placement among the class C families is unresolved.

**Paralog identity depends on repertoire size.** With more genes, the closest copy is closer by chance
alone, so identities are only comparable between species of similar repertoire size. To state as a caveat;
a size-matched subsample (e.g. 35 genes per species, repeated) would control for it.

**Tongue-flick test, robustness.** On the dated tree, leaving out any one of four of the 7 species with
species-level rates pushes p above 0.05 (Heloderma 0.19, Furcifer 0.16, Podarcis 0.08, Eublepharis 0.07).

**Statistics cross-check.** GLS with Pagel's lambda and Blomberg's K are implemented in
`evo_05_comparative.py`. Two values should be reproduced with an R package (phylolm or caper; phytools).

**New outputs.** `evo_06b_itol_files.py` (iTOL files for the full tree and a reduced lineage tree) and
`evo_07_figures.py` (counts per species; repertoire size against tongue-flick rate). The gene-tree figure
`evolution/06_lineages/gene_tree_itol.png` is an iTOL export (lineage ranges recoloured by hand in iTOL),
cropped; it is not produced by a script.

**Check that commented scripts still give the same results.** Steps 01, 02, 04c, 04d, 05, 06 and 06b were
re-run into a scratch folder after the comment edits; all result tables are byte-identical to the
published ones (step 05 only after fixing a syntax error introduced by the edit, see _local notes).

---

## 2026-11-26 — "skill" labels renamed to render labels; reliability statistic reframed

**Background.** The LLM-based gene-curation skill was tried on *Eublepharis* (run 1). Two runs on the same
genome with the same prompt gave different results, so Stage 1 was replaced by the deterministic script
`render_loci.py` (from *Rhinotyphlops* on, and *Eublepharis* run 2). No final set depends on the skill.
The Stage-1 label in all current triage tables therefore comes from `render_loci.py`, although the
column was called `skill_label`.

**Change.** The column is now `render_label` in `triage_v2r.py`, `curation_status.py` and the reliability
script; older tables and logs with `skill_label` are still read (no values are lost when a log is
rewritten). `tools/skill_reliability.py` became `tools/render_reliability.py`, output
`results/render_reliability.tsv`, limited to the 13 species of the dataset (Varanus dropped). It now
measures what the statistic actually is: how far the automatic first pass of `render_loci.py` would be
off if taken at face value (precision, recall, overcount per species). The old table is kept in `_local/old/`.
Its Heloderma row differed by 3 loci from the current logs (curation finished after the old table was made).
In the GitHub export, `work/skill_output/` folders become `work/render_output/`. The `src=skill/trusted`
label in final FASTA headers is kept for compatibility and documented as "automatic".

**Also.** `--base` defaults in all curation scripts now point to the project root instead of a local
Windows path; `run_candidates.sh` likewise.

**Check.** On a copy of *Heloderma*: `triage_v2r.py --skip_hmm` gives identical rows in triage.tsv and
inspect.tsv and identical FASTA outputs (only the header name changed); `curation_status.py` preserves
every value of the existing log. Evolution steps 01, 02, 04c, 04d, 05, 06 give byte-identical outputs.

---

## 2026-11-26 — Gene duplications and losses per branch: reconciliation with Notung (step 08)

**Question.** The lineage heatmap shows *where* the V2R genes of each species sit in the gene tree, but
not *when* they were gained or lost. Reconciling the gene tree with the species tree places every
duplication and loss on a branch of the species tree and gives the number of V2R copies in each ancestor.
This turns "separate expansions on top of a shared ancestral set" from a reading of the heatmap into
numbers per branch.

**Method.** Parsimony reconciliation with Notung 2.9 (Chen, Durand & Farach-Colton 2000; rearrangement:
Durand, Halldórsson & Vernot 2006). Notung keeps the existing gene tree (step 04b) and only moves branches
whose support is below a threshold to where they give fewer duplications and losses; well-supported
branches stay. Costs are Notung's defaults (duplication 1.5, loss 1.0), not tuned.

**Alternatives considered.** GeneRax and ALE are probabilistic and more rigorous, but they re-infer or
sample the gene tree for ~4,800 sequences, which is too heavy for the 16 GB laptop and the time left.
A count-only method (Wagner parsimony in Count, CAFE5) on the lineage table would ignore the gene-tree
structure inside each lineage. Notung is the standard choice at this scale.

**Settings.**
- Input: the rooted class C tree, pruned to the 4,763 final-count proteins (outgroups and mouse references
  removed). The root of the pruned tree is the base of the V2R family (Vmn2r1-like on one side). One
  three-way node (identical *Eublepharis* sequences) was split with weak zero-length branches.
- Leaves renamed `g00001_Eubmac` (Notung postfix species tag); `inputs/id_map.tsv` maps back.
- Species trees: TimeTree topology (main) and the alternative arrangement of Iguania, Anguimorpha and snakes
  (`config/species_topology_alt.nwk`, sensitivity). Reference for the alternative still to be added.
- Runs: plain reconciliation (baseline) and rearrangement at support 0.8, 0.9 (main result) and 0.95,
  each on both species trees.
- Events are counted by `evo_08c` with LCA mapping on the trees Notung writes, not parsed from Notung's
  report files; totals are compared with Notung's own numbers. Bookkeeping check on every branch:
  copies at the end = copies at the start + duplications − losses.
- *Naja naja* stays in (helps place snake events); its losses are not interpreted (lower-bound count).

**Interpretation limits.** Losses include pseudogenisation and annotation misses ("losses of intact
copies"). Gene conversion in tandem arrays can make old duplicates look recent. Deep events depend on the
poorly resolved order of the deep lineages. Duplications on the root branch happened in the squamate
ancestor or before it.

**First result (baseline, no rearrangement, overestimates events).** 3,936 duplications, 1,382 losses;
97 copies in the squamate ancestor. Rearranged runs pending (Notung must be installed locally).

---

## 2026-11-26 — Reconciliation (step 08): runs done, results

Follows the entry "Gene duplications and losses per branch: reconciliation with Notung (step 08)" above.

**Software.** Notung 2.9.1.5 (`tools/notung/Notung-2.9.1.5.jar`, md5 c648ada4e5532787439b1c217d2a3751),
OpenJDK 21. Notung 2.9 has no `--info` option (listed in older manuals); totals are written with `--parsable`.
Notung exits with status 0 even when it stops on an error, so `evo_08b` judges a run by the files it wrote.

**Runs.** Practice (lineage A6), reconcile_main/alt, rearr080/090/095 on main and alt. All eight full runs
together took about 10 minutes. In every run the totals counted by `evo_08c` equal Notung's own totals
(`results/runs_overview.tsv`, column agrees_with_notung); tip copies equal the final counts; the bookkeeping
check holds on every branch.

**Result.** Main run (rearr090_main): 3,822 duplications, 916 losses, D/L score 6,649; 72 copies in the
squamate ancestor (71–73 in all rearranged runs). Duplications change little with the threshold
(3,936 without rearrangement, 3,775 at 0.95); losses change a lot (1,382 → 793), so losses are read as upper
bounds. The alternative species-tree arrangement changes the score by 1. Robust branch results: loss at the
base of Iguania (+1/−81; −73 to −93), snake stem without net gain (+54/−70), most duplications (84 %) on
branches leading to single species. Written up in `evolution/RESULTS.md` section 5.

---

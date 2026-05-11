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

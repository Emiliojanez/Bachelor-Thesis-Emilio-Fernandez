# Decisions log

Append-only log of methodological decisions. Format inspired by Architecture Decision Records (ADRs).

When to add an entry:
- You picked between two valid methods (e.g., MAFFT vs. PRANK for codon alignment).
- You set a threshold or filter (e.g., minimum N50, length cutoff).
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

## [YYYY-MM-DD] Template entry

**Decision:**
**Context:**
**Alternatives considered:**
**Rationale:**
**Reference:**
**Reversibility:**

# CLAUDE.md

Instructions for Claude Code working in this repository. Read this before making changes.

## Project

Bachelor's thesis: comparative genomics of the vomeronasal organ across ~20 reptiles. Gene families of interest: **V1R, V2R, FPR, TRPC2**. Primary analyses: HMM-based gene mining → orthology → multiple sequence alignment → phylogenetic inference → tests of selection (dN/dS, RELAX) → comparative analysis vs. chemosensory ecology trait.

## Working agreements

1. **Plan before writing.** For any task touching more than one file, write a short plan first (what files change, what could break) and wait for confirmation.
2. **No silent methodology choices.** If you have to pick between two valid approaches (e.g., MAFFT L-INS-i vs. G-INS-i; concatenation vs. coalescent species tree), surface the choice and add an entry to `docs/decisions_log.md`.
3. **Cite, don't invent.** When recommending a method or tool, give a concrete reference (paper or docs URL). Do not fabricate citations. If you're unsure, say so.
4. **Reproducibility is mandatory.** Pin tool versions in conda env yamls. Never use `latest`. Every analysis dir under `analyses/` must have a matching env yaml under `envs/`.
5. **Don't write into `data/raw/` or `data/external/`.** Those are read-only.

## Code style

- **Python:** 3.11+, type hints on function signatures, ruff for linting, snake_case.
- **R:** tidyverse style, `renv` for package management, snake_case.
- **Snakemake:** rules in `workflow/rules/<topic>.smk`, scripts in `workflow/scripts/`. One conda env per rule via `conda:` directive.
- **Shell:** prefer Python or Snakemake over ad-hoc bash. If bash is needed, `set -euo pipefail` always.

## Repository conventions

- Branches: `main` is always runnable. Work on `feat/<short-name>` branches. PRs into main even though it's a solo repo — keeps the history clean for the supervisor.
- Commits: imperative mood, present tense. Body should reference any decision log entry it relates to.
- Large files (>10 MB): never commit. Add to `.gitignore`. Reference paths in metadata files.

## Things you (Claude Code) should NOT do

- Run long-running pipelines unattended. Show me the dry-run output first (`snakemake -n`).
- Modify `docs/decisions_log.md` retroactively. Append-only.
- Re-do analyses that produced results without explicit instruction. Caches are intentional.
- Touch files in `data/` (other than `data/metadata/`).
- Suggest deprecated tools (e.g., raxmlHPC standard — prefer IQ-TREE 2 or RAxML-NG; original PAML is fine for codeml but for newer tests prefer HyPhy).

## When asked something out of scope

If I ask for help with prose (thesis chapters, abstracts, paper interpretation), suggest moving that to the chat app / Cowork rather than doing it here. Claude Code is for the codebase.

## Current focus

See `weekly_updates/` for the most recent update — it states what we're working on this week.

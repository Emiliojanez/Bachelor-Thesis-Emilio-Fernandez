#!/usr/bin/env bash
# Copy the deliverable parts of the working folder (bench) into the git repo.
#   bench = where you work (prakt_arbeit)   repo = what gets pushed (thesis-repo, next to it)
# Bench-owned files are overwritten in the repo on every run; never edit them there.
# README.md and STATUS.md of the repo are written here, in docs/repo/, and copied to the repo root.
# Repo-only files (.gitignore, data/query/README.md) are never touched.
# Never copied: genomes, _local/ (personal notes), docs/repo/_previous/, large alignments and logs.
#
# usage: bash tools/sync_to_repo.sh [repo_dir]      (default: ../thesis-repo, a sibling of the bench)
set -euo pipefail
BENCH="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
REPO="$(cd "${1:-$BENCH/../thesis-repo}" 2>/dev/null && pwd || echo "${1:-$BENCH/../thesis-repo}")"
[ -d "$REPO/.git" ] || { echo "!! $REPO is not a git repository"; exit 1; }
echo "bench: $BENCH"
echo "repo:  $REPO"

# 1. annotation: rebuilt into the uniform per-species layout, then mirrored
EXPORT="${EXPORT_DIR:-$BENCH/_repo_export/annotation}"
python3 "$BENCH/tools/export_annotation.py" "$BENCH" "$EXPORT" --force >/dev/null
rsync -a --delete "$EXPORT/" "$REPO/annotation/"

# 2. pipeline scripts and repo tools
mkdir -p "$REPO/pipeline" "$REPO/tools"
rsync -a --delete --exclude='__pycache__/' --exclude='.gitkeep' --exclude='extract_v2rs.sh' \
      "$BENCH/workflow/scripts/" "$REPO/pipeline/"
# tools/notung/ holds the Notung program (third-party, downloaded separately): never copied
rsync -a --delete --exclude='__pycache__/' --exclude='notung/' "$BENCH/tools/" "$REPO/tools/"

# 3. query set and species metadata
mkdir -p "$REPO/data/query" "$REPO/docs"
cp "$BENCH/data/external/seeds/v2r_query_balanced.faa" "$REPO/data/query/"   # data/query/README.md is repo-owned
rsync -a --delete "$BENCH/docs/species/" "$REPO/docs/species/"
if compgen -G "$BENCH/data/external/hmm/*.hmm" >/dev/null; then   # Pfam profiles actually used
  mkdir -p "$REPO/data/hmm"; cp "$BENCH"/data/external/hmm/*.hmm "$REPO/data/hmm/"
else
  echo "!! no Pfam HMMs in data/external/hmm/ - copy them there so the repo is runnable"
fi

# 4. results
mkdir -p "$REPO/results/figures"
cp "$BENCH/results/v2r_final_counts.tsv" "$REPO/results/v2r_counts.tsv"
cp "$BENCH/results/README.md" "$REPO/results/"                           # explains that these are curation-stage tables
cp "$BENCH/v2r_candidate_summary.tsv" "$REPO/results/"
[ -f "$BENCH/results/render_reliability.tsv" ] && cp "$BENCH/results/render_reliability.tsv" "$REPO/results/"
cp "$BENCH/v2r_final_counts_horizontal.png" "$BENCH/v2r_candidate_counts.png" "$REPO/results/figures/"

# 5. exploratory analyses
mkdir -p "$REPO/analysis"
rsync -a --delete "$BENCH/results/NFATC4_cluster/" "$REPO/analysis/NFATC4_cluster/"
rsync -a --delete --exclude='intermediate/' --exclude='logs/' \
      "$BENCH/results/synvoy_ltb4r/" "$REPO/analysis/synvoy_ltb4r/"

# 6. documentation
cp "$BENCH/docs/repo/README.md" "$BENCH/docs/repo/STATUS.md" "$REPO/"          # front page of the repo
cp "$BENCH/docs/decisions_summary.md" "$REPO/docs/"
cp "$BENCH/docs/decisions_log.md" "$BENCH/docs/gene_curation_output_contract.md" \
   "$BENCH/docs/eublepharis_curation_workflow.md" "$BENCH/data/Filtering_decisions.md" \
   "$BENCH/annotation_process.png" "$REPO/docs/"
rsync -a --delete "$BENCH/docs/trait_analysis/" "$REPO/docs/trait_analysis/"
mkdir -p "$REPO/docs/literature"
cp "$BENCH"/papers/*.md "$REPO/docs/literature/"

# 7. evolution: dataset, quality checks, gene tree, tests, lineages
#    left out: raw miniprot output, the big alignment and tool logs (all can be regenerated),
#    single-species trial tables, the placeholder species tree, the reconciliation practice runs
rsync -a --delete \
      --exclude='03_locus_check/miniprot/' --exclude='locus_*.*_*.tsv' \
      --exclude='04_gene_tree/tree_input.*' --exclude='04_gene_tree/*.log' \
      --exclude='config/species_tree_provisional.nwk' --exclude='__pycache__/' \
      --exclude='08_reconciliation/notung/practice_*/' --exclude='08_reconciliation/results/practice_*/' \
      "$BENCH/evolution/" "$REPO/evolution/"

# 8. conda environments
mkdir -p "$REPO/envs"
cp "$BENCH/envs/main.yaml" "$BENCH/envs/evolution.yaml" "$REPO/envs/"

echo
echo "repo size (without .git): $(du -sh --exclude=.git "$REPO" | cut -f1)"
big=$(find "$REPO" -path "$REPO/.git" -prune -o -type f -size +20M -print)
[ -n "$big" ] && { echo "!! files over 20 MB (do not commit):"; echo "$big"; }
echo "changes: $(git -C "$REPO" status --short | wc -l) paths  (inspect with: git -C $REPO status)"
echo
echo "next:  cd $REPO && git status && git add -A && git commit -m '...' && git push"

#!/usr/bin/env bash
# =============================================================================
# evo_08b_run_notung.sh — run Notung on the V2R gene tree (reconcile and rearrange).
#
# What Notung does here
#   Notung compares the gene tree with the species tree and labels every node of the
#   gene tree as a speciation or a duplication; where a species is missing below a
#   node it adds a loss. It picks the history with the lowest cost
#   (duplication 1.5, loss 1.0; Notung's defaults, not tuned).
#   Two tasks are used:
#     --reconcile   takes the gene tree exactly as FastTree built it.
#     --rearrange   first lets Notung move every branch whose support is below the
#                   threshold to wherever it gives fewer duplications and losses,
#                   then reconciles. Well-supported branches are never moved.
#                   This removes most of the fake events that a misplaced gene causes.
#   References: Chen, Durand & Farach-Colton 2000 (J Comput Biol 7:429);
#   Durand, Halldorsson & Vernot 2006 (J Comput Biol 13:320, the rearrangement method).
#   Manual, command line: https://www.cs.cmu.edu/~aiton/split/Manual-2.6.master013.html
#
# The runs
#   practice          reconcile + rearrange (0.9) on the 136-gene practice tree (lineage A6).
#                     Takes seconds. Run this first and look at the output folder.
#   all               8 runs on the full tree (4,763 genes):
#                       reconcile_main, reconcile_alt          (no rearrangement, baseline)
#                       rearr080_main, rearr090_main, rearr095_main
#                       rearr080_alt,  rearr090_alt,  rearr095_alt
#                     "main" = TimeTree topology, "alt" = config/species_topology_alt.nwk.
#   <run name>        only that run, e.g.  rearr090_main  (the main result).
#
#   Runs that already have output are skipped (set FORCE=1 to redo them).
#   DRY_RUN=1 prints the commands without running anything.
#
# Settings (environment variables)
#   NOTUNG_JAR   path to the Notung jar      (default: tools/notung/Notung-2.9*.jar)
#   JAVA_MEM     Java memory limit           (default: 8g; the laptop has 16 GB)
#
# Inputs   evolution/08_reconciliation/inputs/  (from evo_08a_reconcile_inputs.py)
# Outputs  evolution/08_reconciliation/notung/<run>/
#            the rearranged/reconciled tree (no file ending, e.g. <tree>.reconciled),
#            Notung's *.parsable.txt (totals), *.events.txt,
#            *.stats.txt and *.ntglog.txt,
#            run_info.txt (exact command, Java and Notung version, start and end time)
#
# Usage
#   bash workflow/scripts/evo_08b_run_notung.sh practice
#   DRY_RUN=1 bash workflow/scripts/evo_08b_run_notung.sh all      # check the commands
#   nohup bash workflow/scripts/evo_08b_run_notung.sh rearr090_main > notung_090.log 2>&1 &
# Next: python workflow/scripts/evo_08c_reconcile_summary.py
# =============================================================================
set -euo pipefail

BASE="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
IN="$BASE/evolution/08_reconciliation/inputs"
OUT="$BASE/evolution/08_reconciliation/notung"
JAVA_MEM="${JAVA_MEM:-8g}"
DRY_RUN="${DRY_RUN:-0}"
FORCE="${FORCE:-0}"
WHAT="${1:?usage: evo_08b_run_notung.sh practice | all | <run name>}"

# ---- find Notung and Java -----------------------------------------------------
if [[ -z "${NOTUNG_JAR:-}" ]]; then
    NOTUNG_JAR="$(ls "$BASE"/tools/notung/Notung-2.9*.jar 2>/dev/null | head -1 || true)"
fi
[[ -n "${NOTUNG_JAR:-}" && -f "$NOTUNG_JAR" ]] || {
    echo "!! Notung jar not found. Download Notung 2.9 from https://www.cs.cmu.edu/~durand/notung/,"
    echo "   unzip it into $BASE/tools/notung/ or set NOTUNG_JAR=/path/to/Notung-2.9.x.jar"; exit 1; }
command -v java >/dev/null || { echo "!! java not found (sudo apt install openjdk-17-jre-headless)"; exit 1; }
[[ -s "$IN/v2r_final.nwk" ]] || { echo "!! inputs missing: run evo_08a_reconcile_inputs.py first"; exit 1; }

# ---- one Notung call ------------------------------------------------------------
# run_notung <run name> <gene tree> <species tree> <task> [threshold]
run_notung() {
    local name="$1" gene="$2" species="$3" task="$4" threshold="${5:-}"
    local dir="$OUT/$name"

    # Caches are intentional: a run that already produced its results is not redone
    # unless FORCE=1. A folder without a tree (a failed run) is simply run again.
    if [[ "$FORCE" != "1" ]] && compgen -G "$dir/*.parsable.txt" > /dev/null; then
        echo "[$name] already done, skipped (FORCE=1 to redo)"; return
    fi

    # The command, built as an array so that paths with spaces stay intact.
    #   --speciestag postfix    species = text after the last "_" in a leaf name (g00001_Eubmac)
    #   --edgeweights name      support values sit where FastTree writes them (internal labels)
    #   --treeoutput newick     plain Newick, read by evo_08c
    #   --nolosses              leave loss nodes out of the saved tree (evo_08c counts them itself)
    #   --parsable / --events   Notung's own duplication and loss numbers (evo_08c compares)
    #   --treestats / --log     tree statistics and a diagnostic log
    #   (Notung 2.9 has no --info option; older manuals list it.)
    local cmd=(java "-Xmx$JAVA_MEM" -jar "$NOTUNG_JAR" -g "$gene" -s "$species" "--$task"
               --speciestag postfix --treeoutput newick --nolosses
               --parsable --events --treestats --log --outputdir "$dir")
    if [[ "$task" == "rearrange" ]]; then
        cmd+=(--threshold "$threshold" --edgeweights name)
    fi

    if [[ "$DRY_RUN" == "1" ]]; then
        echo "[$name] ${cmd[*]}"; return
    fi

    mkdir -p "$dir"
    {
        echo "run: $name"
        echo "task: $task ${threshold:+(threshold $threshold)}"
        echo "gene tree: $gene"
        echo "species tree: $species"
        echo "notung jar: $NOTUNG_JAR  md5 $(md5sum "$NOTUNG_JAR" | cut -d' ' -f1)"
        echo "java: $(java -version 2>&1 | grep -v JAVA_TOOL_OPTIONS | head -1)"
        echo "command: ${cmd[*]}"
        echo "start: $(date -Iseconds)"
    } > "$dir/run_info.txt"

    echo "[$name] running ($task${threshold:+, threshold $threshold}) ..."
    "${cmd[@]}" > "$dir/notung_stdout.txt" 2>&1 || true
    # Notung exits with status 0 even when it stops on an error, so success is judged by
    # what it wrote: its summary file (*.parsable.txt) must exist and there must be no
    # "Error reading or writing" message. (The tree itself is saved without a file
    # ending, e.g. practice_A6.nwk.reconciled.)
    if ! compgen -G "$dir/*.parsable.txt" > /dev/null || grep -q "Error reading" "$dir/notung_stdout.txt"; then
        echo "!! [$name] Notung did not produce a tree; its message:"
        grep -v JAVA_TOOL_OPTIONS "$dir/notung_stdout.txt" | tail -15
        exit 1
    fi
    echo "end: $(date -Iseconds)" >> "$dir/run_info.txt"
    echo "[$name] done -> $dir"
}

# Support thresholds for rearrangement (absolute values; FastTree supports run 0-1).
declare -A THRESHOLD=([rearr080]=0.8 [rearr090]=0.9 [rearr095]=0.95)

GENE="$IN/v2r_final.nwk"
MAIN="$IN/species_main.nwk"
ALT="$IN/species_alt.nwk"

# ---- which runs ------------------------------------------------------------------
case "$WHAT" in
    practice)
        run_notung practice_reconcile "$IN/practice_A6.nwk" "$MAIN" reconcile
        run_notung practice_rearr090  "$IN/practice_A6.nwk" "$MAIN" rearrange 0.9
        [[ "$DRY_RUN" == "1" ]] || { echo; echo "Files written:"; ls -l "$OUT"/practice_*; }
        ;;
    all)
        run_notung reconcile_main "$GENE" "$MAIN" reconcile
        run_notung reconcile_alt  "$GENE" "$ALT"  reconcile
        for tag in rearr080 rearr090 rearr095; do
            run_notung "${tag}_main" "$GENE" "$MAIN" rearrange "${THRESHOLD[$tag]}"
            run_notung "${tag}_alt"  "$GENE" "$ALT"  rearrange "${THRESHOLD[$tag]}"
        done
        ;;
    reconcile_main|reconcile_alt)
        tree="$MAIN"; [[ "$WHAT" == *_alt ]] && tree="$ALT"
        run_notung "$WHAT" "$GENE" "$tree" reconcile
        ;;
    rearr080_*|rearr090_*|rearr095_*)
        tree="$MAIN"; [[ "$WHAT" == *_alt ]] && tree="$ALT"
        run_notung "$WHAT" "$GENE" "$tree" rearrange "${THRESHOLD[${WHAT%_*}]}"
        ;;
    *)
        echo "!! unknown run '$WHAT' (practice | all | reconcile_main | reconcile_alt | rearr080_main | ... )"; exit 1
        ;;
esac

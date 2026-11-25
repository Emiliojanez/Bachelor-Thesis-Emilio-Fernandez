#!/usr/bin/env python3
"""
evo_03_locus_check.py: Is each protein really in the genome?

Why this exists
    The frozen proteins come with a candidate window (pipeline species) or only a scaffold
    name (full-manual species). That cannot show three things a reader will ask for:
      1. the protein really is encoded at that place, without frameshift or stop codon;
      2. two proteins are not the same gene counted twice;
      3. the gene has a believable exon structure. Exon number and the exon carrying
         the transmembrane domain are reported for every gene.

What it does, per species
    miniprot aligns the species' frozen proteins to its own genome. For each protein one
    alignment is chosen: inside its candidate window if it has one, otherwise on its
    scaffold, otherwise the best one. Identical tandem copies are spread over distinct
    loci where possible. From the chosen alignment it records exon coordinates, identity,
    coverage, frameshifts, stop codons, the number of coding exons, how many exons the
    7tm_3 domain spans, and whether the coding exons overlap those of another protein.

    Nothing is removed; the result is one more set of flags (`locus_ok`, `locus_fail_reasons`) keyed by the frozen ID.

Inputs
    evolution/config/genomes.tsv                      species -> genome FASTA
    evolution/01_frozen_set/by_species/<Species>.faa  + the manifest
    evolution/02_qc/domain_hits.tsv                   position of the 7tm_3 domain

Outputs (evolution/03_locus_check/)
    miniprot/<Species>.gff          raw miniprot output (kept; re-used unless --force).
                                    While miniprot runs the file is <Species>.gff.partial, so
                                    an interrupted run never leaves a half-written .gff.
    The three tables are rewritten after every finished species: an interrupted run keeps
    everything done so far, and running the same command again continues where it stopped.
    locus_table.tsv                 one row per protein
    locus_exons.tsv                 one row per coding exon of the chosen alignment
    locus_summary_by_species.tsv    per species: mapped, exact, exon-number distribution,
                                    7tm_3 in one exon, proteins sharing a locus

Requires: miniprot (>= 0.13) on the PATH. Genome indexing needs several GB of RAM per
genome, the same as in run_candidates.sh.

Usage
    python workflow/scripts/evo_03_locus_check.py --threads 8                 # all species
    python workflow/scripts/evo_03_locus_check.py --species Furcifer_pardalis # one species
    python workflow/scripts/evo_03_locus_check.py --no-run                    # only re-read existing GFFs
"""
from __future__ import annotations

import argparse
import csv
import shutil
import subprocess
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class Hit:
    protein: str
    scaffold: str
    start: int
    end: int
    strand: str
    rank: int
    identity: float
    frameshifts: int
    stops: int
    t_start: int
    t_end: int
    # (genome start, genome end, first and last protein residue it encodes)
    exons: list[tuple[int, int, int, int]] = field(default_factory=list)  


def attributes(text: str) -> dict[str, str]:
    return dict(item.split("=", 1) for item in text.strip().split(";") if "=" in item)


def parse_miniprot_gff(path: Path) -> dict[str, list[Hit]]:
    """All alignments per protein, in miniprot's order."""
    by_id: dict[str, Hit] = {}
    hits: dict[str, list[Hit]] = defaultdict(list)
    with path.open() as handle:
        for line in handle:
            if line.startswith("#"):
                continue
            cols = line.rstrip("\n").split("\t")
            if len(cols) < 9:
                continue
            attr = attributes(cols[8])
            if cols[2] == "mRNA":
                target, t_start, t_end = attr["Target"].split()
                hit = Hit(target, cols[0], int(cols[3]), int(cols[4]), cols[6], int(attr.get("Rank", 1)),
                          float(attr.get("Identity", 0)), int(attr.get("Frameshift", 0)),
                          int(attr.get("StopCodon", 0)), int(t_start), int(t_end))
                by_id[attr["ID"]] = hit
                hits[target].append(hit)
            elif cols[2] == "CDS" and attr.get("Parent") in by_id:
                _, t_start, t_end = attr["Target"].split()
                by_id[attr["Parent"]].exons.append((int(cols[3]), int(cols[4]), int(t_start), int(t_end)))
    for group in hits.values():
        for hit in group:
            # exon 1 = the one encoding the N-terminus
            hit.exons.sort(key=lambda exon: exon[2])      
    return hits


def overlaps(a: Hit, b: Hit) -> bool:
    """Do the coding exons of two alignments overlap on the same strand?"""
    if a.scaffold != b.scaffold or a.strand != b.strand or a.end < b.start or b.end < a.start:
        return False
    return any(s1 <= e2 and s2 <= e1 for s1, e1, _, _ in a.exons for s2, e2, _, _ in b.exons)


def read_fasta_lengths(path: Path) -> dict[str, int]:
    lengths: dict[str, int] = {}
    name: str | None = None
    with path.open() as handle:
        for line in handle:
            if line.startswith(">"):
                name = line[1:].split()[0]
                lengths[name] = 0
            elif name is not None:
                lengths[name] += len(line.strip())
    return lengths


def main() -> None:
    root = Path(__file__).resolve().parents[2]
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--base", type=Path, default=root)
    parser.add_argument("--version", default="v1")
    parser.add_argument("--species", default=None, help="only this species (default: all)")
    parser.add_argument("--threads", type=int, default=4)
    parser.add_argument("--force", action="store_true", help="re-run miniprot even if the GFF exists")
    parser.add_argument("--no-run", action="store_true", help="never run miniprot; use existing GFFs")
    parser.add_argument("--min-identity", type=float, default=0.99)
    parser.add_argument("--min-coverage", type=float, default=0.99)
    args = parser.parse_args()

    evo = args.base / "evolution"
    out = evo / "03_locus_check"
    (out / "miniprot").mkdir(parents=True, exist_ok=True)
    with (evo / "config" / "genomes.tsv").open() as handle:
        genomes = {r["species"]: args.base / r["genome"] for r in csv.DictReader(handle, delimiter="\t")}
    with (evo / "01_frozen_set" / f"v2r_intact_{args.version}.manifest.tsv").open() as handle:
        manifest = list(csv.DictReader(handle, delimiter="\t"))
    tm_range: dict[str, tuple[int, int]] = {}
    with (evo / "02_qc" / "domain_hits.tsv").open() as handle:
        for r in csv.DictReader(handle, delimiter="\t"):
            if r["domain"] == "7tm_3":
                lo, hi = tm_range.get(r["id"], (10 ** 9, 0))
                tm_range[r["id"]] = (min(lo, int(r["env_from"])), max(hi, int(r["env_to"])))

    species_list = [args.species] if args.species else list(dict.fromkeys(m["species"] for m in manifest))
    rows: list[dict[str, object]] = []
    exon_rows: list[dict[str, object]] = []
    summary: list[dict[str, object]] = []

    row_cols = ["id", "species", "placement", "scaffold", "start", "end", "strand", "identity", "coverage",
                "frameshifts", "stop_codons", "n_exons", "exons_spanned_by_7tm3", "shares_locus_with",
                "locus_ok", "locus_fail_reasons"]
    suffix = f".{args.species}" if args.species else ""

    def write_tables() -> None:
        """Rewrite the three tables with every species finished so far."""
        for name, table, cols in ((f"locus_table{suffix}.tsv", rows, row_cols),
                                  (f"locus_exons{suffix}.tsv", exon_rows, list(exon_rows[0]) if exon_rows else ["id"]),
                                  (f"locus_summary_by_species{suffix}.tsv", summary, list(summary[0]))):
            with (out / name).open("w", newline="") as handle:
                writer = csv.DictWriter(handle, fieldnames=cols, delimiter="\t", restval="")
                writer.writeheader()
                writer.writerows(table)

    for species in species_list:
        proteins = [m for m in manifest if m["species"] == species]
        faa = evo / "01_frozen_set" / "by_species" / f"{species}.faa"
        gff = out / "miniprot" / f"{species}.gff"
        if (args.force or not gff.exists() or gff.stat().st_size == 0) and not args.no_run:
            if shutil.which("miniprot") is None:
                sys.exit("!! miniprot not found: conda activate v2r-evolution")
            if not genomes[species].exists():
                sys.exit(f"!! genome not found for {species}: {genomes[species]}")
            print(f"[{species}] miniprot: {len(proteins)} proteins vs {genomes[species].name}", flush=True)
            partial = gff.with_suffix(".gff.partial")       # renamed only when miniprot finished

            # --outs 0.97 -N 20: keep up to 20 alignments scoring >= 97 % of the best one.
            # Tandem copies are near-identical; the alternatives let each copy get its own locus
            with partial.open("w") as handle:
                done = subprocess.run(["miniprot", "-t", str(args.threads), "--gff", "--outs", "0.97", "-N", "20",
                                       str(genomes[species]), str(faa)], stdout=handle)
            if done.returncode != 0:
                print(f"[{species}] miniprot FAILED (exit {done.returncode}); species skipped, others continue",
                      flush=True)
                continue
            partial.replace(gff)
        if not gff.exists() or gff.stat().st_size == 0:
            print(f"[{species}] no finished miniprot output; skipped")
            continue
        hits = parse_miniprot_gff(gff)
        lengths = read_fasta_lengths(faa)

          # One alignment per protein:
        #   1. only alignments at the expected place (candidate window, or scaffold for
        #      manual species); if there are none, any alignment ("elsewhere")
        #   2. the best-scoring one that is clean (>= 0.99 identity and coverage) and not
        #      yet used by another protein; otherwise simply the best one
        # Proteins are processed in manifest order (greedy), so identical tandem copies
        # end up on different loci where a clean alternative exists.

        chosen: dict[str, tuple[Hit, str]] = {}
        taken: list[Hit] = []

        # Overlaps left after the greedy choice: no clean free alternative existed,
        # so these are most likely the same gene counted twice.
        def good(hit: Hit, pid: str) -> bool:
            coverage = (hit.t_end - hit.t_start + 1) / lengths[pid]
            return hit.identity >= args.min_identity and coverage >= args.min_coverage

        for m in proteins:
            pid = m["id"]
            options = hits.get(pid, [])
            if not options:
                continue
            scaffold = m["scaffold"] or (m["orig_id"].split("_-_")[0] if "_-_" in m["orig_id"] else "")
            if m["coord_type"] == "candidate_span":
                expected = [h for h in options if h.scaffold == m["scaffold"] and h.strand == m["strand"]
                            and h.start <= int(m["end"]) and int(m["start"]) <= h.end]
                label = "in_candidate_window"
            elif scaffold:
                expected = [h for h in options if h.scaffold == scaffold]
                label = "on_expected_scaffold"
            else:                                             # header gives no place at all
                expected, label = options, "no_expected_place"
            pool, placement = (expected, label) if expected else (options, "elsewhere")
            free = [h for h in pool if good(h, pid) and not any(overlaps(h, t) for t in taken)]
            pick = free[0] if free else pool[0]
            chosen[pid] = (pick, placement)
            taken.append(pick)

        # Proteins whose coding exons overlap
        shared: dict[str, list[str]] = defaultdict(list)
        ordered = sorted(chosen.items(), key=lambda item: (item[1][0].scaffold, item[1][0].start))
        for i, (pid_a, (hit_a, _)) in enumerate(ordered):
            for pid_b, (hit_b, _) in ordered[i + 1:]:
                if hit_b.scaffold != hit_a.scaffold or hit_b.start > hit_a.end:
                    break
                if overlaps(hit_a, hit_b):
                    shared[pid_a].append(pid_b)
                    shared[pid_b].append(pid_a)

        # 7tm_3 position on the protein (from evo_02) vs the protein range each
        # exon encodes: how many exons does the membrane domain span?
        species_rows: list[dict[str, object]] = []
        for m in proteins:
            pid = m["id"]
            if pid not in chosen:
                species_rows.append({"id": pid, "species": species, "placement": "unmapped",
                                     "locus_ok": 0, "locus_fail_reasons": "unmapped"})
                continue
            hit, placement = chosen[pid]
            coverage = round((hit.t_end - hit.t_start + 1) / lengths[pid], 3)
            tm_exons: object = ""
            if pid in tm_range:
                lo, hi = tm_range[pid]
                tm_exons = sum(1 for _, _, a, b in hit.exons if a <= hi and lo <= b)
            fails: list[str] = []
            if placement == "elsewhere":
                fails.append("not_at_expected_place")
            if hit.identity < args.min_identity:
                fails.append("identity_below_threshold")
            if coverage < args.min_coverage:
                fails.append("partial_alignment")
            if hit.frameshifts:
                fails.append("frameshift")
            if hit.stops:
                fails.append("stop_codon")
            if shared.get(pid):
                fails.append("shares_locus")
            species_rows.append({
                "id": pid, "species": species, "placement": placement, "scaffold": hit.scaffold,
                "start": hit.start, "end": hit.end, "strand": hit.strand, "identity": hit.identity,
                "coverage": coverage, "frameshifts": hit.frameshifts, "stop_codons": hit.stops,
                "n_exons": len(hit.exons), "exons_spanned_by_7tm3": tm_exons,
                "shares_locus_with": ",".join(sorted(set(shared.get(pid, [])))),
                "locus_ok": int(not fails), "locus_fail_reasons": ",".join(fails),
            })
            for number, (g_start, g_end, p_from, p_to) in enumerate(hit.exons, start=1):
                exon_rows.append({"id": pid, "species": species, "exon": number, "scaffold": hit.scaffold,
                                  "start": g_start, "end": g_end, "strand": hit.strand,
                                  "protein_from": p_from, "protein_to": p_to})
        rows += species_rows

        mapped = [r for r in species_rows if r["placement"] != "unmapped"]
        exon_counts = Counter(int(r["n_exons"]) for r in mapped)
        with_tm = [r for r in mapped if r["exons_spanned_by_7tm3"] != ""]
        summary.append({
            "species": species, "proteins": len(species_rows), "mapped": len(mapped),
            "locus_ok": sum(int(r["locus_ok"]) for r in species_rows),
            "not_at_expected_place": sum("not_at_expected_place" in str(r["locus_fail_reasons"]) for r in mapped),
            "with_frameshift_or_stop": sum(bool(r["frameshifts"] or r["stop_codons"]) for r in mapped),
            "sharing_a_locus": sum(bool(r["shares_locus_with"]) for r in mapped),
            "most_common_exon_number": exon_counts.most_common(1)[0][0] if exon_counts else "",
            "share_with_most_common_exon_number": round(exon_counts.most_common(1)[0][1] / len(mapped), 3) if mapped else "",
            "exon_number_distribution": " ".join(f"{k}:{v}" for k, v in sorted(exon_counts.items())),
            "share_7tm3_in_one_exon": round(sum(r["exons_spanned_by_7tm3"] == 1 for r in with_tm) / len(with_tm), 3) if with_tm else "",
        })
        print(f"[{species}] mapped {len(mapped)}/{len(species_rows)}, locus_ok {summary[-1]['locus_ok']}, "
              f"exons {summary[-1]['exon_number_distribution']}", flush=True)
        write_tables()                                   # results are on disk after every species

    if not rows:
        sys.exit("!! nothing to report")
    write_tables()
    print(f"tables -> {out}")


if __name__ == "__main__":
    main()

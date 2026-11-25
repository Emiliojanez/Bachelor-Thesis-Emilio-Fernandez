#!/usr/bin/env python3
"""
evo_02_qc_table.py — one QC row per frozen protein, and two counts per species.

Why this exists
    The per-species finals were built by two routes (pipeline / full manual) and the
    domain test was never run on the full-manual sets. This script applies the SAME
    sequence-level tests to every protein of the frozen set, so that "intact" means one
    thing for all 13 species. It only FLAGS proteins; it never removes one.

The tests (all per protein)
    start_M          sequence starts with M
    internal_stop    a '*' inside the sequence
    length           flagged against the window already used by finalize.py (700-950 aa)
    ANF / NCD3G      Pfam PF01094 / PF07562 present (hmmsearch --cut_ga)
    n_7tm3           number of separate Pfam PF00003 (7tm_3) regions; 1 is expected,
                     >= 2 suggests two fused genes. Counted as in triage_v2r.py
                     (merged envelope intervals).
    7tm3_coverage    fraction of the 7tm_3 model covered by the hit(s); a low value means
                     a truncated transmembrane domain
    domain_order     ANF before NCD3G before 7tm_3 along the protein
    dup_group        proteins with an identical sequence in the same species
    span_overlap     pipeline species only: another protein whose candidate window
                     overlaps on the same scaffold and strand (windows, not exons, so
                     this is a pointer for the locus check in step 03, not an error)

The two counts
    inclusive   every frozen protein (the definition used until now: no internal stop;
                length and missing start codon are flags)
    strict      start_M, no internal stop, length in window, ANF + NCD3G present,
                exactly one 7tm_3 with coverage >= --min-7tm-cov, correct domain order
    'strict' here is PROVISIONAL: the class C outgroup tree (step 04) and the exon-level
    locus check (step 03) add two more criteria that sequence tests cannot provide.

Inputs
    evolution/01_frozen_set/v2r_intact_<version>.faa + .manifest.tsv   (from evo_01)
    data/external/hmm/PF01094.hmm, PF07562.hmm, PF00003.hmm

Outputs (evolution/02_qc/)
    domain_hits.tsv            every Pfam domain hit (protein, domain, score, coordinates)
    qc_table.tsv               one row per protein with all tests and fail reasons
    qc_counts_by_species.tsv   inclusive vs strict count per species + why proteins fail

Requires: pyhmmer (bundles HMMER 3.4; `hmmsearch --cut_ga` equivalent).

Usage
    python workflow/scripts/evo_02_qc_table.py
"""
from __future__ import annotations

import argparse
import csv
from collections import Counter, defaultdict
from pathlib import Path

import pyhmmer

HMMS = {"ANF": "PF01094.hmm", "NCD3G": "PF07562.hmm", "7tm_3": "PF00003.hmm"}


def read_fasta(path: Path) -> dict[str, str]:
    seqs: dict[str, str] = {}
    name: str | None = None
    with path.open() as handle:
        for line in handle:
            if line.startswith(">"):
                name = line[1:].split()[0]
                seqs[name] = ""
            elif name is not None:
                seqs[name] += line.strip()
    return seqs


def as_str(value: bytes | str) -> str:
    return value.decode() if isinstance(value, bytes) else value


def merge(intervals: list[tuple[int, int]]) -> list[tuple[int, int]]:
    """Merge overlapping (start, end) intervals."""
    merged: list[list[int]] = []
    for start, end in sorted(intervals):
        if merged and start <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], end)
        else:
            merged.append([start, end])
    return [(a, b) for a, b in merged]


def run_hmmsearch(faa: Path, hmm_dir: Path, cpus: int) -> list[dict[str, object]]:
    """hmmsearch --cut_ga for each Pfam model; return one dict per reported domain."""
    alphabet = pyhmmer.easel.Alphabet.amino()
    with pyhmmer.easel.SequenceFile(str(faa), digital=True, alphabet=alphabet) as handle:
        sequences = handle.read_block()
    hits_out: list[dict[str, object]] = []
    for label, filename in HMMS.items():
        with pyhmmer.plan7.HMMFile(str(hmm_dir / filename)) as handle:
            hmm = handle.read()
        for top_hits in pyhmmer.hmmsearch([hmm], sequences, bit_cutoffs="gathering", cpus=cpus):
            # bit_cutoffs="gathering" is the same as hmmsearch --cut_ga
            for hit in top_hits:
                if not hit.reported:
                    continue
                for dom in hit.domains:
                    if not dom.reported:
                        continue
                    # env_from/env_to: where the domain sits on the protein
                    # hmm_from/hmm_to: which part of the Pfam model is matched (-> coverage)
                    hits_out.append({
                        "id": as_str(hit.name), "domain": label, "score": round(dom.score, 1),
                        "env_from": dom.env_from, "env_to": dom.env_to,
                        "hmm_from": dom.alignment.hmm_from, "hmm_to": dom.alignment.hmm_to,
                        "hmm_len": hmm.M,
                    })
    return hits_out


def main() -> None:
    root = Path(__file__).resolve().parents[2]
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--base", type=Path, default=root)
    parser.add_argument("--version", default="v1")
    parser.add_argument("--min-len", type=int, default=700, help="strict window, as in finalize.py")
    parser.add_argument("--max-len", type=int, default=950, help="strict window, as in finalize.py")
    parser.add_argument("--min-7tm-cov", type=float, default=0.8,
                        help="minimum fraction of the 7tm_3 model covered (strict)")
    parser.add_argument("--cpus", type=int, default=4)
    args = parser.parse_args()

    frozen = args.base / "evolution" / "01_frozen_set"
    out = args.base / "evolution" / "02_qc"
    out.mkdir(parents=True, exist_ok=True)
    stem = f"v2r_intact_{args.version}"

    seqs = read_fasta(frozen / f"{stem}.faa")
    with (frozen / f"{stem}.manifest.tsv").open() as handle:
        manifest = list(csv.DictReader(handle, delimiter="\t"))
    assert len(manifest) == len(seqs), "manifest and FASTA disagree; re-run evo_01"

    # Domains
    hits = run_hmmsearch(frozen / f"{stem}.faa", args.base / "data" / "external" / "hmm", args.cpus)
    hit_cols = ["id", "domain", "score", "env_from", "env_to", "hmm_from", "hmm_to", "hmm_len"]
    with (out / "domain_hits.tsv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=hit_cols, delimiter="\t")
        writer.writeheader()
        writer.writerows(sorted(hits, key=lambda h: (h["id"], h["env_from"])))
    by_protein: dict[str, dict[str, list[dict[str, object]]]] = defaultdict(lambda: defaultdict(list))
    for h in hits:
        by_protein[str(h["id"])][str(h["domain"])].append(h)

    # Identical sequences within a species, the group is named after its first member
    # Flag only
    same_seq: dict[tuple[str, str], list[str]] = defaultdict(list)
    for m in manifest:
        same_seq[(m["species"], seqs[m["id"]])].append(m["id"])
    dup_group = {pid: ids[0] for ids in same_seq.values() if len(ids) > 1 for pid in ids}

    # Overlapping candidate windows, more than a protein falls in the same loci
    overlap: dict[str, list[str]] = defaultdict(list)
    windows: dict[tuple[str, str, str], list[tuple[int, int, str]]] = defaultdict(list)
    for m in manifest:
        if m["coord_type"] == "candidate_span":
            windows[(m["species"], m["scaffold"], m["strand"])].append((int(m["start"]), int(m["end"]), m["id"]))
    for spans in windows.values():
        spans.sort()
        for i, (_, end_i, id_i) in enumerate(spans):
            for start_j, _, id_j in spans[i + 1:]:
                if start_j >= end_i:
                    break
                overlap[id_i].append(id_j)
                overlap[id_j].append(id_i)

    # 7tm_3: overlapping hits are merged first, so one domain split into two hits
    # still counts once. Coverage = share of the Pfam model positions matched.
    rows: list[dict[str, object]] = []
    for m in manifest:
        pid, seq = m["id"], seqs[m["id"]]
        doms = by_protein.get(pid, {})
        tm_env = merge([(int(h["env_from"]), int(h["env_to"])) for h in doms.get("7tm_3", [])])
        tm_hmm = merge([(int(h["hmm_from"]), int(h["hmm_to"])) for h in doms.get("7tm_3", [])])
        tm_len = int(doms["7tm_3"][0]["hmm_len"]) if doms.get("7tm_3") else 0
        tm_cov = round(sum(b - a + 1 for a, b in tm_hmm) / tm_len, 2) if tm_len else 0.0
        first = {d: min(int(h["env_from"]) for h in hs) for d, hs in doms.items()}
        order_ok = ("ANF" in first and "7tm_3" in first and first["ANF"] < first["7tm_3"]
                    and ("NCD3G" not in first or first["ANF"] < first["NCD3G"] < first["7tm_3"]))

        fails: list[str] = []
        if not seq.startswith("M"):
            fails.append("no_start_M")
        if "*" in seq:
            fails.append("internal_stop")
        if len(seq) < args.min_len:
            fails.append("too_short")
        if len(seq) > args.max_len:
            fails.append("too_long")
        if "ANF" not in doms:
            fails.append("no_ANF")
        if "NCD3G" not in doms:
            fails.append("no_NCD3G")
        if len(tm_env) == 0:
            fails.append("no_7tm3")
        elif len(tm_env) > 1:
            fails.append("multiple_7tm3")
        elif tm_cov < args.min_7tm_cov:
            fails.append("partial_7tm3")
        if doms and not order_ok and "ANF" in doms and "7tm_3" in doms:
            fails.append("domain_order")

        rows.append({
            "id": pid, "species": m["species"], "method": m["method"], "tier": m["tier"],
            "source": m["source"], "scaffold": m["scaffold"], "start": m["start"], "end": m["end"],
            "strand": m["strand"], "length": len(seq), "start_M": int(seq.startswith("M")),
            "internal_stop": int("*" in seq), "ANF": int("ANF" in doms), "NCD3G": int("NCD3G" in doms),
            "n_7tm3": len(tm_env), "7tm3_coverage": tm_cov, "domain_order_ok": int(order_ok),
            "dup_group": dup_group.get(pid, ""), "span_overlap": ",".join(sorted(set(overlap.get(pid, [])))),
            "strict_provisional": int(not fails), "fail_reasons": ",".join(fails),
        })

    with (out / "qc_table.tsv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), delimiter="\t")
        writer.writeheader()
        writer.writerows(rows)

    # per-species summary
    reasons = ["no_start_M", "internal_stop", "too_short", "too_long", "no_ANF", "no_NCD3G",
               "no_7tm3", "multiple_7tm3", "partial_7tm3", "domain_order"]
    summary: list[dict[str, object]] = []
    for species in dict.fromkeys(m["species"] for m in manifest):
        sp_rows = [r for r in rows if r["species"] == species]
        why = Counter(reason for r in sp_rows for reason in str(r["fail_reasons"]).split(",") if reason)
        strict = sum(int(r["strict_provisional"]) for r in sp_rows)
        dup_extra = sum(1 for r in sp_rows if r["dup_group"] and r["dup_group"] != r["id"])
        summary.append({
            "species": species, "tier": sp_rows[0]["tier"], "method": sp_rows[0]["method"],
            "inclusive": len(sp_rows), "strict_provisional": strict,
            "strict_fraction": round(strict / len(sp_rows), 3),
            **{reason: why.get(reason, 0) for reason in reasons},
            "identical_copies": dup_extra,
            "with_span_overlap": sum(1 for r in sp_rows if r["span_overlap"]),
        })
    with (out / "qc_counts_by_species.tsv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(summary[0]), delimiter="\t")
        writer.writeheader()
        writer.writerows(summary)

    print(f"{len(rows)} proteins checked -> {out}")
    print(f"{'species':<26}{'inclusive':>10}{'strict':>8}{'frac':>7}")
    for s in summary:
        print(f"{s['species']:<26}{s['inclusive']:>10}{s['strict_provisional']:>8}{s['strict_fraction']:>7}")


if __name__ == "__main__":
    main()

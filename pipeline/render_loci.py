#!/usr/bin/env python3
"""
Per locus render for a v2r candidate set. The idea of this script is to find a reproduceable
way of tackling a big set of v2r candidates. Mostly claude generated code based on the approach
that a visual inspecion would follow. What would a script do if it follows what I would do by hand.
It replaced an LLM-based gene-curation skill, which gave different counts on the same genome
with the same prompt. 

  1. Find the miniprot model by exact coordinates in mrna.bed  

  2. Cutting the model's coding exons out of the genome and join them
  
  3. Phase aware translations; if there are stop codons inside, try the other reading frames and
  and shifted splice sites

  4. 3' stop recovery: a stop-free model that does not end in a stop is extended
     in-frame downstream to the first genomic stop

  5. per-junction GT-AG canonicity check (Stage 6 splice gate)
  

Verdict buckets written. These are later checked and re-derived based on HMM architechture and length
They serve as inputs, not verdicts
  intact      0 internal stops, terminal stop recovered, >= --minlen aa
  fragment    0 internal stops but no terminal stop found, or below --minlen
  pseudogene  >= 1 internal stop after all recuts (first lesion position cited)

! M-start is deliberately not required here, miniprot models often begin at the query's aligned start,
onlly ~23% of the models genome-wide carry one. 5'-completeness is decided downstream by triage_v2r.py
and fix_5prime.py. This implementation is based on miniprots tendency to shorten protein starts.

Outputs -> annotation/finals/<Species>/
  <Tag>_v2r_intact_confirmed_batch{N}.faa/.tsv
  v2r_fragments.faa/.tsv
  v2r_pseudogenes_final.faa/.tsv
  render/render_summary.tsv          per-locus audit incl. junction canonicity

Usage:
  python render_loci.py Rhinotyphlops_lalandei --tag Rhilal
  python render_loci.py Rhinotyphlops_lalandei --render Rhilal_V2R_CM169541.1_378382618
"""
from __future__ import annotations

import argparse
import csv
import os
import re
import sys
from collections import defaultdict
from pathlib import Path

# accessing the genome

# Standard genetic code. Codons are enumerated in the order T, C, A, G for each
# position, so _AA lists the amino acids in that order ('*' = stop).
# translate() returns 'X' for any codon containing N or another unknown base.

COMP = str.maketrans("ACGTNacgtn", "TGCANtgcan")
_BASES = "TCAG"
_AA = "FFLLSSSSYY**CC*WLLLLPPPPHHQQRRRRIIIMTTTTNNKKSSRRVVVVAAAADDEEGGGG"
CODON = {
    a + b + c: _AA[i * 16 + j * 4 + k]
    for i, a in enumerate(_BASES)
    for j, b in enumerate(_BASES)
    for k, c in enumerate(_BASES)
}


def rc(s: str) -> str:
    return s.translate(COMP)[::-1]


def translate(nt: str) -> str:
    return "".join(CODON.get(nt[i : i + 3], "X") for i in range(0, len(nt) - 2, 3))


class Genome:
    """Read any stretch of a large FASTA without loading it, using its .fai index.

    .fai columns: name, length, offset (byte where the sequence starts),
    bases per line, bytes per line (bases + newline).
    Coordinates are 1-based and inclusive, as in GFF.
    """


    def __init__(self, fa: str) -> None:
        self.fh = open(fa, "rb")
        self.fai: dict[str, tuple[int, int, int, int]] = {}
        for ln in open(fa + ".fai"):
            n, length, off, lb, lw = ln.split()[:5]
            self.fai[n] = (int(length), int(off), int(lb), int(lw))

    def fetch(self, name: str, s: int, e: int) -> str:
        # byte position of base p = offset + (full lines before p) * bytes per line
        #                                  + (position of p within its line)
        length, off, lb, lw = self.fai[name]
        s = max(1, s)
        e = min(length, e)
        if e < s:
            return ""
        sb = off + (s - 1) // lb * lw + (s - 1) % lb
        eb = off + (e - 1) // lb * lw + (e - 1) % lb + 1
        self.fh.seek(sb)
        return self.fh.read(eb - sb).decode().replace("\n", "").replace("\r", "").upper()



# Exons are considered as (start, end), 1-based, listed in CODING order
# first exon of the gene first. On the minus strand that means descending coordinates
Exons = list[tuple[int, int]]  


def coding_order(exons: Exons, strand: str) -> Exons:
    ex = sorted(exons)
    return ex if strand == "+" else list(reversed(ex))


def spliced(g: Genome, scaf: str, exons: Exons, strand: str, phase: int) -> str:
    if strand == "+":
        seq = "".join(g.fetch(scaf, s, e) for s, e in exons)
    else:
        seq = "".join(rc(g.fetch(scaf, s, e)) for s, e in exons)
    return seq[phase:]


#For each intron: the first two bases (donor, should be GT) and the last two (AG)
#read in the gene's direction
#   + strand:  exon i ...]GT ......... AG[... exon i+1
#   - strand:  same, but read on the other strand -> fetch, then reverse-complement
def junction_sites(
    g: Genome, scaf: str, exons: Exons, strand: str
) -> list[tuple[str, str]]:
    """(donor, acceptor) dinucleotides for each intron, in coding orientation."""
    out = []
    for e1, e2 in zip(exons, exons[1:]):
        if strand == "+":
            donor = g.fetch(scaf, e1[1] + 1, e1[1] + 2)
            acceptor = g.fetch(scaf, e2[0] - 2, e2[0] - 1)
        else:
            donor = rc(g.fetch(scaf, e1[0] - 2, e1[0] - 1))
            acceptor = rc(g.fetch(scaf, e2[1] + 1, e2[1] + 2))
        out.append((donor, acceptor))
    return out

"""Move the splice sites of intron i (between exon i and exon i+1).

A positive shift moves a site downstream in the gene's direction:
    d_shift = +3  -> exon i becomes 3 bases longer
    a_shift = +3  -> exon i+1 becomes 3 bases shorter
Works the same on both strands; the coordinate arithmetic is mirrored for '-'.
"""

def shift_junction(exons: Exons, strand: str, i: int, d_shift: int, a_shift: int) -> Exons:
    """Move intron i's donor by d_shift and acceptor by a_shift, in coding orientation."""
    ex = [list(x) for x in exons]
    if strand == "+":
        ex[i][1] += d_shift
        ex[i + 1][0] += a_shift
    else:
        ex[i][0] -= d_shift
        ex[i + 1][1] -= a_shift
    return [(a, b) for a, b in ex]


def n_internal_stops(prot: str) -> int:
    core = prot[:-1] if prot.endswith("*") else prot
    return core.count("*")


# Candidates are compared as (stops, not_declared_phase, frame):
# fewest internal stops wins; on a tie the frame given in the GFF wins.
# If the declared frame already has no stops, the others are not tried.

def best_frame(g: Genome, scaf: str, exons: Exons, strand: str, phase: int) -> tuple[int, str]:
    """Translate at the GFF phase; fall back to the other two frames if it has stops."""
    base = spliced(g, scaf, exons, strand, 0)
    best = None
    for f in (phase, 0, 1, 2):
        prot = translate(base[f:])
        stops = n_internal_stops(prot)
        cand = (stops, f != phase, f, prot)  # prefer declared phase on ties
        if best is None or cand[:3] < best[:3]:
            best = cand
        if stops == 0 and f == phase:
            break
    assert best is not None
    return best[2], best[3]

"""If the protein has no stop codon at its end, read on into the genome
(up to `ext` nt past the last exon, same frame) until the first stop.

Assumes the model is only cut short inside its last exon. If the real gene
has a further exon after an intron, this finds a stop in the intron instead.
The exon coordinates are not extended; only the protein is.
"""
def extend_3prime(
    g: Genome, scaf: str, exons: Exons, strand: str, frame: int, prot: str, ext: int
) -> tuple[str, bool]:
    """Phase-aware in-frame walk downstream to the first genomic stop codon."""
    if prot.endswith("*"):
        return prot, False
    nt = spliced(g, scaf, exons, strand, 0)[frame:]
    leftover = len(nt) % 3
    last = exons[-1]
    if strand == "+":
        tail = g.fetch(scaf, last[1] + 1, last[1] + ext)
    else:
        tail = rc(g.fetch(scaf, max(1, last[0] - ext), last[0] - 1))
    down = nt[len(nt) - leftover :] + tail if leftover else tail
    add = translate(down)
    if "*" not in add:
        return prot, False
    return prot + add[: add.index("*") + 1], True


"""Try to remove internal stops by moving splice sites.

For each intron in turn:
    - list every donor position within +/- window nt that reads GT,
    and every acceptor position that reads AG
    - try all donor x acceptor combinations, re-translate (best frame)
    - keep the combination with the fewest stops, if fewer than now
Repeat over all introns until nothing improves (max `max_rounds` rounds)
or no stops are left.

The only criterion is "fewer stop codons". A recut can therefore produce a
stop-free protein that is still wrong; the domain test in triage_v2r.py is
the safeguard.
"""
def recut(
    g: Genome, scaf: str, exons: Exons, strand: str, phase: int, window: int, max_rounds: int = 6
) -> tuple[Exons, int, str, int]:
    """Iteratively try canonical donor/acceptor recuts that reduce the stop count."""
    frame, prot = best_frame(g, scaf, exons, strand, phase)
    stops = n_internal_stops(prot)
    fixes = 0
    if stops == 0 or len(exons) < 2:
        return exons, frame, prot, fixes

    for _ in range(max_rounds):
        improved = False
        for i in range(len(exons) - 1):
            # enumerate canonical donor / acceptor offsets in the window
            donors, acceptors = [], []
            for sh in range(-window, window + 1):
                if sh % 3 == 0 or True:  # all shifts allowed; frame effect is scored below
                    trial = shift_junction(exons, strand, i, sh, 0)
                    if trial[i][1] < trial[i][0] or trial[i + 1][1] < trial[i + 1][0]:
                        continue
                    d, _a = junction_sites(g, scaf, trial, strand)[i]
                    if d == "GT":
                        donors.append(sh)
                    trial = shift_junction(exons, strand, i, 0, sh)
                    if trial[i][1] < trial[i][0] or trial[i + 1][1] < trial[i + 1][0]:
                        continue
                    _d, a = junction_sites(g, scaf, trial, strand)[i]
                    if a == "AG":
                        acceptors.append(sh)
            best_local = None
            for ds in donors:
                for as_ in acceptors:
                    if ds == 0 and as_ == 0:
                        continue
                    trial = shift_junction(exons, strand, i, ds, as_)
                    if any(b < a for a, b in trial):
                        continue
                    f2, p2 = best_frame(g, scaf, trial, strand, phase)
                    s2 = n_internal_stops(p2)
                    if s2 < stops and (best_local is None or s2 < best_local[0]):
                        best_local = (s2, trial, f2, p2)
            if best_local:
                stops, exons, frame, prot = best_local[0], best_local[1], best_local[2], best_local[3]
                fixes += 1
                improved = True
                if stops == 0:
                    return exons, frame, prot, fixes
        if not improved:
            break
    return exons, frame, prot, fixes


# MAIN

def read_tsv(path: str) -> list[dict[str, str]]:
    with open(path) as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("species")
    ap.add_argument("--base", default=str(Path(__file__).resolve().parents[2]))   # project root
    ap.add_argument("--tag", default=None, help="locus_id prefix, e.g. Rhilal")
    ap.add_argument("--cand_dir", default=None, help="override annotation/candidates/<Species>")
    ap.add_argument("--out_dir", default=None, help="override annotation/finals/<Species>")
    ap.add_argument("--genome", default=None, help="override genome fasta path")
    ap.add_argument("--minlen", type=int, default=350, help="fragment floor (aa)")
    ap.add_argument("--ext3", type=int, default=300, help="3' stop-recovery window (nt)")
    ap.add_argument("--window", type=int, default=50, help="boundary reinvestigation window (nt)")
    ap.add_argument("--batch", type=int, default=100, help="intact loci per batch file")
    ap.add_argument("--render", default=None, help="print the per-exon render for one locus_id and exit")
    ap.add_argument("--limit", type=int, default=0, help="debug: only process N candidates")
    a = ap.parse_args()

    sp = a.species
    tag = a.tag or (sp.split("_")[0][:3].capitalize() + sp.split("_")[1][:3])
    cand_dir = a.cand_dir or f"{a.base}/annotation/candidates/{sp}"
    fin_dir = a.out_dir or f"{a.base}/annotation/finals/{sp}"
    gen_dir = f"{a.base}/data/raw/{sp}"
    os.makedirs(f"{fin_dir}/render", exist_ok=True)

    gfa = a.genome or next(
        (f"{gen_dir}/{x}" for x in sorted(os.listdir(gen_dir))
         if x.endswith((".fa", ".fna")) and not x.endswith(".fai")),
        None,
    )
    if not gfa or not os.path.exists(gfa + ".fai"):
        sys.exit(f"!! need genome fasta + .fai in {gen_dir}")
    g = Genome(gfa)

    # 1. Candidate -> model_id
        # mrna.bed (made by run_candidates.sh) is NOT standard BED6. Its columns are:
        #   scaffold, start, end, miniprot score, GFF attributes (ID=...), strand
        # A candidate is matched to models with EXACTLY the same span and strand.
        # If its rep_model is among those models it is used; otherwise the model with
        # the highest miniprot score (max(hits) compares the score first).
        # rep_model alone is never trusted: it can point to a model from another locus.
    bed: dict[tuple[str, int, int, str], list[tuple[int, str]]] = defaultdict(list)
    for ln in open(f"{cand_dir}/mrna.bed"):
        f = ln.rstrip("\n").split("\t")
        mid = f[4].split("ID=")[1].split(";")[0]
        bed[(f[0], int(f[1]), int(f[2]), f[5])].append((int(f[3]), mid))

    cands = read_tsv(f"{cand_dir}/{sp}_candidates.tsv")
    if a.limit:
        cands = cands[: a.limit]

    picked: list[dict[str, object]] = []
    for r in cands:
        key = (r["scaffold"], int(r["start"]), int(r["end"]), r["strand"])
        hits = bed.get(key, [])
        if not hits:
            picked.append({"row": r, "model": None})
            continue
        ids = {m for _s, m in hits}
        mid = r.get("rep_model") if r.get("rep_model") in ids else max(hits)[1]
        picked.append({"row": r, "model": mid})

    # CDS exons from selected models
    # GFF column 8 (index 7) is the phase: how many bases of this exon to skip
    # before the first complete codon.
    wanted = {p["model"] for p in picked if p["model"]}
    models: dict[str, dict[str, object]] = {}
    for ln in open(f"{cand_dir}/models_clean.gff"):
        if "\tCDS\t" not in ln:
            continue
        f = ln.rstrip("\n").split("\t")
        m = re.search(r"Parent=([^;]+)", f[8])
        if not m or m.group(1) not in wanted:
            continue
        d = models.setdefault(m.group(1), {"scaf": f[0], "strand": f[6], "cds": []})
        d["cds"].append((int(f[3]), int(f[4]), int(f[7]) if f[7] in ("0", "1", "2") else 0))

    # 3. Render every locus
    # The phase that matters is that of the FIRST coding exon:
    # lowest coordinate on '+', highest on '-'.
    def render_one(model_id: str) -> dict[str, object]:
        m = models[model_id]
        scaf, strand = m["scaf"], m["strand"]
        cds = sorted(m["cds"])
        ex_coding = coding_order([(s, e) for s, e, _p in cds], strand)
        phase = (cds[0][2] if strand == "+" else sorted(cds)[-1][2])
        exons, frame, prot, fixes = recut(g, scaf, ex_coding, strand, phase, a.window)
        stops = n_internal_stops(prot)
        ext = False
        if stops == 0:
            prot, ext = extend_3prime(g, scaf, exons, strand, frame, prot, a.ext3)
        sites = junction_sites(g, scaf, exons, strand)
        noncanon = sum(1 for d, ac in sites if not (d == "GT" and ac == "AG"))
        return {
            "scaf": scaf, "strand": strand, "exons": exons, "phase": phase, "frame": frame,
            "prot": prot, "stops": stops, "fixes": fixes, "ext3": ext,
            "sites": sites, "noncanon": noncanon, "n_exons": len(exons),
        }

    # Debug view: print exon by exon (DNA, protein, splice sites) for ONE locus,
    # using exactly the same steps as the batch run. Used to check a locus by eye.
    if a.render:
        target = a.render
        for p in picked:
            r = p["row"]
            lid = f"{tag}_V2R_{r['scaffold']}_{r['start']}"
            if lid != target and r["candidate_id"] != target:
                continue
            if not p["model"]:
                sys.exit(f"{lid}: no model")
            d = render_one(p["model"])
            print(f"== {lid}  model={p['model']}  {d['scaf']}:{r['start']}-{r['end']}({d['strand']})")
            print(f"   exons={d['n_exons']} phase={d['phase']} frame={d['frame']} "
                  f"recuts={d['fixes']} 3'ext={d['ext3']} internal_stops={d['stops']} "
                  f"non-canonical junctions={d['noncanon']}")
            base = spliced(g, d["scaf"], d["exons"], d["strand"], 0)[d["frame"]:]
            off = 0
            for i, (s, e) in enumerate(d["exons"]):
                nt = base[off : off + (e - s + 1)]
                print(f"\n  -- exon {i+1}  {d['scaf']}:{s}-{e}  ({e-s+1} nt)")
                print(f"     dna: {nt[:60]}{'...' if len(nt) > 60 else ''}")
                print(f"     aa : {translate(nt)[:40]}")
                if i < len(d["sites"]):
                    dn, ac = d["sites"][i]
                    ok = "OK" if (dn == "GT" and ac == "AG") else "NON-CANONICAL"
                    print(f"     intron {i+1}: donor={dn} acceptor={ac}  [{ok}]")
                off += e - s + 1
            print(f"\n  protein ({len(d['prot'].rstrip('*'))} aa):")
            pr = d["prot"]
            for i in range(0, len(pr), 60):
                print(f"    {i+1:5d} {pr[i:i+60]}")
            return
        sys.exit(f"locus {target} not found")

    # Classification (a proposal; triage_v2r.py decides):
    #   intact      no internal stop, ends in a stop, >= --minlen aa (350)
    #   fragment    no internal stop, but no final stop found or shorter than --minlen
    #   pseudogene  internal stop(s) left after all repairs
    # An intact protein without an M start is allowed here on purpose (see docstring).

    intact, frags, pseudo, audit, no_model = [], [], [], [], []
    for n, p in enumerate(picked, 1):
        r = p["row"]
        lid = f"{tag}_V2R_{r['scaffold']}_{r['start']}"
        members = f"['{r['candidate_id']}']"
        if not p["model"] or p["model"] not in models:
            no_model.append(r["candidate_id"])
            continue
        d = render_one(p["model"])
        prot = d["prot"]
        core = prot.rstrip("*")
        L = len(core)
        row = dict(
            locus_id=lid, scaffold=r["scaffold"], start=r["start"], end=r["end"],
            strand=r["strand"], model_id=p["model"], n_exons=d["n_exons"],
            protein_len=L, members_collapsed=members,
        )
        if d["stops"] == 0 and prot.endswith("*") and L >= a.minlen:
            recov = []
            if d["fixes"]:
                recov.append(f"boundary_recut x{d['fixes']}")
            if d["ext3"]:
                recov.append("3prime_stop_extension")
            if core[:1] != "M":
                recov.append("no_M_start (5' adjudicated downstream)")
            row["recovery"] = "; ".join(recov) or "none"
            intact.append((row, prot))
        elif d["stops"] == 0:
            why = []
            if not prot.endswith("*"):
                why.append(f"no in-frame stop within {a.ext3} nt downstream")
            if L < a.minlen:
                why.append(f"len {L} < {a.minlen}")
            row["category"] = "; ".join(why)
            frags.append((row, prot))
        else:
            first = core.index("*") + 1
            row["n_stops"] = d["stops"]
            row["lesion_evidence"] = (
                f"{d['stops']} disruptive stop(s) remain after iterative splice-site "
                f"reinvestigation (+/-{a.window} nt, {d['fixes']} recut(s) accepted); "
                f"first lesion at residue {first} of {L}"
            )
            pseudo.append((row, prot))
        audit.append(dict(
            locus_id=lid, candidate_id=r["candidate_id"], model_id=p["model"],
            scaffold=r["scaffold"], start=r["start"], end=r["end"], strand=r["strand"],
            n_exons=d["n_exons"], phase=d["phase"], frame_used=d["frame"],
            frame_shifted="yes" if d["frame"] != d["phase"] else "no",
            recuts=d["fixes"], ext3="yes" if d["ext3"] else "no",
            internal_stops=d["stops"], noncanonical_junctions=d["noncanon"],
            protein_len=L, m_start="yes" if core[:1] == "M" else "no",
            terminal_stop="yes" if prot.endswith("*") else "no",
            call=("intact" if (row.get("recovery") is not None)
                  else "fragment" if row.get("category") is not None else "pseudogene"),
        ))
        if n % 100 == 0:
            print(f"  ... {n}/{len(picked)}", file=sys.stderr, flush=True)

    # Output files copy the layout of the original annotation-skill output
    # (batches of 100, a members_collapsed column) so that triage_v2r.py and
    # finalize.py read skill runs and script runs the same way.
    # members_collapsed always holds one candidate here; the column is kept for that layout
    
    def dump(path: str, rows: list[tuple[dict, str]], cols: list[str]) -> None:
        with open(path + ".tsv", "w") as fh:
            fh.write("\t".join(cols) + "\n")
            for row, _ in rows:
                fh.write("\t".join(str(row.get(c, "")) for c in cols) + "\n")
        with open(path + ".faa", "w") as fh:
            for row, prot in rows:
                fh.write(f">{row['locus_id']}\n{prot}\n")

    icols = ["locus_id", "scaffold", "start", "end", "strand", "model_id",
             "n_exons", "protein_len", "recovery", "members_collapsed"]
    for bi in range(0, len(intact), a.batch):
        dump(f"{fin_dir}/{tag}_v2r_intact_confirmed_batch{bi // a.batch + 1}",
             intact[bi : bi + a.batch], icols)
    dump(f"{fin_dir}/v2r_fragments", frags,
         ["locus_id", "scaffold", "start", "end", "strand", "model_id",
          "category", "protein_len", "members_collapsed"])
    dump(f"{fin_dir}/v2r_pseudogenes_final", pseudo,
         ["locus_id", "scaffold", "start", "end", "strand", "model_id",
          "n_stops", "lesion_evidence", "protein_len", "members_collapsed"])

    acols = list(audit[0].keys()) if audit else []
    with open(f"{fin_dir}/render/render_summary.tsv", "w") as fh:
        fh.write("\t".join(acols) + "\n")
        for r in audit:
            fh.write("\t".join(str(r.get(c, "")) for c in acols) + "\n")

    print(f"== {sp} genome-direct render ==")
    print(f"  candidates rendered : {len(audit)}   (no model: {len(no_model)})")
    print(f"  intact              : {len(intact)}  "
          f"({sum(1 for r, _ in intact if r['recovery'] != 'none')} needed a recovery step)")
    print(f"  fragment            : {len(frags)}")
    print(f"  pseudogene          : {len(pseudo)}")
    print(f"  loci with >=1 non-canonical junction: "
          f"{sum(1 for r in audit if r['noncanonical_junctions'])}")
    print(f"  -> {fin_dir}/ (+ render/render_summary.tsv)")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
evo_04a_outgroups.py — collect the extra sequences that go into the gene tree.

Why this exists
    ANF + NCD3G + 7tm_3 is the architecture of ALL class C receptors, not only V2Rs.
    To show that the frozen proteins are V2Rs, the tree needs three kinds of anchors:

    1. human outgroups      reviewed (Swiss-Prot) CaSR, GPRC6A, T1R, mGluR, GABA-B.
                            Unambiguous identity.             config/outgroups.tsv
    2. squamate outgroups   the same families from the Thamnophis RefSeq proteome, so the
                            outgroups are not only on long human branches. Only records
                            with an exact product name (no "-like", no "LOW QUALITY").
                                                              config/outgroups_squamate.tsv
    3. reference V2Rs       known mouse V2Rs. Positive control: they must fall INSIDE the
                            V2R clade. They do not define the clade.
                                                              config/reference_v2r.tsv

Safety checks
    human outgroups     the downloaded record must be reviewed and carry the expected gene
                        name, otherwise the script stops.
    squamate outgroups  the record must exist and its product name must match, otherwise
                        the script stops.
    reference V2Rs      looked up by gene name; if none is found the script warns and goes
                        on (the tree is still valid without the positive control).

Outputs (evolution/04_gene_tree/)
    outgroups.faa              IDs OUT_<family>_<gene>_<Hsap|Thaele>
    references.faa             IDs REF_V2R_<gene>_<Mmus>
    tree_extra_sequences.tsv   id, role, family, gene, accession, source, length

Usage (needs internet for 1 and 3)
    python workflow/scripts/evo_04a_outgroups.py
"""
from __future__ import annotations

import argparse
import csv
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path

ENTRY_URL = "https://rest.uniprot.org/uniprotkb/{acc}.fasta"
SEARCH_URL = "https://rest.uniprot.org/uniprotkb/search?format=fasta&size=10&query={query}"


def read_tsv(path: Path) -> list[dict[str, str]]:
    with path.open() as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def parse_fasta(text: str) -> list[tuple[str, str]]:
    records: list[tuple[str, str]] = []
    for block in text.strip().split(">")[1:]:
        header, *lines = block.splitlines()
        records.append((header, "".join(line.strip() for line in lines)))
    return records


def fetch(url: str) -> str:
    with urllib.request.urlopen(url, timeout=60) as response:
        return response.read().decode()


def main() -> None:
    root = Path(__file__).resolve().parents[2]
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--base", type=Path, default=root)
    args = parser.parse_args()

    cfg = args.base / "evolution" / "config"
    out_dir = args.base / "evolution" / "04_gene_tree"
    out_dir.mkdir(parents=True, exist_ok=True)
    outgroups: list[tuple[str, str]] = []
    references: list[tuple[str, str]] = []
    table: list[dict[str, object]] = []

    def add(target: list[tuple[str, str]], seq_id: str, seq: str, role: str, family: str,
            gene: str, accession: str, source: str) -> None:
        target.append((seq_id, seq))
        table.append({"id": seq_id, "role": role, "family": family, "gene": gene,
                      "accession": accession, "source": source, "length": len(seq)})
        print(f"  {role:<18}{seq_id:<28}{accession:<16}{len(seq):>5} aa")

    # 1. human outgroups (Swiss-Prot, by accession, gene name verified)
    for row in read_tsv(cfg / "outgroups.tsv"):
        header, seq = parse_fasta(fetch(ENTRY_URL.format(acc=row["uniprot"])))[0]
        gene = re.search(r"GN=(\S+)", header)
        if not header.startswith("sp|") or gene is None or gene.group(1).upper() != row["gene"].upper():
            sys.exit(f"!! {row['uniprot']} is not reviewed {row['gene']}: {header}")
        add(outgroups, f"OUT_{row['family']}_{row['gene']}_Hsap", seq, "outgroup_human",
            row["family"], row["gene"], row["uniprot"], "UniProtKB/Swiss-Prot")

    # 2. squamate outgroups (local RefSeq proteome, by accession, product name verified)
    proteomes: dict[str, dict[str, tuple[str, str]]] = {}
    for row in read_tsv(cfg / "outgroups_squamate.tsv"):
        if row["source_file"] not in proteomes:
            path = args.base / row["source_file"]
            if not path.exists():
                sys.exit(f"!! proteome not found: {path}")
            proteomes[row["source_file"]] = {h.split()[0]: (h, s) for h, s in parse_fasta(path.read_text())}
        record = proteomes[row["source_file"]].get(row["accession"])
        if record is None or row["expected_product"] not in record[0] or "LOW QUALITY" in record[0]:
            sys.exit(f"!! {row['accession']} missing or not '{row['expected_product']}': {record[0] if record else 'not found'}")
        add(outgroups, f"OUT_{row['family']}_{row['gene']}_{row['species_code']}", record[1],
            "outgroup_squamate", row["family"], row["gene"], row["accession"], row["source_file"])

    # 3. reference V2Rs (UniProt, by gene name; reviewed entry preferred; optional)
    for row in read_tsv(cfg / "reference_v2r.tsv"):
        query = urllib.parse.quote(f"(gene_exact:{row['gene']}) AND (organism_id:{row['organism_id']})")
        try:
            hits = parse_fasta(fetch(SEARCH_URL.format(query=query)))
        except OSError as error:
            hits = []
            print(f"  WARNING: lookup failed for {row['gene']}: {error}")
        hits.sort(key=lambda record: (not record[0].startswith("sp|"), -len(record[1])))
        if not hits:
            print(f"  WARNING: no UniProt entry for reference V2R {row['gene']}; skipped")
            continue
        header, seq = hits[0]
        add(references, f"REF_V2R_{row['gene']}_{row['species_code']}", seq, "reference_v2r",
            "V2R", row["gene"], header.split("|")[1], "UniProtKB (" + ("reviewed" if header.startswith("sp|") else "unreviewed") + ")")

    (out_dir / "outgroups.faa").write_text("".join(f">{i}\n{s}\n" for i, s in outgroups))
    (out_dir / "references.faa").write_text("".join(f">{i}\n{s}\n" for i, s in references))
    with (out_dir / "tree_extra_sequences.tsv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(table[0]), delimiter="\t")
        writer.writeheader()
        writer.writerows(table)
    print(f"{len(outgroups)} outgroups, {len(references)} reference V2Rs -> {out_dir}")
    if not references:
        print("WARNING: no reference V2Rs; the tree has no positive control")


if __name__ == "__main__":
    main()

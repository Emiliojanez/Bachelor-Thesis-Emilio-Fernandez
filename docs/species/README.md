# Species

15 squamate species spanning Gekkota, Lacertoidea, Iguania, Anguimorpha and Serpentes, chosen to cover
a range of chemosensory ecologies (active foragers, ambushers, visual hunters, fossorial forms).
Machine-readable version: [`species.tsv`](species.tsv). Topology: [`species.nwk`](species.nwk).
Per-species V2R counts: [`results/v2r_counts.tsv`](../../results/v2r_counts.tsv).

| Species | Clade | Ecology | Assembly | Level | N50 (Mb) | Method | Status |
|---|---|---|---|---|---:|---|---|
| *Eublepharis macularius* | Gekkota | nocturnal ground forager | [GCF_028583425.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCF_028583425.1/) | chromosome | 145.6 | pipeline | final |
| *Correlophus ciliatus* | Gekkota | arboreal sit-and-wait | [GCA_040207535.2](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_040207535.2/) | chromosome | 109.2 | pipeline | pending |
| *Salvator merianae* | Lacertoidea | active forager | GCA_003586115 (version to verify) | scaffold | 55.4 | pipeline | excluded |
| *Podarcis muralis* | Lacertoidea | active forager | [GCF_964188315.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCF_964188315.1/) | chromosome | 92.0 | pipeline | final |
| *Rhineura floridana* | Lacertoidea (Amphisbaenia) | fossorial | [GCF_030035675.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCF_030035675.1/) | chromosome | 188.7 | pipeline | final |
| *Anolis carolinensis* | Iguania | visual ambush | [GCF_035594765.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCF_035594765.1/) | chromosome | 289.0 | full-manual | final |
| *Pogona vitticeps* | Iguania | visual, omnivore | [GCF_051106095.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCF_051106095.1/) | chromosome | 266.2 | full-manual | in progress |
| *Furcifer pardalis* | Iguania | visual ambush | [GCA_030440675.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_030440675.1/) | chromosome | 184.7 | full-manual | final |
| *Varanus komodoensis* | Anguimorpha | active forager | [GCF_004798865.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCF_004798865.1/) | scaffold | 23.8 | pipeline | pending |
| *Heloderma suspectum* | Anguimorpha | active forager | [GCF_057233095.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCF_057233095.1/) | chromosome | 316.6 | pipeline | pending |
| *Rhinotyphlops lalandei* | Serpentes (Scolecophidia) | blind fossorial | [GCA_057127545.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_057127545.1/) | chromosome | 236.8 | pipeline | final |
| *Liasis olivaceus* | Serpentes (Henophidia) | nocturnal ambush | [GCA_057929265.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_057929265.1/) | chromosome | 203.8 | pipeline | in progress |
| *Crotalus adamanteus* | Serpentes (Caenophidia) | ambush, chemo-tracking | [GCA_039797435.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_039797435.1/) | chromosome | 208.9 | pipeline | final |
| *Naja naja* | Serpentes (Caenophidia) | active forager | [GCA_009733165.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_009733165.1/) | chromosome | 224.1 | pipeline | final |
| *Thamnophis elegans* | Serpentes (Caenophidia) | active forager | [GCF_009769535.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCF_009769535.1/) | chromosome | 100.9 | full-manual | final |

**Method:** `pipeline` = mmseqs2 + miniprot candidates -> annotation skill -> deterministic triage -> manual
curation of the worklist -> `finalize.py`. `full-manual` = every candidate curated by hand.
Both report intact genes under the same criteria (no internal stop; length and missing start codon are
flags, not exclusions). See [`docs/decisions_log.md`](../decisions_log.md).

## Notes

- ***Salvator merianae* is excluded**: the 2018 scaffold-level assembly fragments the V2R array across
  small scaffolds, so the count would reflect the assembly, not the genome. A newer assembly would allow
  it back in. The accession version (.1 vs .2) still needs checking against the WGS prefix QVOM02.
- ***Naja naja* is a lower bound**: about 30% of its V2R candidates sit on unplaced scaffolds.
- ***Varanus komodoensis*** has the most fragmented assembly in the set (N50 23.8 Mb, 1,411 sequences);
  keep that in mind when its count comes in.
- **Changes from the May plan:** the outgroups (turtles, crocodilians, *Sphenodon*, *Gallus*) and
  *Gekko japonicus* were dropped and the scope narrowed to Squamata; *Python bivittatus* was replaced by
  *Liasis olivaceus*.

## Tree

`species.nwk` is a **topology only** (no branch lengths), for ordering figures and as a starting point
for comparative analyses. Before any phylogenetic comparative method, replace it with a time-calibrated
tree (e.g. pruned from TimeTree or a published squamate phylogeny).

- Lacertoidea: *Rhineura* (Amphisbaenia) is placed sister to *Podarcis* (Lacertidae), the well-supported
  "Lacertibaenia" grouping; the May tree had it sister to *Salvator*, which was wrong.
- Toxicofera: the arrangement Iguania + (Anguimorpha + Serpentes) is kept from the May tree. The
  relationships among these three clades are a known contested node; check the current literature before
  relying on it.

! Claude generated markdown based on the preliminary list (can contain inconsistencies and unupdated entries for now)

# Species table — final list

22 reptiles sampled along two axes: **phylogenetic position** and **chemosensory reliance** (high → low → VNO-lost). Canonical machine-readable version: `data/metadata/species.tsv`. Phylogenetic tree: `data/metadata/species.nwk`.

## Why these species

### Snakes (5) — high-reliance anchor + within-snake diversity

| Species | Family | Role | Genome |
|---|---|---|---|
| *Rhinotyphlops lalandei* | Typhlopidae (Scolecophidia) | Near-basal snake, fossorial, near-eyeless, ant/termite specialist. Substitutes for *Indotyphlops braminus* (whose only public deposit is raw reads, and which is triploid parthenogenetic — confounded for selection tests). | Verify |
| *Python bivittatus* | Pythonidae (Henophidia) | Basal henophidian; long-standing snake reference; V2R prior work | Annotated |
| *Crotalus adamanteus* | Viperidae (Caenophidia) | Pit-viper; tests whether sensory redundancy (heat + chemo) reduces V1R/V2R. Substitutes for *C. atrox* (no public assembly). | Verify |
| *Naja naja* | Elapidae (Colubroidea) | Active forager; well-annotated | Annotated |
| *Thamnophis elegans* | Colubridae (Colubroidea) | Chemosensation research model | Annotated |

### Lizards (8) — gradient from high-chemo active forager to visual specialist

| Species | Family | Position on gradient | Genome |
|---|---|---|---|
| *Varanus komodoensis* | Varanidae | High; active-forager anchor | Annotated |
| *Salvator merianae* | Teiidae | High; independent active-forager lineage | Verify |
| *Heloderma suspectum* | Helodermatidae | High; ambusher (dissociates foraging mode from chemo reliance) | Verify |
| *Gekko japonicus* | Gekkonidae | Mid; Gekkota anchor | Annotated |
| *Eublepharis macularius* | Eublepharidae | Mid; independent Gekkota | Verify |
| *Podarcis muralis* | Lacertidae | Mid; Lacertidae anchor | Annotated |
| *Pogona vitticeps* | Agamidae | Mid; Iguania mid-reliance | Annotated |
| *Anolis carolinensis* | Dactyloidae | Low-mid; **HMM seed reference** | Annotated |
| *Furcifer pardalis* | Chamaeleonidae | Low; chameleon visual specialist | Verify |

### Outgroups and VNO-loss references (6)

| Species | Clade | Role | Genome |
|---|---|---|---|
| *Sphenodon punctatus* | Rhynchocephalia | Sister to all squamates; polarizes ancestral Lepidosauria | Annotated |
| *Chrysemys picta* | Testudines (Emydidae) | Reduced VNO | Annotated |
| *Pelodiscus sinensis* | Testudines (Trionychidae) | Deep cryptodire, reduced VNO | Annotated |
| *Gopherus evgoodei* | Testudines (Testudinidae) | Terrestrial tortoise | Verify |
| *Alligator mississippiensis* | Crocodylia | VNO-loss negative control; expected TRPC2 pseudogenization | Annotated |
| *Crocodylus porosus* | Crocodylia | Independent crocodilian; confirms VNO loss is ancestral | Annotated |
| *Gallus gallus* | Aves | VNO-loss outgroup within Archosauria; textbook TRPC2 pseudogenization. Tests whether archosaur VNO loss is shared between birds and crocs. | Annotated |

### Stretch (1)

| Species | Family | Why | Genome |
|---|---|---|---|
| *Rhineura floridana* | Rhineuridae (Amphisbaenia) | Convergent fossorial chemosensory specialist *outside* snakes — strongest convergence test in the dataset, if genome quality holds | Verify |

## Verification checklist (week 1)

For each species, confirm on NCBI Assembly:

- [ ] Assembly available (RefSeq or GenBank)
- [ ] Annotation available (GFF/GTF) — note if absent; HMM mining is the fallback
- [ ] N50 ≥ 1 Mb
- [ ] BUSCO sauropsida_odb10 ≥ 85% if reported

## Substitution rules

| Failed species | Substitute (in priority order) |
|---|---|
| *Rhinotyphlops lalandei* | Any other published Scolecophidia (verify on NCBI/DNAZoo) |
| *Crotalus adamanteus* | *Crotalus viridis*, *Crotalus tigris*, *Protobothrops mucrosquamatus* (pit-viper role) |
| *Furcifer pardalis* | *Chamaeleo calyptratus* |
| *Gopherus evgoodei* | *Trachemys scripta* |
| *Rhineura floridana* | Drop (stretch species) |

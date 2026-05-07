# Species table

Starter list — ~20 reptiles spanning the chemosensory reliance gradient. **Verify each genome + annotation on NCBI before locking in.** Anything marked "verify" in the Notes column is a known risk.

The canonical machine-readable version lives at `data/metadata/species.tsv`.

| Group | Species | Common name | Reliance (initial) | Genome status (verify) | Notes |
|---|---|---|---|---|---|
| Snake (Colubridae) | *Thamnophis elegans* | Western terrestrial garter snake | High | Annotated | Strong literature on chemosensation |
| Snake (Pythonidae) | *Python bivittatus* | Burmese python | High | Annotated | Reference for V2R prior work |
| Snake (Viperidae) | *Crotalus tigris* / *C. atrox* | Rattlesnake | High | Verify | Heat + chemo |
| Snake (Elapidae) | *Naja naja* | Indian cobra | High | Annotated | |
| Snake (Colubridae) | *Pantherophis guttatus* | Corn snake | High | Verify | |
| Lizard (Varanidae) | *Varanus komodoensis* | Komodo dragon | High | Annotated | Active forager |
| Lizard (Teiidae) | *Salvator merianae* | Black-and-white tegu | High | Verify | |
| Lizard (Helodermatidae) | *Heloderma suspectum* | Gila monster | High | Verify | |
| Lizard (Gekkonidae) | *Gekko japonicus* | Schlegel's gecko | Mid | Annotated | Nocturnal, chemo-using |
| Lizard (Eublepharidae) | *Eublepharis macularius* | Leopard gecko | Mid | Verify | |
| Lizard (Lacertidae) | *Podarcis muralis* | Common wall lizard | Mid | Annotated | |
| Lizard (Agamidae) | *Pogona vitticeps* | Bearded dragon | Mid | Annotated | |
| Lizard (Iguanidae) | *Anolis carolinensis* | Green anole | Low–Mid | Annotated (best reference) | Use as squamate reference |
| Lizard (Chamaeleonidae) | *Furcifer pardalis* | Panther chameleon | Low | Verify (limited) | Visual specialist |
| Tuatara | *Sphenodon punctatus* | Tuatara | Mid (literature gap) | Annotated | Unique outgroup |
| Turtle (Emydidae) | *Chrysemys picta* | Painted turtle | Low | Annotated | Reduced VNO |
| Turtle (Trionychidae) | *Pelodiscus sinensis* | Chinese softshell turtle | Low | Annotated | |
| Turtle (Testudinidae) | *Gopherus evgoodei* / *Chelonoidis abingdonii* | Tortoise | Low | Verify | |
| Crocodilian | *Alligator mississippiensis* | American alligator | Low (no VNO) | Annotated | Strong negative control |
| Crocodilian | *Crocodylus porosus* | Saltwater crocodile | Low (no VNO) | Annotated | |
| (Optional outgroup) | *Gallus gallus* | Chicken | None (VNO lost) | Annotated | Use only if comparative power needs it |

## Verification checklist (do this in week 1)

For each row above, confirm on NCBI Genome:
- [ ] Assembly available (RefSeq or GenBank)
- [ ] Annotation available (GFF/GTF) — **note if absent**, you'll fall back to HMM mining
- [ ] Assembly contiguity (N50 ≥ 1 Mb is acceptable for gene mining)
- [ ] BUSCO completeness if reported (≥85% sauropsida_odb10 desirable)

Drop species where two of the four fail. Replace with ecologically similar alternatives.

## Ecology coding (do this in week 1)

Score each species High / Mid / Low for chemosensory reliance using literature. Cite the source per species. This is your primary trait variable — get it right before any analysis.

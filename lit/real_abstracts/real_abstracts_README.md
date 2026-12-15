# Real-abstract external check: corpus and annotation

`real_abstracts.csv` holds 477 English journal abstracts (OpenAlex, 2010-2025) for the 24 battery chemistries.
Each chemistry has 20 abstracts except LMFP (17, because its candidate pool was exhausted). No chemistry has fewer than 10.
The abstracts were selected by a fixed lexical rule. No embedding, model score or performance figure was used for selection.

Columns: concept, openalex_id, doi, year, venue, title, abstract, n_words, app, level, query.

## Selection rule

The rule was written down before any result was inspected (`selection_rule.md`). Three later corrections are listed under "Changes after the first run".

1. OpenAlex `/works` with filters `type:article`, `language:en`, `has_abstract:true`, `publication_year:2010-2025` and `primary_location.source.type:journal`, plus `title.search:<query>`. The query is a boolean OR of the chemistry's common names (table below).
2. Candidates are taken in OpenAlex relevance order (`sort=relevance_score:desc`, cursor paging). At most 1000 candidates are scanned per chemistry.
3. The abstract is rebuilt from `abstract_inverted_index` by word position.
4. A work is kept only if all of the following hold:
   - (a) the abstract has at least 80 words;
   - (b) `chem_patterns_abstracts.classify(title, abstract)` returns exactly the target chemistry, so the target is named and none of the other 23 are;
   - (c) it has a DOI that has not been kept before; a duplicate normalised title also counts as a duplicate;
   - (d) the title or abstract contains a battery-context term (battery, accumulator, cathode, anode, energy storage, UltraBattery).
5. Scanning stops after the first 20 kept works.

Queries:

| concept | query |
|---|---|
| VRLA | "valve-regulated lead-acid" OR "valve regulated lead acid" OR VRLA |
| PbC | "lead-carbon" OR "lead carbon" OR UltraBattery |
| NiCd | "nickel-cadmium" OR "Ni-Cd" OR NiCd |
| NiMH | "nickel-metal hydride" OR "nickel metal hydride" OR "Ni-MH" OR NiMH |
| NiFe | "nickel-iron battery" OR "nickel-iron batteries" OR "Ni-Fe battery" OR "Ni-Fe batteries" OR "iron-nickel battery" |
| NiZn | "nickel-zinc battery" OR "nickel-zinc batteries" OR "Ni-Zn battery" OR "Ni-Zn batteries" OR "zinc-nickel battery" |
| ZnAir | "zinc-air" OR "Zn-air" |
| ZEBRA | "sodium-nickel chloride" OR "sodium nickel chloride" OR "ZEBRA battery" OR "sodium metal halide" |
| NaS | "sodium-sulfur battery" OR "sodium-sulfur batteries" OR "sodium sulphur battery" OR "Na-S battery" OR "Na-S batteries" |
| NaIon | "sodium-ion battery" OR "sodium-ion batteries" OR "Na-ion battery" OR "Na-ion batteries" |
| VRFB | "vanadium redox flow" OR "all-vanadium" OR VRFB |
| ZnBr | "zinc-bromine" OR "zinc bromine" OR "Zn-Br" |
| LiPo | "lithium polymer battery" OR "lithium-polymer battery" OR "lithium polymer batteries" OR "lithium-ion polymer" OR "Li-polymer" OR LiPo |
| LFP | LiFePO4 OR "lithium iron phosphate" |
| LMFP | "lithium manganese iron phosphate" OR "manganese iron phosphate" OR LMFP OR LiMnFePO4 OR LiMn1-xFexPO4 |
| LMO | LiMn2O4 OR "lithium manganese oxide" OR "spinel lithium manganese" |
| LCO | LiCoO2 OR "lithium cobalt oxide" |
| NMC | NMC OR NCM OR "nickel manganese cobalt" OR "nickel cobalt manganese" OR LiNi1/3Co1/3Mn1/3O2 |
| NMC811 | NMC811 OR NCM811 OR "Ni-rich NCM" OR "Ni-rich NMC" OR "nickel-rich NMC" OR "nickel-rich NCM" OR "high-nickel NCM" OR LiNi0.8Co0.1Mn0.1O2 |
| NCA | NCA OR "nickel cobalt aluminum" OR "nickel cobalt aluminium" OR LiNi0.8Co0.15Al0.05O2 |
| LTO | Li4Ti5O12 OR "lithium titanate" |
| SiAnode | "silicon anode" OR "silicon anodes" OR "Si anode" OR "Si anodes" OR "silicon-based anode" OR "silicon negative electrode" |
| LiS | "lithium-sulfur" OR "lithium sulfur" OR "Li-S battery" OR "Li-S batteries" OR "lithium sulphur" |
| SSB | "all-solid-state battery" OR "all-solid-state batteries" OR "solid-state lithium battery" OR "solid-state battery" OR "solid-state batteries" |

## Disambiguation rules

The patterns are in `chem_patterns_abstracts.py`, adapted from the patent-filter `chem_patterns.py`. Every one of the 24 keys has patterns; NMC811 is derived from NMC (rule 1 below).

1. NMC and NMC811 form a hierarchy. A text that names NMC/NCM (acronym, spelled-out name or LiNi..Co..Mn formula) together with a high-Ni marker counts as NMC811. High-Ni markers are an 811/9xx grade, 8:1:1, a Ni0.8-0.9 formula, or high-nickel/nickel-rich/Ni-rich. A text without a high-Ni marker counts as NMC. A text that also names an explicit low/mid grade (111/333/442/523/532/622) next to a high-Ni marker names both, so it is excluded from both classes. The NMC parent class is therefore NMC without high-Ni.
2. All other pairs require strict exclusivity: VRLA vs PbC, NaS vs NaIon, LFP vs LMFP, LMO vs LMFP, LiPo vs any cathode chemistry, SiAnode vs any Li-ion chemistry, and SSB vs LiS/SiAnode. An LMFP abstract that cites LiFePO4 as a comparison is rejected. LMFP formulas (LiMn1-xFexPO4) do not match the LFP patterns.
3. Generic names never count as a chemistry: "lithium-ion", "Li-ion" and "lead-acid" name no chemistry. A VRLA or PbC abstract that says "lead-acid" therefore passes.
4. NaS uses "sodium-sulfur/sulphur", "Na-S" or "NAS". The patent version used "sodium sulf*", which wrongly caught sodium sulfate and sodium sulfide additives.
5. Ambiguous short acronyms are matched case-sensitively: AGM, NAS, SIB, PbC, VRB. Unambiguous chemistry acronyms are matched case-insensitively so that title-case forms such as "Nmc" are caught: NMC/NCM, NCA, LFP, LMFP, LMO, LCO, LTO, VRLA, VRFB, (A)SSB.

## Changes after the first run

All three changes are mechanical and apply to every chemistry; none uses performance or embedding information.

1. Unicode normalisation in `classify()`: Unicode dashes become "-", Unicode spaces become " ", and subscript digits become ASCII digits. Journal titles write "Li–S", "zinc–air" and "LiMn₂O₄", which the ASCII hyphen class missed. As a result, real target mentions were rejected and some other-chemistry mentions escaped the exclusivity check.
2. Criterion (d), battery context. Without it, the first run kept non-battery papers: NiCd query hits on Ni-Cd ferrites, a NiCd intermetallic and a Ni-Cd-S dye adsorbent, and an LMFP hit on a Mars Mn-Fe phosphate nodule paper.
3. Unambiguous chemistry acronyms became case-insensitive (rule 5 above). Before this change, an LMFP paper titled "...Ni-Rich Nmc..." passed exclusivity.

## Counts per chemistry

total_hits is the size of the OpenAlex pool after filters. scanned is the number of candidates examined until 20 were kept or the pool ran out. The remaining columns are rejection reasons, in the order the criteria are applied.

| concept | total_hits | scanned | short | not_target | not_exclusive | no_battery_context | no_doi | dup | kept |
|---|---|---|---|---|---|---|---|---|---|
| VRLA | 80 | 24 | 2 | 0 | 0 | 0 | 2 | 0 | 20 |
| PbC | 50 | 29 | 8 | 1 | 0 | 0 | 0 | 0 | 20 |
| NiCd | 234 | 53 | 10 | 12 | 2 | 8 | 1 | 0 | 20 |
| NiMH | 326 | 22 | 1 | 0 | 1 | 0 | 0 | 0 | 20 |
| NiFe | 41 | 26 | 5 | 1 | 0 | 0 | 0 | 0 | 20 |
| NiZn | 95 | 25 | 3 | 1 | 1 | 0 | 0 | 0 | 20 |
| ZnAir | 2792 | 31 | 10 | 0 | 1 | 0 | 0 | 0 | 20 |
| ZEBRA | 27 | 26 | 1 | 0 | 5 | 0 | 0 | 0 | 20 |
| NaS | 353 | 31 | 3 | 0 | 7 | 0 | 0 | 1 | 20 |
| NaIon | 7022 | 28 | 5 | 0 | 2 | 0 | 0 | 1 | 20 |
| VRFB | 1099 | 24 | 4 | 0 | 0 | 0 | 0 | 0 | 20 |
| ZnBr | 101 | 25 | 5 | 0 | 0 | 0 | 0 | 0 | 20 |
| LiPo | 446 | 33 | 5 | 0 | 7 | 0 | 1 | 0 | 20 |
| LFP | 2424 | 27 | 4 | 0 | 2 | 1 | 0 | 0 | 20 |
| LMFP | 42 | 42 | 4 | 1 | 17 | 3 | 0 | 0 | 17 |
| LMO | 894 | 44 | 7 | 5 | 4 | 8 | 0 | 0 | 20 |
| LCO | 1137 | 45 | 7 | 5 | 4 | 9 | 0 | 0 | 20 |
| NMC | 1432 | 31 | 1 | 0 | 6 | 3 | 0 | 1 | 20 |
| NMC811 | 576 | 44 | 14 | 7 | 2 | 1 | 0 | 0 | 20 |
| NCA | 592 | 43 | 17 | 2 | 3 | 1 | 0 | 0 | 20 |
| LTO | 1077 | 70 | 27 | 11 | 4 | 8 | 0 | 0 | 20 |
| SiAnode | 1114 | 26 | 1 | 0 | 5 | 0 | 0 | 0 | 20 |
| LiS | 7026 | 25 | 5 | 0 | 0 | 0 | 0 | 0 | 20 |
| SSB | 2875 | 32 | 7 | 0 | 5 | 0 | 0 | 0 | 20 |

Total kept: 477. Duplicate DOIs: 0. Abstract length: median 167 words (range 80-466). Years: 2010-2025.

Points to note:
- LMFP has 17 abstracts: all 42 candidates in the pool were scanned. 17 candidates failed exclusivity because they also named another of the 24 chemistries.
- NaS is dominated by room-temperature Na-S research. 19 of 20 abstracts mention room temperature; the high-temperature, NGK-type NaS technology is barely represented under this query.
- All 20 NMC abstracts concern LiNi1/3Co1/3Mn1/3O2 (NMC111), because that formula ranks highest for the parent query. All NMC811 abstracts name the LiNi0.8Co0.1Mn0.1O2 formula.
- After filtering, the NiCd pool is mostly recycling and modelling papers.

## Annotation

Every kept abstract was labelled by Claude through the Anthropic API (model `claude-sonnet-5-5`, anthropic SDK 2.18.0; temperature was not set because the model does not accept it). The deterministic keyword fallback was not needed. The prompt and codebook are in `annotate_abstracts.py`.

- **app**: CE, EV, GRID, UPS, TOOLS or unspecified. Generic motivation phrases count as unspecified. When several applications are listed only as motivation, the first one listed is used; an actual test case takes precedence.
- **level**: material, cell, system/pack or review/other. Recycling, LCA and economics papers go to review/other.

The first pass used `max_tokens=60`. For 47 of 477 abstracts the model wrote its reasoning before the JSON and was cut off. Only those 47 were re-run with `max_tokens=400`, parsing the last JSON object in the reply; the prompt was unchanged.

Label distribution: app {'unspecified': 349, 'GRID': 60, 'EV': 39, 'CE': 26, 'UPS': 3}; level {'material': 214, 'cell': 126, 'review/other': 117, 'system/pack': 20}.
TOOLS never occurs and UPS occurs 3 times. Most materials-level abstracts state no application, so app is mainly informative for the lead-acid, nickel, flow and sodium chemistries and for LiPo.

app by chemistry:

| concept | CE | EV | GRID | UPS | unspecified |
|---|---|---|---|---|---|
| VRLA | 0 | 5 | 2 | 2 | 11 |
| PbC | 0 | 4 | 4 | 0 | 12 |
| NiCd | 1 | 1 | 0 | 0 | 18 |
| NiMH | 0 | 3 | 1 | 0 | 16 |
| NiFe | 7 | 0 | 7 | 0 | 6 |
| NiZn | 1 | 1 | 2 | 0 | 16 |
| ZnAir | 4 | 1 | 1 | 0 | 14 |
| ZEBRA | 0 | 0 | 7 | 1 | 12 |
| NaS | 0 | 0 | 6 | 0 | 14 |
| NaIon | 1 | 0 | 12 | 0 | 7 |
| VRFB | 0 | 0 | 5 | 0 | 15 |
| ZnBr | 3 | 0 | 6 | 0 | 11 |
| LiPo | 2 | 8 | 1 | 0 | 9 |
| LFP | 1 | 5 | 2 | 0 | 12 |
| LMFP | 0 | 1 | 0 | 0 | 16 |
| LMO | 0 | 2 | 1 | 0 | 17 |
| LCO | 1 | 0 | 0 | 0 | 19 |
| NMC | 0 | 2 | 0 | 0 | 18 |
| NMC811 | 0 | 2 | 1 | 0 | 17 |
| NCA | 0 | 2 | 0 | 0 | 18 |
| LTO | 0 | 1 | 1 | 0 | 18 |
| SiAnode | 2 | 0 | 0 | 0 | 18 |
| LiS | 2 | 0 | 1 | 0 | 17 |
| SSB | 1 | 1 | 0 | 0 | 18 |

level by chemistry:

| concept | cell | material | review/other | system/pack |
|---|---|---|---|---|
| VRLA | 8 | 7 | 1 | 4 |
| PbC | 1 | 13 | 1 | 5 |
| NiCd | 11 | 1 | 8 | 0 |
| NiMH | 6 | 0 | 14 | 0 |
| NiFe | 6 | 11 | 3 | 0 |
| NiZn | 4 | 14 | 2 | 0 |
| ZnAir | 6 | 4 | 10 | 0 |
| ZEBRA | 13 | 2 | 1 | 4 |
| NaS | 5 | 10 | 5 | 0 |
| NaIon | 1 | 2 | 17 | 0 |
| VRFB | 11 | 3 | 6 | 0 |
| ZnBr | 10 | 8 | 2 | 0 |
| LiPo | 13 | 0 | 1 | 6 |
| LFP | 4 | 6 | 9 | 1 |
| LMFP | 3 | 11 | 3 | 0 |
| LMO | 4 | 13 | 3 | 0 |
| LCO | 2 | 15 | 3 | 0 |
| NMC | 1 | 18 | 1 | 0 |
| NMC811 | 5 | 14 | 1 | 0 |
| NCA | 2 | 17 | 1 | 0 |
| LTO | 0 | 19 | 1 | 0 |
| SiAnode | 1 | 13 | 6 | 0 |
| LiS | 3 | 7 | 10 | 0 |
| SSB | 6 | 6 | 8 | 0 |

### Hand check

30 abstracts were drawn at random (`pandas.sample(30, random_state=2026)`) and labelled independently against the same codebook. The result is in `handcheck_sample.csv`.
- app agreed on 30/30.
- level agreed on 30/30. Three level decisions were borderline: a 3D-printed full Ni-Fe device (cell vs material), a Li-S liquid-cathode cell configuration (cell vs material), and an NCA slurry formulation (material vs cell). The model's choice was accepted in each.
- Three EV labels follow the first-listed-motivation rule.
- With n=30, the 95% lower confidence bound on agreement is about 0.88. Agreement on borderline level cases is the weakest part of the labelling.

## Files

- `harvest_openalex.py`: OpenAlex harvest (needs the `OPENALEX_API_KEY` environment variable).
- `chem_patterns_abstracts.py`: chemistry patterns and `classify()`; run it directly for the self-tests.
- `annotate_abstracts.py`: Claude annotation (needs the `ANTROPHIC_API_KEY` environment variable; responses cached in `annotations_raw.jsonl`).
- `real_abstracts_selection_counts.csv`: per-chemistry counts.
- `selection_rule.md`: the rule as written before retrieval.
- `handcheck_sample.csv`: the 30-item hand check.

# Selection rule (fixed 2026-12-15 before any OpenAlex result was inspected)

Source: OpenAlex /works, API key, no mailto.
Filters: type:article, language:en, has_abstract:true, publication_year:2010-2025,
primary_location.source.type:journal, title.search:<chemistry query> (boolean OR of common names).
Order: OpenAlex relevance (sort=relevance_score:desc), cursor paging, at most 1000 candidates scanned per chemistry.
Abstract: reconstructed from abstract_inverted_index (word positions).
Keep a work iff
 (a) abstract >= 80 whitespace tokens;
 (b) chem_patterns_abstracts.classify(title, abstract) returns exactly {target} (target named, none of the other 23 named);
 (c) DOI present and not already kept (lower-cased DOI; also normalised-title duplicates dropped);
Stop at the first 20 kept per chemistry. No embedding, model score or performance number is used.
Hierarchy rule NMC/NMC811: a text naming NMC/NCM (acronym, name or formula) plus a high-Ni marker
(811/9xx grade, 8:1:1, Ni0.8-0.9 formula, high-nickel / nickel-rich / Ni-rich) is NMC811; it is NMC only if no
high-Ni marker; if an explicit low/mid grade (111/333/442/523/532/622) co-occurs with a high-Ni marker, both are
named and the text is excluded from both. All other pairs (VRLA vs PbC, NaS vs NaIon, LFP vs LMFP, LiPo vs any
cathode) are strict exclusivity. Generic 'lithium-ion' and generic 'lead-acid' name no chemistry.

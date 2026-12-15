# Auditing TRIZ trade-off parameters in text embeddings

Code and data for the paper *Auditing TRIZ trade-off parameters in text embeddings: a controlled study of battery technologies* (J. Abonyi, University of Pannonia). Release v2.0 corresponds to the submitted version of the paper.

The study tests whether text embeddings encode two TRIZ-type engineering parameters of battery chemistries, specific energy (A) and cycle-life robustness (B). Two language models (Gemini 2.5 Flash and Claude Sonnet 5.5) each write 684 short technology cards for 24 chemistries over a factorial grid (feasible applications × 3 duty profiles × 2 writing styles × 2 design emphases) with the parameter vocabulary blocked; a name-masked and a "properties stated" variant complete the corpora. Four encoders (gemini-embedding-001, gemini-embedding-2, all-mpnet-base-v2, Qwen3-Embedding-0.6B) embed the cards. Parameter axes from principal components, fold-pure supervised probes (leave one chemistry or one family out) and theory-anchored axes built from pole sentences are evaluated at the level of chemistries with shared label permutations, against family, context, name-only and TF–IDF baselines, three negative-control axes (valence, formality, colour), a joint test of trade-off preservation, a semantic leakage audit with a care-stripped corpus variant, and an external check on 477 real OpenAlex abstracts.

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/ComplexSystemsIntelligence/triz-embedding-axes/blob/main/triz_axes.ipynb)

## Contents

| Path | Content |
|---|---|
| `triz_axes.ipynb` | Reproduction notebook: implementation in readable cells, all statistics, figures and checks against the released results |
| `src/design.py`, `src/design24.py` | Chemistries, families, applications, duty profiles, styles, emphases, feasibility relation |
| `src/labels.py`, `src/labels24.py` | Ordinal labels A and B, binning rule, low-confidence chemistries |
| `src/anchors.py` | Pole sentences of the two TRIZ parameter axes |
| `src/generate_cards.py`, `src/generate_cards_explicit.py`, `src/gen24.py`, `src/regen24.py`, `src/leakage.py` | Card generation (Gemini, Claude), prompts, leakage filter, second pass for truncated or filtered cards |
| `src/mask_names.py`, `src/build_csv24.py` | Name masking and CSV export |
| `src/embed24.py` | The four encoders |
| `src/analysis24.py`, `src/run24.py`, `src/run24_resid.py`, `src/power24.py` | Analysis functions and the scripts that produce `results24/` |
| `src/rev24.py` | Revision analysis functions: shared permutations, fold-pure probes, baselines, label scenarios, joint trade-off statistics |
| `src/run_rev_probe.py`, `src/run_rev_tfidf.py` | Probes (LOCO, LOFO, raw and context-removed, equal concept weights, ridge grid) and baselines |
| `src/run_rev_axes.py`, `src/run_rev_valence.py` | TRIZ axes with exact and maxT p-values, family-centred concordance, scenarios, negative controls, leave-one-pair-out anchors, joint trade-off test; valence-orthogonalised axes |
| `src/run_rev_misc.py` | Design support, masking re-identification, subset stability with re-estimated adjustment, generator agreement, TF–IDF pole and probe terms |
| `src/strip_care.py`, `src/embed_stripped.py`, `src/run_rev_stripped.py` | Care-stripped corpus variant |
| `src/control_anchors.py`, `src/embed_controls.py` | Pole sentences and embeddings of the negative-control axes |
| `src/real_abstracts/`, `src/embed_real.py`, `src/run_rev_real.py` | OpenAlex harvest, annotation, embedding and analysis of the real abstracts |
| `src/leakage_audit/` | Semantic leakage audit (two LLM annotators, rubric, analysis) |
| `src/run_rev_screen.py` | Illustrative screening task |
| `src/make_outputs_rev.py`, `src/make_tables_rev.py`, `src/make_figs_rev.py` | LaTeX macros, tables and figures of the paper |
| `results_rev/` | All revision results (CSV/JSON), LaTeX macros and tables |
| `lit/leakage_audit/`, `lit/real_abstracts/`, `lit/gap_table.csv` | Audit report and codes; abstract selection rule, counts and annotation check; closest-work comparison |
| `data24/` | Cards (`cards24_<generator>_<corpus>.csv`, including the care-stripped variant), raw generation logs (`*.jsonl`), embeddings (`emb24_<encoder>.npz`: corpora, pole sentences, name-only sentences; `emb24ctl_*`: control poles; `emb24strip_*`: stripped cards; `emb24real_*`: real abstracts, raw and name-masked), and the index of the real abstracts (`real_abstracts.csv`; abstract text omitted for copyright, rebuild with `src/real_abstracts/harvest_openalex.py`) |
| `lit/` | Literature evidence for the labels (`battery_label_evidence_24.csv`) and notes |
| `results24/` | `summary24.csv`, `resid_probe24.csv`, `power24.csv`, `names24.csv`, `effects24.json`, LaTeX tables and macros |
| `figures/` | Figures of the paper |
| `ten_chemistry/` | The earlier ten-chemistry, single-generator analysis with its own notebook |

## Reproducing the results

```bash
pip install numpy pandas scipy scikit-learn matplotlib networkx
python src/run24.py; python src/run24_resid.py; python src/power24.py        # first analysis (results24/)
python src/run_rev_probe.py; python src/run_rev_tfidf.py; python src/run_rev_axes.py
python src/run_rev_valence.py; python src/run_rev_misc.py; python src/run_rev_stripped.py
python src/run_rev_real.py; python src/run_rev_screen.py                       # revision analyses (results_rev/)
python src/make_outputs_rev.py; python src/make_tables_rev.py; python src/make_figs_rev.py
```

or run `triz_axes.ipynb` locally or in Colab (about 70–90 minutes on a laptop CPU; every statistic uses 5,000 label permutations). Regenerating the corpora, embeddings or annotations needs `GEMINI_API_KEY`, an Anthropic key and an OpenAlex key; because generation is stochastic, regenerated cards differ from the released ones.

## Citation

See `CITATION.cff`.

## Funding

This work was supported by the National Research, Development and Innovation Office (NKFIH) of Hungary under grant ADVANCED_26 – 157695.

## License

Code: MIT. Data (cards, embeddings, results): CC BY 4.0.

# Recovering TRIZ trade-off parameters from text embeddings

Code and data for the paper *Recovering TRIZ trade-off parameters from text embeddings: a controlled study of battery technologies* (J. Abonyi, University of Pannonia).

The study tests whether text embeddings encode two TRIZ-type engineering parameters of battery chemistries, specific energy and cycle-life robustness. A language model writes 312 short technology cards over a factorial grid (10 chemistries × feasible applications × 3 duty profiles × 2 writing styles × 2 design emphases) with the parameter vocabulary blocked. Three encoders embed the cards, and three routes to a parameter axis (principal components, a leave-one-chemistry-out probe, and theory-anchored axes built from pole sentences) are evaluated with concept-level permutation tests.

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/ComplexSystemsIntelligence/triz-embedding-axes/blob/main/triz_axes.ipynb)

## Contents

| Path | Content |
|---|---|
| `triz_axes.ipynb` | Reproduction notebook: implementation in readable cells, all tables and figures with outputs |
| `src/design.py` | Concepts, applications, duty profiles, styles, emphases, feasibility relation |
| `src/labels.py` | Ordinal labels A and B and the binning rule |
| `src/anchors.py` | Pole sentences of the two TRIZ parameter axes |
| `src/generate_cards.py`, `src/generate_cards_explicit.py` | Card generation with Gemini 2.5 Flash and the leakage filter; explicit variant |
| `src/mask_names.py` | Name-masked corpus variant |
| `src/embed_cards.py` | Embedding with gemini-embedding-001, gemini-embedding-2 and all-mpnet-base-v2 |
| `src/analysis.py`, `src/run_all.py`, `src/extra.py` | Analysis functions and the scripts that produce `results/` |
| `data/` | Cards (`cards.csv`, `cards_masked.csv`, `cards_explicit.csv`), embeddings (`emb_*.npy`), pole-sentence embeddings (`anchors_*.npz`), label evidence (`battery_label_evidence.csv`) |
| `results/` | `summary.csv` (Table 2), `names_only.csv`, `adjusted_concept_effects.json`, `anchor_extra.json`, LaTeX table and macros |
| `figures/` | Figures 2–5 of the paper |

## Reproducing the results

```bash
pip install numpy pandas scipy scikit-learn matplotlib
python src/run_all.py      # all statistics, about 15-25 min on a laptop CPU (5,000 permutations each)
python src/extra.py        # pole terms and anchor-subset robustness
```

or run `triz_axes.ipynb` locally or in Colab. Regenerating the corpus and the embeddings needs a Gemini API key in `GEMINI_API_KEY` (`python src/generate_cards.py`, `python src/generate_cards_explicit.py`, `python src/embed_cards.py gemini001 gemini2 mpnet`, `python src/mask_names.py`); because generation is stochastic, regenerated cards differ from the released ones.

## Citation

See `CITATION.cff`.

## Funding

This work was supported by the National Research, Development and Innovation Office (NKFIH) of Hungary under grant ADVANCED_26 – 157695.

## License

Code: MIT. Data (cards, embeddings, results): CC BY 4.0.

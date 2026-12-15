"""Embed the real OpenAlex abstracts (title + abstract) and their name-masked versions -> data24/emb24real_<enc>.npz.

The released data24/real_abstracts.csv omits the abstract text (publisher copyright); rebuild it from the OpenAlex ids with
src/real_abstracts/harvest_openalex.py (OpenAlex API key) and src/real_abstracts/annotate_abstracts.py before re-embedding."""
import sys as _s, os as _o; _s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
import numpy as np, pandas as pd
import embed24 as E
from mask_names import RX
df = pd.read_csv("data24/real_abstracts.csv")
raw = (df.title.fillna("") + ". " + df.abstract.fillna("")).tolist()
masked = [RX.sub("battery", t) for t in raw]
pd.DataFrame({"concept": df.concept, "masked": masked}).to_csv("data24/real_abstracts_masked.csv", index=False)
for name in _s.argv[1:]:
    fn = getattr(E, name)
    np.savez(f"data24/emb24real_{name}.npz", raw=np.asarray(fn(raw), np.float32), masked=np.asarray(fn(masked), np.float32)); print(name, flush=True)

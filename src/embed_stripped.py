"""Embed the care-stripped controlled corpora -> data24/emb24strip_<enc>.npz (keys gemini, claude)."""
import sys as _s, os as _o; _s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
import numpy as np, pandas as pd
import embed24 as E
for name in _s.argv[1:]:
    fn = getattr(E, name); out = {}
    for gen in ["gemini", "claude"]:
        df = pd.read_csv(f"data24/cards24_{gen}_stripped.csv"); assert df.card_id.is_monotonic_increasing
        out[gen] = np.asarray(fn(df.text.tolist()), np.float32)
    np.savez(f"data24/emb24strip_{name}.npz", **out); print(name, flush=True)

"""Leave-one-concept-out probe on embeddings from which the context effects (app, duty, style, focus), estimated jointly with concept fixed effects, are removed."""
import sys as _s, os as _o; _s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
import numpy as np, pandas as pd
import analysis24 as A
from labels24 import LABELS
from design24 import FAMILY
RNG = np.random.default_rng(7); NP = 5000; rows = []
for gen in ["gemini", "claude"]:
    for corp in ["controlled", "masked", "explicit"]:
        df = pd.read_csv(f"data24/cards24_{gen}_{corp}.csv")
        C = pd.get_dummies(df.concept).values.astype(float)
        Ctx = pd.get_dummies(df[["app", "duty", "style", "focus"]], drop_first=True).values.astype(float)
        D = np.hstack([C, Ctx]); nC = C.shape[1]               # concept fixed effects + context (label-free), as Eq. (3)
        for enc in ["gemini001", "gemini2", "mpnet", "qwen3_06b"]:
            X = np.load(f"data24/emb24_{enc}.npz")[f"{gen}_{corp}"].astype(float)
            B = np.linalg.lstsq(D, X, rcond=None)[0]; Xr = X - Ctx @ B[nC:]   # remove only the context part
            row = dict(generator=gen, corpus=corp, encoder=enc)
            for t in "AB":
                lo = A.loco_test(Xr, df, LABELS, FAMILY, t, n=NP, rng=RNG)
                row.update({f"rloco{t}": lo["rho"], f"rloco{t}_p": lo["p"], f"rloco{t}_pw": lo["p_within"]})
            rows.append(row); print(gen, corp, enc, round(row["rlocoA"], 3), round(row["rlocoB"], 3), flush=True)
pd.DataFrame(rows).to_csv("results24/resid_probe24.csv", index=False)

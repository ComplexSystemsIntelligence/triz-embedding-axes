"""Detection rate of context-adjusted TRIZ parameter axes as a function of the number of concepts (random subsets)."""
import sys as _s, os as _o; _s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
import json, numpy as np, pandas as pd
from scipy.stats import rankdata
from labels24 import LABELS
EFF = json.load(open("results24/effects24.json"))
rng = np.random.default_rng(11); KS = [6, 8, 10, 12, 16, 20, 24]; NSUB, NPERM = 200, 999
def srho_batch(x, Y):
    rx = rankdata(x); rx = (rx - rx.mean()) / rx.std()
    RY = Y if Y.ndim == 2 and getattr(Y, "_ranked", False) else Y
    RY = (RY - RY.mean(1, keepdims=True)) / RY.std(1, keepdims=True)
    return (RY * rx).mean(1)
rows = []
for key, eff in EFF.items():
    gen, corp, enc, t = key.split("|")
    concepts = sorted(eff); m = np.array([eff[c] for c in concepts]); y = np.array([LABELS[c][0 if t == "A" else 1] for c in concepts], float)
    for k in KS:
        hits, rhos = 0, []
        for _ in range(NSUB if k < 24 else 1):
            idx = rng.choice(len(concepts), k, replace=False) if k < 24 else np.arange(24)
            yy = rankdata(y[idx])                      # ranks once; permuting ranks = ranking permutations
            if np.std(yy) == 0: continue
            obs = srho_batch(m[idx], yy[None, :])[0]
            perm = np.argsort(rng.random((NPERM, k)), axis=1); perm = yy[perm]
            null = srho_batch(m[idx], perm)
            p = (1 + (null >= obs).sum()) / (NPERM + 1); hits += p < 0.05; rhos.append(obs)
        n = NSUB if k < 24 else 1
        rows.append(dict(generator=gen, corpus=corp, encoder=enc, target=t, k=k, detect=hits / n, rho_med=np.median(rhos)))
pd.DataFrame(rows).to_csv("results24/power24.csv", index=False); print("ok", len(rows))

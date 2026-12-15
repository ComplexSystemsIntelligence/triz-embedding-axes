"""Fold-pure probes (LOCO, LOFO; raw and context-removed; unweighted and equal-concept weights; alpha grid) and baselines."""
import sys as _s, os as _o; _s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
import numpy as np, pandas as pd
from scipy.stats import spearmanr
import rev24 as R
rows, nulls = [], {}
def rec(setting, method, alpha, M, extra=None):
    for t in "AB":
        r = R.perm_test(M, R.Y[t]); d = dict(**setting, method=method, alpha=alpha, target=t,
            **{k: r[k] for k in ("rho", "conc", "mae", "p", "p_within", "null_mean")})
        if method.startswith("LOFO"):   # within held-out family rank agreement
            fam_r = []
            for f in R.FAMS:
                idx = [R.CI[c] for c in R.CONCEPTS if R.FAMILY[c] == f]
                if len(idx) >= 3 and np.std(R.Y[t][idx]) > 0: fam_r.append(f"{f}:{spearmanr(r['pred'][idx], R.Y[t][idx])[0]:.2f}")
            d["within_family"] = " ".join(fam_r)
        rows.append(d); nulls[(tuple(setting.values()), method, alpha, t)] = r["null"]
for gen in R.GENS:
    for corp in R.CORPORA:
        base = None
        for enc in R.ENCODERS:
            df, X = R.load(gen, corp, enc); st = dict(generator=gen, corpus=corp, encoder=enc)
            for adj in (False, True):
                for w in (False, True):
                    Ms = R.probe_M(X, df, R.LOCO, adjust=adj, weight=w)
                    for a, M in Ms.items(): rec(st, f"LOCO{'-adj' if adj else ''}{'-w' if w else ''}", a, M)
                Ms = R.probe_M(X, df, R.LOFO, adjust=adj, weight=True, alphas=[1000.0])
                rec(st, f"LOFO{'-adj' if adj else ''}-w", 1000.0, Ms[1000.0])
            names = np.load(f"data24/emb24_{enc}.npz")["names"].astype(float)
            for a, M in R.concept_level_M(names, R.LOCO).items(): rec(st, "names-only", a, M)
            print(gen, corp, enc, flush=True)
            pd.DataFrame(rows).to_csv("results_rev/probe_rev.csv", index=False)
        st = dict(generator=gen, corpus=corp, encoder="none")
        for a, M in R.probe_M(R.ctx_matrix(df), df, R.LOCO, adjust=False, weight=True).items(): rec(st, "context-only", a, M)
        rec(st, "family-only", 0.0, R.family_M())
        for a, M in R.tfidf_M(df, R.LOCO).items(): rec(st, "TF-IDF", a, M)
        pd.DataFrame(rows).to_csv("results_rev/probe_rev.csv", index=False)
np.savez_compressed("results_rev/probe_nulls.npz", **{"|".join(map(str, k[0])) + f"|{k[1]}|{k[2]}|{k[3]}": v for k, v in nulls.items()
                    if k[2] == 1000.0 and k[1] in ("LOCO-adj-w", "LOCO-w")})
print("done", len(rows))

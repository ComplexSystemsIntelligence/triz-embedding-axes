"""Re-run axes, fold-pure probe and TF-IDF on the care-stripped controlled corpora and compare with the controlled corpora."""
import sys as _s, os as _o; _s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
import numpy as np, pandas as pd
import rev24 as R
rows = []
for gen in R.GENS:
    dfs = pd.read_csv(f"data24/cards24_{gen}_stripped.csv"); dfc = pd.read_csv(f"data24/cards24_{gen}_controlled.csv")
    for corp, d in (("controlled", dfc), ("stripped", dfs)):
        M = R.tfidf_M(d, R.LOCO, alphas=(1.0,))[1.0]
        for t in "AB":
            r = R.perm_test(M, R.Y[t]); rows.append(dict(generator=gen, corpus=corp, encoder="none", method="TF-IDF", target=t, rho=r["rho"], p=r["p"], p_within=r["p_within"]))
    for enc in R.ENCODERS:
        E = np.load(f"data24/emb24_{enc}.npz")
        for corp, d, X in (("controlled", dfc, E[f"{gen}_controlled"].astype(float)), ("stripped", dfs, np.load(f"data24/emb24strip_{enc}.npz")[gen].astype(float))):
            M = R.probe_M(X, d, R.LOCO, adjust=True, weight=True, alphas=[1000.0])[1000.0]
            for t in "AB":
                r = R.perm_test(M, R.Y[t]); rows.append(dict(generator=gen, corpus=corp, encoder=enc, method="probe", target=t, rho=r["rho"], p=r["p"], p_within=r["p_within"]))
                s = R.axis_scores(X, E[f"{t}_high"].astype(float), E[f"{t}_low"].astype(float))
                for adj in (False, True):
                    m = R.effects(s, d, adj).reindex(R.CONCEPTS).values; rho, nul, nw = R.rho_perm(m, R.Y[t])
                    rows.append(dict(generator=gen, corpus=corp, encoder=enc, method="axis" + ("-adj" if adj else "-raw"), target=t, rho=rho,
                                     p=(1 + (nul >= rho - 1e-12).sum()) / (R.NP + 1), p_within=(1 + (nw >= rho - 1e-12).sum()) / (R.NP + 1)))
        print(gen, enc, flush=True)
d = pd.DataFrame(rows); d.to_csv("results_rev/stripped_rev.csv", index=False)
pd.set_option("display.width", 200)
print(d.groupby(["method", "target", "corpus"]).agg(med=("rho", "median"), sig=("p", lambda x: (x < .05).sum()), sigw=("p_within", lambda x: (x < .05).sum()), n=("rho", "size")).round(2).unstack("corpus"))

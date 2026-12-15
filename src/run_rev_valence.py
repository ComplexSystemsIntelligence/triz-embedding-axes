"""Valence sensitivity: anchored directions with the generic-valence control direction projected out, and
concept-level partial Spearman of axis effects with labels controlling for the valence-axis effects."""
import sys as _s, os as _o; _s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
import itertools, numpy as np, pandas as pd
from scipy.stats import spearmanr, rankdata
import rev24 as R
def unit(v): return v / np.linalg.norm(v)
def direction(hi, lo):
    hi = hi / np.linalg.norm(hi, axis=1, keepdims=True); lo = lo / np.linalg.norm(lo, axis=1, keepdims=True); return unit(hi.mean(0) - lo.mean(0))
def partial_rho(m, y, z):
    rm, ry, rz = (rankdata(v) for v in (m, y, z))
    res = lambda a: a - np.polyval(np.polyfit(rz, a, 1), rz)
    return np.corrcoef(res(rm), res(ry))[0, 1]
rows = []
for gen in R.GENS:
    for corp in R.CORPORA:
        for enc in R.ENCODERS:
            df, X = R.load(gen, corp, enc); E = np.load(f"data24/emb24_{enc}.npz"); C = np.load(f"data24/emb24ctl_{enc}.npz")
            U = X / np.linalg.norm(X, axis=1, keepdims=True)
            d = {t: direction(E[f"{t}_high"].astype(float), E[f"{t}_low"].astype(float)) for t in "AB"}
            v = direction(C["V_high"].astype(float), C["V_low"].astype(float))
            eff = lambda w: R.effects(U @ w, df).reindex(R.CONCEPTS).values
            mV = eff(v); e, eo = {}, {}
            for t in "AB":
                e[t] = eff(d[t]); eo[t] = eff(unit(d[t] - (d[t] @ v) * v))
                r, nul, nw = R.rho_perm(eo[t], R.Y[t]); pr = partial_rho(e[t], R.Y[t], mV)
                prn = np.array([partial_rho(e[t], R.Y[t][p], mV) for p in R.PERM[:2000]])
                rows.append(dict(generator=gen, corpus=corp, encoder=enc, target=t, rho_orth=r, p_orth=(1 + (nul >= r - 1e-12).sum()) / (R.NP + 1),
                                 pw_orth=(1 + (nw >= r - 1e-12).sum()) / (R.NP + 1), partial=pr, p_partial=(1 + (prn >= pr - 1e-12).sum()) / 2001))
            jo = R.joint_stats(eo["A"], eo["B"], R.YA, R.YB)
            nul = np.array([R.joint_stats(eo["A"], eo["B"], R.YA[p], R.YB[p])["joint"] for p in R.PERM[:1000]])
            for r_ in rows[-2:]:
                r_.update(joint_orth=jo["joint"], joint_orth_p=(1 + (nul >= jo["joint"] - 1e-12).sum()) / 1001,
                          rho_effAB_orth=spearmanr(eo["A"], eo["B"])[0], rec_tradeoff_orth=jo["rec_trade-off"])
            print(gen, corp, enc, flush=True)
pd.DataFrame(rows).to_csv("results_rev/valence_rev.csv", index=False)

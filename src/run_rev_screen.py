"""Illustrative screening task: for each application, keep candidates whose cycle-life class is >= 3 (>= 1000 cycles), rank them by
specific energy and shortlist three. Reference shortlist: literature labels (continuous representative values break ties).
Predicted shortlists use leave-one-chemistry-out predictions on the label scale (eligible if predicted B >= 2.5)."""
import sys as _s, os as _o; _s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
import numpy as np, pandas as pd
import rev24 as R
APPS = ["CE", "EV", "GRID", "TOOLS", "UPS"]; K = 3
cand = {a: [c for c in R.CONCEPTS if a in R.FEASIBLE[c]] for a in APPS}
def shortlist(predA, predB, cs, k=K, thr=2.5):
    el = [c for c in cs if predB[c] >= thr]
    return sorted(el, key=lambda c: -predA[c])[:k], el
refA = {c: R.REP[c][0] for c in R.CONCEPTS}; refB = {c: R.LABELS[c][1] for c in R.CONCEPTS}
REF = {a: shortlist(refA, refB, cand[a], thr=3) for a in APPS}
def score(pA, pB):
    out = []
    for a in APPS:
        s, el = shortlist(pA, pB, cand[a]); ref, rel = REF[a]
        prec = len(set(s) & set(ref)) / K
        viol = sum(R.LABELS[c][1] < 3 for c in s)
        best = max(refA[c] for c in rel); top = refA[s[0]] if s else 0
        out.append(dict(app=a, n_cand=len(cand[a]), n_elig_ref=len(rel), prec=prec, violations=viol, top_ok=bool(s) and s[0] == ref[0],
                        regret=(best - top) / best if s and R.LABELS[s[0]][1] >= 3 else 1.0))
    return out
rows = []
def add(meta, MA, MB):
    pA = dict(zip(R.CONCEPTS, MA @ R.YA)); pB = dict(zip(R.CONCEPTS, MB @ R.YB))
    for r in score(pA, pB): rows.append(dict(**meta, **r))
for gen in R.GENS:
    for corp in ["controlled", "masked"]:
        df0 = pd.read_csv(f"data24/cards24_{gen}_{corp}.csv")
        for enc in R.ENCODERS:
            df, X = R.load(gen, corp, enc)
            for adj in (False, True):
                M = R.probe_M(X, df, R.LOCO, adjust=adj, weight=True, alphas=[1000.0])[1000.0]
                add(dict(generator=gen, corpus=corp, encoder=enc, method="embedding" + (" (context removed)" if adj else "")), M, M)
            N = R.concept_level_M(np.load(f"data24/emb24_{enc}.npz")["names"].astype(float), R.LOCO, alphas=[1000.0])[1000.0]
            add(dict(generator=gen, corpus=corp, encoder=enc, method="names only"), N, N)
        M = R.probe_M(R.ctx_matrix(df0), df0, R.LOCO, adjust=False, weight=True, alphas=[10.0])[10.0]
        add(dict(generator=gen, corpus=corp, encoder="none", method="context only"), M, M)
        M = R.tfidf_M(df0, R.LOCO, alphas=(1.0,))[1.0]; add(dict(generator=gen, corpus=corp, encoder="none", method="TF-IDF"), M, M)
        F = R.family_M(); add(dict(generator=gen, corpus=corp, encoder="none", method="family only"), F, F)
        print(gen, corp, flush=True)
# random shortlists (expected precision) by simulation
rng = np.random.default_rng(3); rr = []
for _ in range(2000):
    pA = dict(zip(R.CONCEPTS, rng.random(24))); pB = dict(zip(R.CONCEPTS, rng.random(24) * 5)); rr += score(pA, pB)
rnd = pd.DataFrame(rr).groupby("app")[["prec", "violations", "regret"]].mean(); rnd.to_csv("results_rev/screen_random.csv")
d = pd.DataFrame(rows); d.to_csv("results_rev/screen_rev.csv", index=False)
pd.DataFrame([dict(app=a, candidates=" ".join(cand[a]), reference=" ".join(REF[a][0]), eligible=" ".join(REF[a][1])) for a in APPS]).to_csv("results_rev/screen_reference.csv", index=False)
print(pd.DataFrame([dict(app=a, ref=REF[a][0], el=len(REF[a][1]), n=len(cand[a])) for a in APPS]))
print(d.groupby(["method", "corpus"])[["prec", "violations", "regret"]].mean().round(2)); print(rnd.round(2))

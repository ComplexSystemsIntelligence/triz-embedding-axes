"""External check on real abstracts: fixed anchored axes (and negative-control valence axis), concept means and concept effects
adjusted for document level (material / cell / system / review), raw and name-masked text; concept-level permutation tests."""
import sys as _s, os as _o; _s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
import numpy as np, pandas as pd
from scipy.stats import spearmanr, rankdata
import rev24 as R
df = pd.read_csv("data24/real_abstracts.csv"); assert set(df.concept) == set(R.CONCEPTS)
rows = []
for enc in R.ENCODERS:
    E = np.load(f"data24/emb24_{enc}.npz"); Ctl = np.load(f"data24/emb24ctl_{enc}.npz"); Rr = np.load(f"data24/emb24real_{enc}.npz")
    for var in ("raw", "masked"):
        X = Rr[var].astype(float); assert len(X) == len(df)
        for ax in ("A", "B", "V"):
            src = Ctl if ax == "V" else E
            s = R.axis_scores(X, src[f"{ax}_high"].astype(float), src[f"{ax}_low"].astype(float))
            for adj in (False, True):
                m = R.A0.concept_effects(s, df, ["level"] if adj else []).reindex(R.CONCEPTS).values
                for t in ("A", "B"):
                    if ax in "AB" and ax != t: continue
                    for subset, cs in (("all", R.CONCEPTS), ("without NaS", [c for c in R.CONCEPTS if c != "NaS"])):
                        idx = [R.CI[c] for c in cs]; y = R.Y[t][idx]; mm = m[idx]; r = spearmanr(mm, y)[0]
                        if subset == "all": perms, pw = R.PERM, R.PERM_W
                        else:
                            rng = np.random.default_rng(1); perms = np.array([rng.permutation(len(cs)) for _ in range(5000)])
                            fam = {c: R.FAMILY[c] for c in cs}; pw = np.array([R.A0.restricted_perm(cs, fam, rng) for _ in range(5000)])
                        nul = R.spearman_rows(np.tile(mm, (len(perms), 1)), rankdata(y)[perms]); nw = R.spearman_rows(np.tile(mm, (len(pw), 1)), rankdata(y)[pw])
                        rows.append(dict(encoder=enc, text=var, axis=ax, target=t, adjusted=adj, subset=subset, n=len(cs), rho=r,
                                         p=(1 + (nul >= r - 1e-12).sum()) / (len(perms) + 1), p_within=(1 + (nw >= r - 1e-12).sum()) / (len(pw) + 1)))
    print(enc, flush=True)
d = pd.DataFrame(rows); d.to_csv("results_rev/real_rev.csv", index=False)
pd.set_option("display.width", 200)
print(d[(d.subset == "all")].pivot_table(index=["axis", "target", "text", "adjusted"], columns="encoder", values="rho").round(2))
print(d[(d.subset == "all")].pivot_table(index=["axis", "target", "text", "adjusted"], columns="encoder", values="p").round(3))
print(d[(d.subset == "without NaS") & (d.axis != "V")].pivot_table(index=["axis", "text", "adjusted"], columns="encoder", values="rho").round(2))
print(d[(d.subset == "all") & (d.axis != "V")].pivot_table(index=["axis", "text", "adjusted"], columns="encoder", values="p_within").round(3))

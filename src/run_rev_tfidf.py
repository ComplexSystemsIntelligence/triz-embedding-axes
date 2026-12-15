import sys as _s, os as _o; _s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
import pandas as pd, rev24 as R
rows = []
for gen in R.GENS:
    for corp in R.CORPORA:
        df = pd.read_csv(f"data24/cards24_{gen}_{corp}.csv")
        for adj in (False, True):
            for a, M in R.tfidf_M(df, R.LOCO, adjust=adj).items():
                for t in "AB":
                    r = R.perm_test(M, R.Y[t]); rows.append(dict(generator=gen, corpus=corp, method="TF-IDF" + ("-adj" if adj else ""), alpha=a, target=t,
                        **{k: r[k] for k in ("rho", "conc", "mae", "p", "p_within", "null_mean")}))
        print(gen, corp, flush=True)
pd.DataFrame(rows).to_csv("results_rev/tfidf_rev.csv", index=False)

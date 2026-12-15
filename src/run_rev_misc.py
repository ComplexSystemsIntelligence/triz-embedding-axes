"""Design support, masking audit, subset stability with refitted adjustment, conditional generator agreement, TF-IDF pole terms."""
import sys as _s, os as _o; _s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
import json, numpy as np, pandas as pd
from scipy.stats import spearmanr, rankdata
from sklearn.decomposition import PCA
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold
from sklearn.preprocessing import StandardScaler
from sklearn.feature_extraction.text import TfidfVectorizer
import rev24 as R
what = _s.argv[1:] or ["support", "mask", "subset", "agree", "poles", "terms"]
df0 = pd.read_csv("data24/cards24_gemini_controlled.csv")

if "support" in what:   # chemistry x application incidence, connectivity, rank of the fixed-effect design
    inc = pd.crosstab(df0.concept, df0.app).reindex(R.CONCEPTS); inc.to_csv("results_rev/incidence.csv")
    import networkx as nx
    G = nx.Graph(); G.add_edges_from((c, "app:" + a) for c in R.CONCEPTS for a in R.FEASIBLE[c])
    C = pd.get_dummies(df0.concept).values.astype(float); D = np.hstack([C, R.ctx_matrix(df0)])
    cells = df0.groupby(["concept", "app"]).size()
    out = dict(cells_observed=int((inc > 0).values.sum()), cells_possible=int(inc.size), connected=nx.is_connected(G),
               design_cols=D.shape[1], design_rank=int(np.linalg.matrix_rank(D)), cards_per_cell_min=int(cells.min()), cards_per_cell_max=int(cells.max()),
               apps_per_concept=dict(inc.gt(0).sum(1)), concepts_per_app=dict(inc.gt(0).sum(0)))
    # leverage of concept effects: variance factor of each concept effect under the additive model (sigma^2 = 1)
    XtX = np.linalg.pinv(D.T @ D); out["var_concept_effect_min"] = float(np.diag(XtX)[:24].min()); out["var_concept_effect_max"] = float(np.diag(XtX)[:24].max())
    json.dump(out, open("results_rev/support.json", "w"), indent=1, default=int); print(out)

if "mask" in what:      # re-identification of chemistry/family from masked cards, paired controlled-vs-masked shifts
    rows = []
    for gen in R.GENS:
        dfm = pd.read_csv(f"data24/cards24_{gen}_masked.csv"); dfc = pd.read_csv(f"data24/cards24_{gen}_controlled.csv")
        assert (dfm.card_id.values == dfc.card_id.values).all()
        for enc in R.ENCODERS:
            E = np.load(f"data24/emb24_{enc}.npz")
            for corp, d in (("controlled", dfc), ("masked", dfm)):
                X = E[f"{gen}_{corp}"].astype(float); res = {}
                for lab, y in (("chemistry", d.concept.values), ("family", d.concept.map(R.FAMILY).values)):
                    acc = []
                    for tr, te in StratifiedKFold(5, shuffle=True, random_state=0).split(X, y):
                        sc = StandardScaler().fit(X[tr]); p = PCA(50, random_state=0).fit(sc.transform(X[tr]))
                        clf = LogisticRegression(max_iter=3000, C=1.0).fit(p.transform(sc.transform(X[tr])), y[tr])
                        acc.append((clf.predict(p.transform(sc.transform(X[te]))) == y[te]).mean())
                    res[lab] = np.mean(acc)
                rows.append(dict(generator=gen, encoder=enc, corpus=corp, acc_chemistry=res["chemistry"], acc_family=res["family"]))
            for t in "AB":
                sc_ = {}
                for corp, d in (("controlled", dfc), ("masked", dfm)):
                    s = R.axis_scores(E[f"{gen}_{corp}"].astype(float), E[f"{t}_high"].astype(float), E[f"{t}_low"].astype(float))
                    sc_[corp] = (s, R.effects(s, d).reindex(R.CONCEPTS).values)
                rows.append(dict(generator=gen, encoder=enc, corpus=f"shift_{t}", card_r=np.corrcoef(sc_["controlled"][0], sc_["masked"][0])[0, 1],
                                 effect_rho=spearmanr(sc_["controlled"][1], sc_["masked"][1])[0],
                                 mean_abs_shift_sd=np.mean(np.abs(sc_["controlled"][0] - sc_["masked"][0])) / sc_["controlled"][0].std()))
            print(gen, enc, flush=True)
    pd.DataFrame(rows).to_csv("results_rev/masking_rev.csv", index=False)

if "subset" in what:    # subset detection stability with the context adjustment re-estimated on the subset cards
    import networkx as nx
    rng = np.random.default_rng(13); KS = [6, 8, 10, 12, 16, 20]; NSUB, NPERM = 200, 999; rows = []
    subsets = {}
    for k in KS:
        L = []
        while len(L) < NSUB:
            sub = sorted(rng.choice(R.CONCEPTS, k, replace=False).tolist())
            G = nx.Graph(); G.add_edges_from((c, "app:" + a) for c in sub for a in R.FEASIBLE[c])
            if nx.is_connected(G): L.append(sub)
        subsets[k] = L
    for gen in R.GENS:
        for corp in R.CORPORA:
            for enc in R.ENCODERS:
                df, X = R.load(gen, corp, enc); E = np.load(f"data24/emb24_{enc}.npz")
                for t in "AB":
                    s = R.axis_scores(X, E[f"{t}_high"].astype(float), E[f"{t}_low"].astype(float))
                    for k in KS:
                        hits = rhos = 0; nfam = []; rl = []
                        for sub in subsets[k]:
                            mk = df.concept.isin(sub).values; m = R.A0.concept_effects(s[mk], df[mk], R.CTX).reindex(sub).values
                            y = np.array([R.LABELS[c][0 if t == "A" else 1] for c in sub], float)
                            if np.std(y) == 0: continue
                            ry = rankdata(y); obs = spearmanr(m, y)[0]
                            pp = np.argsort(rng.random((NPERM, k)), 1); nul = R.spearman_rows(np.tile(m, (NPERM, 1)), ry[pp])
                            hits += ((1 + (nul >= obs - 1e-12).sum()) / (NPERM + 1)) < 0.05; rl.append(obs); nfam.append(len({R.FAMILY[c] for c in sub}))
                        rows.append(dict(generator=gen, corpus=corp, encoder=enc, target=t, k=k, detect=hits / len(rl), rho_med=np.median(rl), n_fam_mean=np.mean(nfam)))
                print(gen, corp, enc, flush=True)
    pd.DataFrame(rows).to_csv("results_rev/subset_refit_rev.csv", index=False)

if "agree" in what:     # generator agreement: overall, family-centred, and agreement of label residuals
    EFF = json.load(open("results_rev/effects_rev.json")); rows = []
    fam = np.array([R.FAMILY[c] for c in R.CONCEPTS])
    def fc(v): v = rankdata(v).astype(float); return np.array([v[i] - v[fam == fam[i]].mean() for i in range(len(v))])
    def resid(v, y): v = rankdata(v); y = rankdata(y); b = np.polyfit(y, v, 1); return v - np.polyval(b, y)
    for corp in R.CORPORA:
        for enc in R.ENCODERS:
            for t in "AB":
                g = np.array([EFF[f"gemini|{corp}|{enc}|{t}"][c] for c in R.CONCEPTS]); c_ = np.array([EFF[f"claude|{corp}|{enc}|{t}"][c] for c in R.CONCEPTS])
                y = R.Y[t]
                rows.append(dict(corpus=corp, encoder=enc, target=t, rho_all=spearmanr(g, c_)[0], r_family_centred=np.corrcoef(fc(g), fc(c_))[0, 1],
                                 r_label_residuals=np.corrcoef(resid(g, y), resid(c_, y))[0, 1], rho_gem_label=spearmanr(g, y)[0], rho_cla_label=spearmanr(c_, y)[0]))
    pd.DataFrame(rows).to_csv("results_rev/gen_agreement_rev.csv", index=False); print(pd.DataFrame(rows).groupby("target")[["rho_all", "r_family_centred", "r_label_residuals"]].median())

if "poles" in what:     # TF-IDF terms of the high and low ends of the context-adjusted axes (masked corpora, gemini-embedding-2)
    rows = []
    for gen in R.GENS:
        df, X = R.load(gen, "masked", "gemini2"); E = np.load("data24/emb24_gemini2.npz")
        vec = TfidfVectorizer(min_df=5, stop_words="english", sublinear_tf=True, token_pattern=r"(?u)\b[a-zA-Z][a-zA-Z\-]{2,}\b")
        T = vec.fit_transform(df.text.values).toarray(); vocab = np.array(vec.get_feature_names_out())
        Ctx = R.ctx_matrix(df); Cd = pd.get_dummies(df.concept).values.astype(float)
        for t in "AB":
            s = R.axis_scores(X, E[f"{t}_high"].astype(float), E[f"{t}_low"].astype(float))
            b = np.linalg.lstsq(np.hstack([Cd, Ctx]), s, rcond=None)[0]; sa = s - Ctx @ b[Cd.shape[1]:]
            q = np.quantile(sa, [0.1, 0.9]); hi, lo = sa >= q[1], sa <= q[0]
            d = T[hi].mean(0) - T[lo].mean(0); o = np.argsort(d)
            rows.append(dict(generator=gen, target=t, high=", ".join(vocab[o[::-1][:12]]), low=", ".join(vocab[o[:12]])))
    pd.DataFrame(rows).to_csv("results_rev/tfidf_poles_rev.csv", index=False); print(pd.DataFrame(rows).to_string())

if "terms" in what:     # most heavily weighted words of an equal-concept-weighted TF-IDF ridge model fitted on all chemistries (masked corpora)
    from sklearn.linear_model import Ridge
    rows = []
    for gen in R.GENS:
        df = pd.read_csv(f"data24/cards24_{gen}_masked.csv")
        vec = TfidfVectorizer(min_df=5, sublinear_tf=True, stop_words="english", token_pattern=r"(?u)\b[a-zA-Z][a-zA-Z\-]{2,}\b")
        T = vec.fit_transform(df.text).toarray(); vocab = np.array(vec.get_feature_names_out())
        w = 1 / df.concept.map(df.concept.value_counts()).values
        for t in "AB":
            y = df.concept.map({c: R.LABELS[c][0 if t == "A" else 1] for c in R.CONCEPTS}).values
            o = np.argsort(Ridge(alpha=1.0).fit(T, y, sample_weight=w / w.mean()).coef_)
            rows.append(dict(generator=gen, target=t, high=", ".join(vocab[o[::-1][:12]]), low=", ".join(vocab[o[:12]])))
    pd.DataFrame(rows).to_csv("results_rev/tfidf_supervised_terms.csv", index=False); print(pd.DataFrame(rows).to_string())

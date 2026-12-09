"""Latent-structure analysis of technology-card embeddings (PCA, attribution, plane search, nulls, probes, TF-IDF)."""
import sys as _s, os as _o; _s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))

import json, itertools, numpy as np, pandas as pd
from scipy.stats import spearmanr, rankdata
from sklearn.decomposition import PCA
from sklearn.linear_model import RidgeCV, LinearRegression
from sklearn.feature_extraction.text import TfidfVectorizer
from labels import LABELS

META = ["concept", "app", "duty", "style", "focus"]
K = 10          # number of PCs searched
LAM = 0.5       # style penalty
N_PERM = 5000
RNG = np.random.default_rng(2026)

def load(model):
    df = pd.read_csv("data/cards.csv")
    df["A"] = df.concept.map(lambda c: LABELS[c][0]); df["B"] = df.concept.map(lambda c: LABELS[c][1])
    df["S"] = (df["style"] == "S2").astype(int)
    X = np.load(f"data/emb_{model}.npy").astype(float)
    return df, X

def standardize(X):
    return (X - X.mean(0)) / X.std(0)

def pca_scores(X, k=20):
    p = PCA(n_components=k, random_state=0).fit(standardize(X))
    Z = p.transform(standardize(X))
    return Z, p.explained_variance_ratio_

def r2_table(Z, df, k=K):
    out = np.zeros((k, len(META)))
    for j, m in enumerate(META):
        D = pd.get_dummies(df[m], drop_first=True).values.astype(float)
        for i in range(k):
            out[i, j] = LinearRegression().fit(D, Z[:, i]).score(D, Z[:, i])
    return pd.DataFrame(out, columns=META, index=[f"PC{i+1}" for i in range(k)])

def rho_vec(Z, y, k=K):
    return np.array([spearmanr(Z[:, i], y)[0] for i in range(k)])

def rank_corr_matrix(Z, y):
    """Spearman rho of each column of Z with y (vectorised)."""
    rz = np.apply_along_axis(rankdata, 0, Z); ry = rankdata(y)
    rz = (rz - rz.mean(0)) / rz.std(0); ry = (ry - ry.mean()) / ry.std()
    return (rz * ry[:, None]).mean(0)

def plane_scores(rA, rB, rS, lam=LAM):
    k = len(rA); best = (-np.inf, None)
    S = np.full((k, k), np.nan)
    for i, j in itertools.permutations(range(k), 2):
        s = abs(rA[i]) + abs(rB[j]) - lam * (abs(rS[i]) + abs(rS[j]))
        S[i, j] = s
        if s > best[0]: best = (s, (i, j))
    return best, S

def concept_perm_null(Z, df, k=K, n=N_PERM):
    """Permute the (A,B) label pairs across the 10 concepts; recompute best plane score and max|rho|."""
    concepts = sorted(LABELS); lab = np.array([LABELS[c] for c in concepts])
    idx = df.concept.map({c: i for i, c in enumerate(concepts)}).values
    Zk = Z[:, :k]; rS = rank_corr_matrix(Zk, df.S.values)
    obs_rA = rank_corr_matrix(Zk, lab[idx, 0]); obs_rB = rank_corr_matrix(Zk, lab[idx, 1])
    obs_best, _ = plane_scores(obs_rA, obs_rB, rS)
    nb, nA, nB = [], [], []
    for _ in range(n):
        p = RNG.permutation(len(concepts)); L = lab[p]
        rA = rank_corr_matrix(Zk, L[idx, 0]); rB = rank_corr_matrix(Zk, L[idx, 1])
        nb.append(plane_scores(rA, rB, rS)[0][0]); nA.append(np.abs(rA).max()); nB.append(np.abs(rB).max())
    nb, nA, nB = map(np.array, (nb, nA, nB))
    return dict(obs_plane=obs_best[0], p_plane=(1 + (nb >= obs_best[0]).sum()) / (n + 1),
                obs_maxA=np.abs(obs_rA).max(), p_maxA=(1 + (nA >= np.abs(obs_rA).max()).sum()) / (n + 1),
                obs_maxB=np.abs(obs_rB).max(), p_maxB=(1 + (nB >= np.abs(obs_rB).max()).sum()) / (n + 1),
                null_plane=nb, null_A=nA, null_B=nB)

def context_adjusted_concept_effects(Z, df, cols):
    """Concept fixed effects on PCs after adjusting for app, duty, style, focus (least squares)."""
    concepts = sorted(LABELS)
    C = pd.get_dummies(df.concept)[concepts].values.astype(float)
    Ctx = pd.get_dummies(df[["app", "duty", "style", "focus"]], drop_first=True).values.astype(float)
    D = np.hstack([C, Ctx])
    eff = {}
    for i in cols:
        beta = np.linalg.lstsq(D, Z[:, i], rcond=None)[0][:len(concepts)]
        eff[i] = pd.Series(beta - beta.mean(), index=concepts)
    return eff

def loco_probe(X, df, target):
    """Leave-one-concept-out ridge probe; returns predicted mean per held-out concept."""
    Xs = standardize(X); concepts = sorted(LABELS); pred = {}
    for c in concepts:
        tr = df.concept.values != c
        m = RidgeCV(alphas=np.logspace(-1, 5, 25)).fit(Xs[tr], df[target].values[tr])
        pred[c] = m.predict(Xs[~tr]).mean()
    true = np.array([LABELS[c][0 if target == "A" else 1] for c in concepts])
    pr = np.array([pred[c] for c in concepts])
    return pd.DataFrame({"concept": concepts, "true": true, "pred": pr}), spearmanr(true, pr)[0]

def loco_perm(X, df, target, n=200):
    """Null for the LOCO probe: permute concept labels, refit."""
    concepts = sorted(LABELS); lab = np.array([LABELS[c] for c in concepts]); col = 0 if target == "A" else 1
    out = []
    d = df.copy()
    for _ in range(n):
        p = RNG.permutation(len(concepts)); m = {c: lab[p][i, col] for i, c in enumerate(concepts)}
        d[target] = d.concept.map(m)
        res, r = loco_probe_custom(X, d, target, m)
        out.append(r)
    return np.array(out)

def loco_probe_custom(X, df, target, lab_map):
    Xs = standardize(X); concepts = sorted(lab_map); pred = []
    for c in concepts:
        tr = df.concept.values != c
        mdl = RidgeCV(alphas=np.logspace(-1, 5, 25)).fit(Xs[tr], df[target].values[tr])
        pred.append(mdl.predict(Xs[~tr]).mean())
    true = np.array([lab_map[c] for c in concepts])
    return None, spearmanr(true, pred)[0]

def tfidf_signature(df, z, q=0.2, top=10):
    vec = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), min_df=3, token_pattern=r"(?u)\b[a-zA-Z][a-zA-Z\-]+\b")
    T = vec.fit_transform(df.text.values); terms = np.array(vec.get_feature_names_out())
    hi = z >= np.quantile(z, 1 - q); lo = z <= np.quantile(z, q)
    diff = np.asarray(T[hi].mean(0) - T[lo].mean(0)).ravel()
    o = np.argsort(diff)
    return list(terms[o[::-1][:top]]), list(terms[o[:top]])

def bin_summary(df, z, nb=5):
    b = pd.qcut(z, nb, labels=False)
    rows = []
    for k in range(nb):
        s = df[b == k]
        rows.append(dict(bin=k + 1, top_app=s.app.value_counts().idxmax(), app_share=s.app.value_counts(normalize=True).max(),
                         top_concept=s.concept.value_counts().idxmax(), concept_share=s.concept.value_counts(normalize=True).max(),
                         mean_A=s.A.mean(), mean_B=s.B.mean()))
    return pd.DataFrame(rows)

def remove_style(X, df):
    Y = X.copy()
    for s in df["style"].unique():
        m = (df["style"] == s).values; Y[m] -= Y[m].mean(0)
    return Y

# ---------- fast linear-smoother LOCO probe (fixed ridge alpha) and its concept-permutation null ----------
def loco_smoother(X, df, alpha=1000.0):
    """For each held-out concept c, returns vector h_c and training mask so that the
    mean ridge prediction on c equals ybar_tr + h_c @ (y_tr - ybar_tr). Linear in y => fast permutation nulls."""
    Xs = standardize(X); concepts = sorted(LABELS); H = {}
    for c in concepts:
        tr = df.concept.values != c
        Xtr = Xs[tr]; mu = Xtr.mean(0); Xc = Xtr - mu
        m = Xs[~tr].mean(0) - mu
        G = Xc @ Xc.T + alpha * np.eye(Xc.shape[0])
        H[c] = (tr, np.linalg.solve(G, Xc @ m))
    return H

def loco_eval(H, df, lab_map):
    concepts = sorted(lab_map); y = df.concept.map(lab_map).values.astype(float); pred = []
    for c in concepts:
        tr, h = H[c]; yt = y[tr]; pred.append(yt.mean() + h @ (yt - yt.mean()))
    true = np.array([lab_map[c] for c in concepts])
    return np.array(pred), spearmanr(true, pred)[0]

def loco_with_null(X, df, target, alpha=1000.0, n=N_PERM):
    col = 0 if target == "A" else 1; concepts = sorted(LABELS)
    H = loco_smoother(X, df, alpha)
    obs_map = {c: LABELS[c][col] for c in concepts}
    pred, r = loco_eval(H, df, obs_map)
    vals = np.array([obs_map[c] for c in concepts]); null = []
    for _ in range(n):
        p = RNG.permutation(len(concepts)); null.append(loco_eval(H, df, dict(zip(concepts, vals[p])))[1])
    null = np.array(null)
    return dict(rho=r, p=(1 + (null >= r).sum()) / (n + 1), null_mean=null.mean(), null=null,
                pred=dict(zip(concepts, pred)))

def concept_level_rho(Z, df, target, k=K, n=N_PERM):
    """Spearman rho between concept means of each PC and the label (n=10), with permutation p for max|rho|."""
    concepts = sorted(LABELS); col = 0 if target == "A" else 1
    M = np.array([Z[df.concept.values == c, :k].mean(0) for c in concepts])
    y = np.array([LABELS[c][col] for c in concepts])
    r = np.array([spearmanr(M[:, i], y)[0] for i in range(k)])
    null = np.array([np.abs([spearmanr(M[:, i], y[RNG.permutation(len(y))])[0] for i in range(k)]).max() for _ in range(2000)])
    return r, (1 + (null >= np.abs(r).max()).sum()) / (len(null) + 1)

def unique_r2(Z, df, k=K):
    def fit(cols, i):
        D = pd.get_dummies(df[cols], drop_first=True).values.astype(float)
        return LinearRegression().fit(D, Z[:, i]).score(D, Z[:, i])
    out = np.zeros((k, len(META)))
    for i in range(k):
        full = fit(META, i)
        for j, m in enumerate(META):
            out[i, j] = full - fit([x for x in META if x != m], i)
    return pd.DataFrame(out, columns=META, index=[f"PC{i+1}" for i in range(k)])

FAMILY = {"LiPo": "Li", "LFP": "Li", "LMO": "Li", "LCO": "Li", "NMC": "Li", "NCA": "Li",
          "VRLA": "nonLi", "NiCd": "nonLi", "NiMH": "nonLi", "ZEBRA": "nonLi"}

def restricted_perm(concepts, rng=RNG):
    """Permutation of concept indices that only swaps concepts within the same family."""
    p = np.arange(len(concepts))
    for f in set(FAMILY.values()):
        idx = np.array([i for i, c in enumerate(concepts) if FAMILY[c] == f])
        p[idx] = rng.permutation(idx)
    return p

def loco_within_family_null(X, df, target, alpha=1000.0, n=N_PERM):
    col = 0 if target == "A" else 1; concepts = sorted(LABELS)
    H = loco_smoother(X, df, alpha); vals = np.array([LABELS[c][col] for c in concepts])
    r = loco_eval(H, df, dict(zip(concepts, vals)))[1]
    null = np.array([loco_eval(H, df, dict(zip(concepts, vals[restricted_perm(concepts)])))[1] for _ in range(n)])
    return r, (1 + (null >= r - 1e-12).sum()) / (n + 1)

def anchor_axis_scores(X, anchor_emb_hi, anchor_emb_lo):
    U = X / np.linalg.norm(X, axis=1, keepdims=True)
    hi = anchor_emb_hi / np.linalg.norm(anchor_emb_hi, axis=1, keepdims=True)
    lo = anchor_emb_lo / np.linalg.norm(anchor_emb_lo, axis=1, keepdims=True)
    w = hi.mean(0) - lo.mean(0); w /= np.linalg.norm(w)
    return U @ w

def concept_rho_with_nulls(score, df, target, n=N_PERM):
    concepts = sorted(LABELS); col = 0 if target == "A" else 1
    m = np.array([score[df.concept.values == c].mean() for c in concepts]); y = np.array([LABELS[c][col] for c in concepts])
    r = spearmanr(m, y)[0]
    full = np.array([spearmanr(m, y[RNG.permutation(len(y))])[0] for _ in range(n)])
    fam = np.array([spearmanr(m, y[restricted_perm(concepts)])[0] for _ in range(n)])
    return r, (1 + (full >= r).sum()) / (n + 1), (1 + (fam >= r - 1e-12).sum()) / (n + 1), dict(zip(concepts, m))

def adjusted_concept_rho(score, df, target, n=N_PERM):
    """Concept fixed effects on a card score after adjusting for app, duty, style, focus; Spearman with label (n=10)."""
    eff = context_adjusted_concept_effects(score[:, None], df, [0])[0]
    concepts = sorted(LABELS); y = np.array([LABELS[c][0 if target == "A" else 1] for c in concepts]); m = eff[concepts].values
    r = spearmanr(m, y)[0]
    full = np.array([spearmanr(m, y[RNG.permutation(10)])[0] for _ in range(n)])
    fam = np.array([spearmanr(m, y[restricted_perm(concepts)])[0] for _ in range(n)])
    return r, (1 + (full >= r).sum()) / (n + 1), (1 + (fam >= r - 1e-12).sum()) / (n + 1), eff

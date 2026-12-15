"""Concept-level tests of parameter axes in embedding spaces (generalised: any concept set, corpus and context factors).

All functions take the card table `df` (one row per document, column 'concept' plus context columns),
an embedding matrix X aligned with df, a label dict {concept: (A, B)} and a family dict {concept: family}."""
import itertools, numpy as np, pandas as pd
from scipy.stats import spearmanr, rankdata
from sklearn.decomposition import PCA
from sklearn.linear_model import LinearRegression

K, LAM, N_PERM = 10, 0.5, 5000

def standardize(X):
    s = X.std(0); s[s == 0] = 1.0
    return (X - X.mean(0)) / s

def pca_scores(X, k=20):
    Xs = standardize(X); p = PCA(n_components=k, random_state=0).fit(Xs)
    return p.transform(Xs), p.explained_variance_ratio_

def r2_table(Z, df, factors, k=K):
    out = np.zeros((k, len(factors)))
    for j, m in enumerate(factors):
        D = pd.get_dummies(df[m], drop_first=True).values.astype(float)
        for i in range(k): out[i, j] = LinearRegression().fit(D, Z[:, i]).score(D, Z[:, i])
    return pd.DataFrame(out, columns=factors, index=[f"PC{i+1}" for i in range(k)])

def rank_corr_matrix(Z, y):
    rz = np.apply_along_axis(rankdata, 0, Z); ry = rankdata(y)
    rz = (rz - rz.mean(0)) / rz.std(0); ry = (ry - ry.mean()) / ry.std()
    return (rz * ry[:, None]).mean(0)

def plane_best(rA, rB, rS, lam=LAM):
    best = (-np.inf, None)
    for i, j in itertools.permutations(range(len(rA)), 2):
        s = abs(rA[i]) + abs(rB[j]) - lam * (abs(rS[i]) + abs(rS[j]))
        if s > best[0]: best = (s, (i, j))
    return best

def restricted_perm(concepts, family, rng):
    p = np.arange(len(concepts))
    for f in sorted(set(family[c] for c in concepts)):
        idx = np.array([i for i, c in enumerate(concepts) if family[c] == f]); p[idx] = rng.permutation(idx)
    return p

def pca_plane_test(Z, df, labels, style=None, k=K, n=N_PERM, rng=None):
    """Card-level plane search (Eq. 1) and its concept-permutation null. style: 0/1 vector or None."""
    concepts = sorted(labels); lab = np.array([labels[c] for c in concepts], float)
    idx = df.concept.map({c: i for i, c in enumerate(concepts)}).values; Zk = Z[:, :k]
    rS = rank_corr_matrix(Zk, style) if style is not None and np.std(style) > 0 else np.zeros(k)
    rA, rB = rank_corr_matrix(Zk, lab[idx, 0]), rank_corr_matrix(Zk, lab[idx, 1])
    obs = plane_best(rA, rB, rS); nb, nA, nB = [], [], []
    for _ in range(n):
        L = lab[rng.permutation(len(concepts))]
        a, b = rank_corr_matrix(Zk, L[idx, 0]), rank_corr_matrix(Zk, L[idx, 1])
        nb.append(plane_best(a, b, rS)[0]); nA.append(np.abs(a).max()); nB.append(np.abs(b).max())
    nb, nA, nB = map(np.array, (nb, nA, nB))
    pv = lambda null, x: (1 + (null >= x).sum()) / (n + 1)
    return dict(plane=f"PC{obs[1][0]+1}-PC{obs[1][1]+1}", plane_score=obs[0], plane_p=pv(nb, obs[0]),
                maxA=np.abs(rA).max(), maxA_p=pv(nA, np.abs(rA).max()), maxB=np.abs(rB).max(), maxB_p=pv(nB, np.abs(rB).max()),
                rA=rA, rB=rB, q95=max(np.quantile(nA, .95), np.quantile(nB, .95)))

def loco_smoother(X, df, alpha=1000.0):
    Xs = standardize(X); H = {}
    for c in sorted(df.concept.unique()):
        tr = df.concept.values != c; Xtr = Xs[tr]; mu = Xtr.mean(0); Xc = Xtr - mu
        m = Xs[~tr].mean(0) - mu
        H[c] = (tr, np.linalg.solve(Xc @ Xc.T + alpha * np.eye(Xc.shape[0]), Xc @ m))
    return H

def loco_eval(H, df, lab_map):
    concepts = sorted(lab_map); y = df.concept.map(lab_map).values.astype(float); pred = []
    for c in concepts:
        tr, h = H[c]; yt = y[tr]; pred.append(yt.mean() + h @ (yt - yt.mean()))
    return np.array(pred), spearmanr([lab_map[c] for c in concepts], pred)[0]

def loco_test(X, df, labels, family, target, alpha=1000.0, n=N_PERM, rng=None):
    col = 0 if target == "A" else 1; concepts = sorted(labels); H = loco_smoother(X, df, alpha)
    vals = np.array([labels[c][col] for c in concepts]); pred, r = loco_eval(H, df, dict(zip(concepts, vals)))
    full = np.array([loco_eval(H, df, dict(zip(concepts, vals[rng.permutation(len(concepts))])))[1] for _ in range(n)])
    fam = np.array([loco_eval(H, df, dict(zip(concepts, vals[restricted_perm(concepts, family, rng)])))[1] for _ in range(n)])
    return dict(rho=r, p=(1 + (full >= r).sum()) / (n + 1), p_within=(1 + (fam >= r - 1e-12).sum()) / (n + 1),
                null=full, null_mean=full.mean(), pred=dict(zip(concepts, pred)))

def anchor_axis_scores(X, hi, lo):
    U = X / np.linalg.norm(X, axis=1, keepdims=True)
    hi = hi / np.linalg.norm(hi, axis=1, keepdims=True); lo = lo / np.linalg.norm(lo, axis=1, keepdims=True)
    w = hi.mean(0) - lo.mean(0); return U @ (w / np.linalg.norm(w))

def concept_effects(score, df, context):
    """Concept means (context=[]) or concept fixed effects adjusted for context columns (least squares)."""
    concepts = sorted(df.concept.unique())
    C = pd.get_dummies(df.concept)[concepts].values.astype(float)
    if context:
        Ctx = pd.get_dummies(df[context].astype(str), drop_first=True).values.astype(float); D = np.hstack([C, Ctx])
    else:
        D = C
    beta = np.linalg.lstsq(D, score, rcond=None)[0][:len(concepts)]
    return pd.Series(beta - beta.mean(), index=concepts)

def concept_rho_test(eff, labels, family, target, n=N_PERM, rng=None):
    concepts = list(eff.index); y = np.array([labels[c][0 if target == "A" else 1] for c in concepts]); m = eff.values
    r = spearmanr(m, y)[0]
    full = np.array([spearmanr(m, y[rng.permutation(len(y))])[0] for _ in range(n)])
    fam = np.array([spearmanr(m, y[restricted_perm(concepts, family, rng)])[0] for _ in range(n)])
    return dict(rho=r, p=(1 + (full >= r).sum()) / (n + 1), p_within=(1 + (fam >= r - 1e-12).sum()) / (n + 1))

def unique_r2(score, df, factors):
    def fit(cols):
        D = pd.get_dummies(df[cols].astype(str), drop_first=True).values.astype(float); return LinearRegression().fit(D, score).score(D, score)
    full = fit(factors); return {v: full - fit([x for x in factors if x != v]) for v in factors}

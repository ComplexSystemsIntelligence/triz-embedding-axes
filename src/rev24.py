"""Revision analyses (v3): fold-pure probes, baselines, joint trade-off preservation, shared-permutation inference,
family-centred statistics, anchor robustness and negative controls, masking audit, label scenarios, subset stability.
All label-dependent quantities are evaluated with one shared set of concept permutations (PERM / PERM_W)."""
import sys as _s, os as _o; _s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
import itertools, numpy as np, pandas as pd
from math import factorial
from collections import Counter
from scipy.stats import rankdata, spearmanr
from labels24 import LABELS, REP, LOW_CONFIDENCE
from design24 import FAMILY, FEASIBLE
import analysis24 as A0

GENS, CORPORA, ENCODERS = ["gemini", "claude"], ["controlled", "masked", "explicit"], ["gemini001", "gemini2", "mpnet", "qwen3_06b"]
CTX = ["app", "duty", "style", "focus"]
CONCEPTS = sorted(LABELS); NC = len(CONCEPTS); CI = {c: i for i, c in enumerate(CONCEPTS)}
YA = np.array([LABELS[c][0] for c in CONCEPTS], float); YB = np.array([LABELS[c][1] for c in CONCEPTS], float)
Y = {"A": YA, "B": YB}
FAMS = sorted(set(FAMILY.values()))
NP = 5000
_rng = np.random.default_rng(2027)
PERM = np.array([_rng.permutation(NC) for _ in range(NP)])
PERM_W = np.array([A0.restricted_perm(CONCEPTS, FAMILY, _rng) for _ in range(NP)])
ALPHAS = [10.0, 100.0, 1000.0, 10000.0]

# interval-end scenarios (ranges of Table 1; data-sheet values included as upper ends; NiZn qualitative 'short')
RANGES = {"VRLA": (30, 50, 500, 1000), "PbC": (30, 41, 1500, 2000), "NiFe": (19, 60, 3000, 3000), "NiCd": (50, 75, 2000, 2500),
          "NiMH": (40, 110, 300, 500), "NiZn": (80, 100, 300, 300), "ZnAir": (300, 460, 200, 1100), "NaIon": (100, 175, 3000, 6000),
          "ZEBRA": (95, 120, 4500, 4500), "NaS": (100, 240, 2500, 4500), "VRFB": (10, 50, 10000, 20000), "ZnBr": (30, 85, 1500, 2000),
          "LTO": (50, 80, 3000, 7000), "LFP": (80, 150, 2000, 6000), "LMO": (100, 130, 300, 700), "LCO": (160, 210, 500, 1000),
          "LiPo": (150, 200, 500, 1000), "NMC": (150, 220, 1000, 5000), "LMFP": (210, 210, 5000, 5000), "NCA": (150, 300, 320, 500),
          "NMC811": (244, 300, 1250, 1750), "SiAnode": (288, 502, 400, 2000), "LiS": (400, 600, 100, 500), "SSB": (270, 400, 675, 1000)}
binA = lambda x: 1 + sum(x >= e for e in [60, 100, 140, 200]); binB = lambda x: 1 + sum(x >= e for e in [500, 1000, 2000, 3000])
SCEN = {"primary": dict(LABELS),
        "lower ends": {c: (binA(r[0]), binB(r[2])) for c, r in RANGES.items()},
        "upper ends": {c: (binA(r[1]), binB(r[3])) for c, r in RANGES.items()},
        "union midpoint (NMC B=5)": {**LABELS, "NMC": (LABELS["NMC"][0], binB((1000 + 5000) / 2))}}
OVERLAP = ["LiPo", "NMC811", "SiAnode", "LTO", "SSB"]          # packaging / nested / anode / architecture categories
MEASURED = [c for c in CONCEPTS if c not in LOW_CONFIDENCE + ["LiPo", "VRFB", "ZnBr"]]
ALT_FAMILY = {c: ("aqueous" if FAMILY[c] in ("lead", "aqueous", "flow") else "high-temperature" if c in ("ZEBRA", "NaS")
                  else "next-generation" if c in ("SiAnode", "LiS", "SSB") else "intercalation") for c in CONCEPTS}

# ---------------------------------------------------------------- helpers
def load(gen, corp, enc):
    df = pd.read_csv(f"data24/cards24_{gen}_{corp}.csv"); X = np.load(f"data24/emb24_{enc}.npz")[f"{gen}_{corp}"].astype(float)
    assert df.card_id.is_monotonic_increasing and len(df) == len(X)
    return df, X

def ctx_matrix(df):
    return pd.get_dummies(df[CTX].astype(str), drop_first=True).values.astype(float)

def rank_rows(P):
    return rankdata(P, axis=1)

def spearman_rows(P, Yr):
    """Row-wise Spearman between predictions P (n x 24) and label ranks Yr (n x 24)."""
    a = rank_rows(P); a = a - a.mean(1, keepdims=True); b = Yr - Yr.mean(1, keepdims=True)
    den = np.sqrt((a ** 2).sum(1) * (b ** 2).sum(1)); den[den == 0] = np.nan
    return (a * b).sum(1) / den

def concordance(pred, y):
    num = den = 0.0
    for i, j in itertools.combinations(range(len(y)), 2):
        if y[i] == y[j]: continue
        den += 1; d = (pred[i] - pred[j]) * (y[i] - y[j]); num += 1.0 if d > 0 else 0.5 if d == 0 else 0.0
    return num / den

def perm_test(M, y, offset=None, perms=PERM, permw=PERM_W):
    """Predictions are linear in the concept labels: pred = M @ y (+offset). Returns observed stats and permutation nulls."""
    ry = rankdata(y)
    obs_pred = M @ y; r = spearmanr(obs_pred, y)[0]
    nul = spearman_rows(y[perms] @ M.T, ry[perms]); nw = spearman_rows(y[permw] @ M.T, ry[permw])
    return dict(rho=r, conc=concordance(obs_pred, y), mae=np.abs(obs_pred - y).mean(), p=(1 + (nul >= r - 1e-12).sum()) / (NP + 1),
                p_within=(1 + (nw >= r - 1e-12).sum()) / (NP + 1), null_mean=np.nanmean(nul), null=nul, null_w=nw, pred=obs_pred)

# ---------------------------------------------------------------- probes
def probe_M(X, df, folds, adjust, weight, alphas=ALPHAS, standardize_fold=True, ctx=None):
    """Ridge probe; for each fold (set of held-out concepts) preprocessing (standardisation, context removal estimated jointly
    with training-concept fixed effects) and the ridge fit use training cards only. Returns {alpha: M} with pred = M @ y_concepts."""
    conc = np.asarray(df.concept.values, dtype=object); Ctx = ctx_matrix(df) if ctx is None else ctx
    Ms = {a: np.zeros((NC, NC)) for a in alphas}
    for held in folds:
        te_mask = np.isin(conc, list(held)); tr = ~te_mask
        Xtr = X[tr]
        if standardize_fold:
            mu = Xtr.mean(0); sd = Xtr.std(0); sd[sd == 0] = 1.0
        else:
            mu = X.mean(0); sd = X.std(0); sd[sd == 0] = 1.0
        Xs = (X - mu) / sd
        if adjust:
            trc = sorted(set(conc[tr])); Cd = (conc[tr][:, None] == np.array(trc)[None, :]).astype(float)
            D = np.hstack([Cd, Ctx[tr]]); B = np.linalg.lstsq(D, Xs[tr], rcond=None)[0][len(trc):]
            Xs = Xs - Ctx @ B
        cnt = Counter(conc[tr]); w = np.array([1.0 / cnt[c] for c in conc[tr]]) if weight else np.ones(tr.sum())
        w = w / w.mean(); muw = (w[:, None] * Xs[tr]).sum(0) / w.sum(); sw = np.sqrt(w)
        Xc = (Xs[tr] - muw) * sw[:, None]; K = Xc @ Xc.T; ev, U = np.linalg.eigh(K)
        ytr_idx = np.array([CI[c] for c in conc[tr]])
        for c in held:
            m = Xs[conc == c].mean(0) - muw; v = U.T @ (Xc @ m)
            for a in alphas:
                h = sw * (U @ (v / (ev + a)))                     # card weights of the training labels
                coef = w / w.sum() * (1 - h.sum()) + h             # pred_c = sum_i coef_i y_i
                row = np.zeros(NC); np.add.at(row, ytr_idx, coef); Ms[a][CI[c]] = row
    return Ms

LOCO = [[c] for c in CONCEPTS]
LOFO = [[c for c in CONCEPTS if FAMILY[c] == f] for f in FAMS]

def concept_level_M(F, folds, alphas=ALPHAS):
    """Ridge probe on one feature row per concept (names-only sentences), fold-pure standardisation."""
    Ms = {a: np.zeros((NC, NC)) for a in alphas}
    for held in folds:
        tr = np.array([c not in held for c in CONCEPTS]); mu = F[tr].mean(0); sd = F[tr].std(0); sd[sd == 0] = 1
        Fs = (F - mu) / sd; Xc = Fs[tr] - Fs[tr].mean(0); K = Xc @ Xc.T; ev, U = np.linalg.eigh(K); n = tr.sum()
        for c in held:
            m = Fs[CI[c]] - Fs[tr].mean(0); v = U.T @ (Xc @ m)
            for a in alphas:
                h = U @ (v / (ev + a)); coef = np.full(n, 1.0 / n) * (1 - h.sum()) + h
                row = np.zeros(NC); row[np.where(tr)[0]] = coef; Ms[a][CI[c]] = row
    return Ms

def family_M(folds=LOCO):
    M = np.zeros((NC, NC))
    for held in folds:
        for c in held:
            same = [d for d in CONCEPTS if d not in held and FAMILY[d] == FAMILY[c]]
            pool = same if same else [d for d in CONCEPTS if d not in held]
            for d in pool: M[CI[c], CI[d]] = 1.0 / len(pool)
    return M

def tfidf_M(df, folds, alphas=(0.01, 0.1, 1.0, 10.0), adjust=False):
    from sklearn.feature_extraction.text import TfidfVectorizer
    conc = np.asarray(df.concept.values, dtype=object); Ms = {a: np.zeros((NC, NC)) for a in alphas}; Ctx = ctx_matrix(df)
    for held in folds:
        tr = ~np.isin(conc, list(held))
        vec = TfidfVectorizer(min_df=2, sublinear_tf=True).fit(df.text.values[tr]); X = vec.transform(df.text.values).toarray()
        if adjust:
            trc = sorted(set(conc[tr])); Cd = (conc[tr][:, None] == np.array(trc)[None, :]).astype(float)
            B = np.linalg.lstsq(np.hstack([Cd, Ctx[tr]]), X[tr], rcond=None)[0][len(trc):]; X = X - Ctx @ B
        mu = X[tr].mean(0); Xc = X[tr] - mu; K = Xc @ Xc.T; ev, U = np.linalg.eigh(K); n = tr.sum()
        ytr_idx = np.array([CI[c] for c in conc[tr]])
        for c in held:
            m = X[conc == c].mean(0) - mu; v = U.T @ (Xc @ m)
            for a in alphas:
                h = U @ (v / (ev + a)); coef = np.full(n, 1.0 / n) * (1 - h.sum()) + h
                row = np.zeros(NC); np.add.at(row, ytr_idx, coef); Ms[a][CI[c]] = row
    return Ms

# ---------------------------------------------------------------- anchored axes
def axis_scores(X, hi, lo):
    return A0.anchor_axis_scores(X, hi, lo)

def effects(score, df, adjust=True, context=CTX):
    return A0.concept_effects(score, df, context if adjust else [])

def rho_perm(m, y, perms=PERM, permw=PERM_W):
    """Spearman of concept effects m with labels y + one-sided full and family-restricted permutation p-values."""
    rm = rankdata(m); ry = rankdata(y); r = spearmanr(m, y)[0]
    nul = spearman_rows(np.tile(m, (len(perms), 1)), ry[perms]); nw = spearman_rows(np.tile(m, (len(permw), 1)), ry[permw])
    return r, nul, nw

def within_family_concordance(m, y, family=FAMILY, idx=None):
    cs = CONCEPTS if idx is None else idx
    num = den = 0.0
    for a, b in itertools.combinations(range(len(cs)), 2):
        if family[cs[a]] != family[cs[b]] or y[a] == y[b]: continue
        den += 1; d = (m[a] - m[b]) * (y[a] - y[b]); num += 1.0 if d > 0 else 0.5 if d == 0 else 0
    return num / den if den else np.nan, int(den)

def n_restricted_arrangements(y, family=FAMILY):
    tot = 1
    for f in set(family.values()):
        vals = [y[CI[c]] for c in CONCEPTS if family[c] == f]; t = factorial(len(vals))
        for k in Counter(vals).values(): t //= factorial(k)
        tot *= t
    return tot

# ---------------------------------------------------------------- joint trade-off preservation
def pair_classes(a, b):
    out = []
    for i, j in itertools.combinations(range(len(a)), 2):
        sa, sb = np.sign(a[i] - a[j]), np.sign(b[i] - b[j])
        out.append("tied" if sa == 0 or sb == 0 else "dominance" if sa == sb else "trade-off")
    return np.array(out)

def joint_stats(eA, eB, yA, yB, weights=None):
    """Pairwise joint agreement between label differences and effect differences (label-tied pairs excluded)."""
    n = len(yA); P = list(itertools.combinations(range(n), 2))
    w = np.ones(len(P)) if weights is None else np.array([weights[i] * weights[j] for i, j in P])
    sAy = np.array([np.sign(yA[i] - yA[j]) for i, j in P]); sBy = np.array([np.sign(yB[i] - yB[j]) for i, j in P])
    sAe = np.array([np.sign(eA[i] - eA[j]) for i, j in P]); sBe = np.array([np.sign(eB[i] - eB[j]) for i, j in P])
    ok = (sAy != 0) & (sBy != 0); W = w * ok
    both = ((sAy == sAe) & (sBy == sBe)); cls_y = np.where(sAy == sBy, 1, -1); cls_e = np.where(sAe == sBe, 1, -1)
    out = dict(n_pairs=int(ok.sum()), joint=(W * both).sum() / W.sum(), class_agree=(W * (cls_y == cls_e)).sum() / W.sum())
    for k, lab in ((1, "dominance"), (-1, "trade-off")):
        tp = (W * ((cls_y == k) & (cls_e == k))).sum(); out[f"prec_{lab}"] = tp / max((W * (cls_e == k)).sum(), 1e-12)
        out[f"rec_{lab}"] = tp / max((W * (cls_y == k)).sum(), 1e-12); out[f"n_{lab}"] = int(((cls_y == k) & ok).sum())
    out["confusion"] = {f"{a}->{b}": int(((cls_y == ka) & (cls_e == kb) & ok).sum())
                        for a, ka in (("dom", 1), ("trade", -1)) for b, kb in (("dom", 1), ("trade", -1))}
    return out

def joint_perm(eA, eB, yA, yB, perms=PERM[:2000]):
    obs = joint_stats(eA, eB, yA, yB)
    nul = np.array([joint_stats(eA, eB, yA[p], yB[p])["joint"] for p in perms])
    return obs, (1 + (nul >= obs["joint"] - 1e-12).sum()) / (len(perms) + 1), nul.mean()

def joint_boot(eA, eB, yA, yB, nb=1000, seed=5):
    rng = np.random.default_rng(seed); vals = []
    for _ in range(nb):
        cnt = np.bincount(rng.integers(0, len(yA), len(yA)), minlength=len(yA))
        vals.append(joint_stats(eA, eB, yA, yB, weights=cnt)["joint"])
    return np.quantile(vals, [0.025, 0.975])

def pareto(a, b):
    idx = []
    for i in range(len(a)):
        dom = any((a[j] >= a[i] and b[j] >= b[i]) and (a[j] > a[i] or b[j] > b[i]) for j in range(len(a)))
        if not dom: idx.append(i)
    return set(idx)

import sys as _s, os as _o; _s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
import itertools, json
from analysis import *
from scipy.stats import spearmanr
res = {}
for m in ["gemini001", "gemini2", "mpnet"]:
    df, X = load(m); a = np.load(f"data/anchors_{m}.npz")
    for t in "AB":
        hi, lo = a[f"{t}_high"], a[f"{t}_low"]
        rs = []
        for sh in itertools.combinations(range(6), 3):
            for sl in itertools.combinations(range(6), 3):
                s = anchor_axis_scores(X, hi[list(sh)], lo[list(sl)])
                mm = [s[df.concept.values == c].mean() for c in sorted(LABELS)]
                rs.append(spearmanr(mm, [LABELS[c][0 if t=='A' else 1] for c in sorted(LABELS)])[0])
        rs = np.array(rs)
        s = anchor_axis_scores(X, hi, lo)
        r_card, p_card = spearmanr(s, df[t])
        # context effects: unique R2 of meta-variables on anchor score
        def fit(cols):
            D = pd.get_dummies(df[cols], drop_first=True).values.astype(float); return LinearRegression().fit(D, s).score(D, s)
        full = fit(META); uni = {v: full - fit([x for x in META if x != v]) for v in META}
        duty_means = df.assign(s=(s - s.mean())/s.std()).groupby('duty').s.mean().round(3).to_dict()
        app_means = df.assign(s=(s - s.mean())/s.std()).groupby('app').s.mean().round(3).to_dict()
        hiT, loT = tfidf_signature(df, s, top=12)
        res[f"{m}_{t}"] = dict(subset_median=float(np.median(rs)), subset_q05=float(np.quantile(rs, .05)), subset_frac_pos=float((rs > 0).mean()),
                               card_rho=float(r_card), card_p=float(p_card), r2_full=full, r2_unique=uni, duty=duty_means, app=app_means,
                               tfidf_hi=hiT, tfidf_lo=loT)
json.dump(res, open("results/anchor_extra.json", "w"), indent=1)
for k, v in res.items():
    print(k, {x: (round(y, 3) if isinstance(y, float) else y) for x, y in v.items() if x not in ('tfidf_hi','tfidf_lo')})
    print('   hi:', v['tfidf_hi']); print('   lo:', v['tfidf_lo'])

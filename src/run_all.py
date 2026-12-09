"""Compute all reported statistics; writes results/summary.csv and results/*.json."""
import sys as _s, os as _o; _s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
import json, os
from analysis import *
os.makedirs("results", exist_ok=True)
EFF = {}
MODELS = ["gemini001", "gemini2", "mpnet"]; VARIANTS = ["", "_masked", "_explicit"]
NP = 5000

def run(model, var):
    df, _ = load(model); X = np.load(f"data/emb_{model}{var}.npy").astype(float)
    Z, ev = pca_scores(X); a = np.load(f"data/anchors_{model}.npz")
    nul = concept_perm_null(Z, df, n=NP)
    rA = rho_vec(Z, df.A); rB = rho_vec(Z, df.B); rS = rho_vec(Z, df.S)
    best, _ = plane_scores(rA, rB, rS)
    row = dict(model=model, corpus=var.strip("_") or "controlled",
               plane=f"PC{best[1][0]+1}-PC{best[1][1]+1}", plane_score=best[0], plane_p=nul["p_plane"],
               maxA=nul["obs_maxA"], maxA_p=nul["p_maxA"], maxB=nul["obs_maxB"], maxB_p=nul["p_maxB"])
    for t in "AB":
        lo = loco_with_null(X, df, t, n=NP); _, pw = loco_within_family_null(X, df, t, n=NP)
        row.update({f"loco{t}": lo["rho"], f"loco{t}_p": lo["p"], f"loco{t}_pw": pw})
        s = anchor_axis_scores(X, a[f"{t}_high"], a[f"{t}_low"])
        r, pf, pw2, _ = concept_rho_with_nulls(s, df, t, n=NP)
        row.update({f"anc{t}": r, f"anc{t}_p": pf, f"anc{t}_pw": pw2, f"anc{t}_card": spearmanr(s, df[t])[0]})
        ra, pa, pwa, eff = adjusted_concept_rho(s, df, t, n=NP)
        row.update({f"adj{t}": ra, f"adj{t}_p": pa, f"adj{t}_pw": pwa})
        EFF[(model, var.strip('_') or 'controlled', t)] = eff.to_dict()
    return row

if __name__ == "__main__":
    rows = [run(m, v) for m in MODELS for v in VARIANTS]
    S = pd.DataFrame(rows); S.to_csv("results/summary.csv", index=False)
    json.dump({"|".join(k): v for k, v in EFF.items()}, open("results/adjusted_concept_effects.json", "w"), indent=1)
    # names only
    nm = pd.read_csv("data/names_only.csv"); out = []
    for m in MODELS:
        X = np.load(f"data/emb_{m}_names.npy"); a = np.load(f"data/anchors_{m}.npz")
        for t in "AB":
            s = anchor_axis_scores(X, a[f"{t}_high"], a[f"{t}_low"]); y = np.array([LABELS[c][0 if t == 'A' else 1] for c in nm.concept])
            r = spearmanr(s, y)[0]; null = np.array([spearmanr(s, y[RNG.permutation(10)])[0] for _ in range(NP)])
            fam = np.array([spearmanr(s, y[restricted_perm(list(nm.concept))])[0] for _ in range(NP)])
            out.append(dict(model=m, target=t, rho=r, p=(1+(null>=r).sum())/(NP+1), p_within=(1+(fam>=r-1e-12).sum())/(NP+1)))
    pd.DataFrame(out).to_csv("results/names_only.csv", index=False)
    pd.set_option("display.width", 250)
    print(S.round(3).to_string()); print(pd.DataFrame(out).round(3).to_string())

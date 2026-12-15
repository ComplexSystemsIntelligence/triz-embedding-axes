"""All statistics for the 24-chemistry study: 2 generators x 3 corpora x 4 encoders (+ name-only sentences)."""
import sys as _s, os as _o; _s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
import json, os, numpy as np, pandas as pd
import analysis24 as A
from labels24 import LABELS, REP, LOW_CONFIDENCE
from design24 import FAMILY
NP = 5000
RNG = np.random.default_rng(2026)
GENS, CORPORA, ENCODERS = ["gemini", "claude"], ["controlled", "masked", "explicit"], ["gemini001", "gemini2", "mpnet", "qwen3_06b"]
CTX = ["app", "duty", "style", "focus"]
os.makedirs("results24", exist_ok=True)
REPLAB = {c: (np.log(REP[c][0]), np.log(REP[c][1])) for c in REP}   # continuous sensitivity labels
CORE = {c: LABELS[c] for c in LABELS if c not in LOW_CONFIDENCE}

def run(gen, corp, enc, EFF):
    df = pd.read_csv(f"data24/cards24_{gen}_{corp}.csv"); E = np.load(f"data24/emb24_{enc}.npz")
    X = E[f"{gen}_{corp}"].astype(float); Z, ev = A.pca_scores(X)
    pl = A.pca_plane_test(Z, df, LABELS, (df["style"] == "S2").astype(int).values, n=NP, rng=RNG)
    row = dict(generator=gen, corpus=corp, encoder=enc, ev1=ev[0], ev10=ev[:10].sum(),
               plane=pl["plane"], plane_p=pl["plane_p"], maxA=pl["maxA"], maxA_p=pl["maxA_p"], maxB=pl["maxB"], maxB_p=pl["maxB_p"], q95=pl["q95"])
    for t in "AB":
        lo = A.loco_test(X, df, LABELS, FAMILY, t, n=NP, rng=RNG)
        row.update({f"loco{t}": lo["rho"], f"loco{t}_p": lo["p"], f"loco{t}_pw": lo["p_within"], f"loco{t}_null": lo["null_mean"]})
        s = A.anchor_axis_scores(X, E[f"{t}_high"].astype(float), E[f"{t}_low"].astype(float))
        raw = A.concept_effects(s, df, []); adj = A.concept_effects(s, df, CTX)
        r1 = A.concept_rho_test(raw, LABELS, FAMILY, t, n=NP, rng=RNG); r2 = A.concept_rho_test(adj, LABELS, FAMILY, t, n=NP, rng=RNG)
        r3 = A.concept_rho_test(adj[[c for c in adj.index if c in CORE]], CORE, FAMILY, t, n=NP, rng=RNG)
        r4 = A.concept_rho_test(adj, REPLAB, FAMILY, t, n=NP, rng=RNG)
        uq = A.unique_r2(s, df, ["concept"] + CTX)
        row.update({f"anc{t}": r1["rho"], f"anc{t}_p": r1["p"], f"anc{t}_pw": r1["p_within"],
                    f"adj{t}": r2["rho"], f"adj{t}_p": r2["p"], f"adj{t}_pw": r2["p_within"],
                    f"core{t}": r3["rho"], f"core{t}_p": r3["p"], f"cont{t}": r4["rho"], f"cont{t}_p": r4["p"],
                    **{f"uq{t}_{k}": v for k, v in uq.items()}})
        EFF[f"{gen}|{corp}|{enc}|{t}"] = adj.to_dict()
    print(gen, corp, enc, "done", flush=True)
    return row

if __name__ == "__main__":
    EFF = {}; rows = []
    for gen in GENS:
        for corp in CORPORA:
            for enc in ENCODERS:
                rows.append(run(gen, corp, enc, EFF))
                pd.DataFrame(rows).to_csv("results24/summary24.csv", index=False)
    json.dump(EFF, open("results24/effects24.json", "w"), indent=1)
    out = []
    for enc in ENCODERS:
        E = np.load(f"data24/emb24_{enc}.npz"); concepts = sorted(LABELS)
        for t in "AB":
            s = A.anchor_axis_scores(E["names"].astype(float), E[f"{t}_high"].astype(float), E[f"{t}_low"].astype(float))
            r = A.concept_rho_test(pd.Series(s, index=concepts), LABELS, FAMILY, t, n=NP, rng=RNG)
            out.append(dict(encoder=enc, target=t, **r))
    pd.DataFrame(out).to_csv("results24/names24.csv", index=False)
    print("all done")
